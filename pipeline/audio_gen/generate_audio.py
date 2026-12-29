#!/usr/bin/env python3
"""Module 2: audio_gen — Local voice-cloned TTS + BGM/SFX mix + SRT captions.

Engines:
  - chatterbox : Local Chatterbox Multilingual voice clone (--ref-voice)
  - qwen_local : Local Qwen/custom TTS HTTP server (TTS_ENDPOINT env var)
  - edge_tts   : Free fallback (requires edge-tts)
  - mock       : Generates clean silence matching target_duration_sec (for dry-run tests)
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
import urllib.request
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import EpisodeSpec, TimedSegment  # noqa: E402


def ffprobe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def write_silence_wav(path: Path, seconds: float, sample_rate: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    n_frames = int(seconds * sample_rate)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_frames)


def _normalize_for_speech(text: str) -> str:
    """Spell out years/symbols and add subtle ellipsis pauses for clearer TTS pacing."""
    import re
    year_map = {
        "2019": "twenty nineteen",
        "2020": "twenty twenty",
        "2021": "twenty twenty one",
        "2022": "twenty twenty two",
        "2023": "twenty twenty three",
        "2024": "twenty twenty four",
        "2025": "twenty twenty five",
        "2026": "twenty twenty six",
    }
    for y, spoken in year_map.items():
        text = re.sub(rf"\b{y}\b", spoken, text)
    text = text.replace("—", " ... ").replace("–", " to ").replace("-", " ")
    return " ".join(text.split())


def synth_chatterbox(text: str, language: str, ref_voice: Path | None, out_wav: Path) -> None:
    try:
        import torchaudio  # type: ignore
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "chatterbox-tts / torchaudio not installed in this Python env. "
            "Use --engine mock for dry-run or activate your local TTS venv."
        ) from exc

    model = getattr(synth_chatterbox, "_model", None)
    if model is None:
        device = os.getenv("TTS_DEVICE", "cpu")
        model = ChatterboxMultilingualTTS.from_pretrained(device=device)
        setattr(synth_chatterbox, "_model", model)

    clean_text = _normalize_for_speech(text)
    # Split into <=15-word sub-chunks so Chatterbox never hits EOS/jitteration
    import re
    import torch  # type: ignore

    raw_parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", clean_text) if p.strip()]
    chunks: list[str] = []
    for part in raw_parts:
        words = part.split()
        if len(words) <= 16:
            chunks.append(part)
        else:
            for i in range(0, len(words), 14):
                chunks.append(" ".join(words[i : i + 14]))

    wav_pieces = []
    for ch in chunks:
        kwargs = {"language_id": language, "exaggeration": 0.42, "cfg_weight": 0.35}
        if ref_voice and ref_voice.exists():
            kwargs["audio_prompt_path"] = str(ref_voice)
        w = model.generate(ch, **kwargs)
        # Trim tiny trailing silence & add 0.18s micro-pause between sub-clauses
        wav_pieces.append(w)
        wav_pieces.append(torch.zeros((w.shape[0], int(model.sr * 0.18)), dtype=w.dtype))

    pad = torch.zeros((wav_pieces[0].shape[0], int(model.sr * 0.25)), dtype=wav_pieces[0].dtype)
    wav_padded = torch.cat(wav_pieces + [pad], dim=1)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    torchaudio.save(str(out_wav), wav_padded, model.sr)


def synth_qwen_local(text: str, language: str, ref_voice: Path | None, out_wav: Path) -> None:
    endpoint = os.getenv("TTS_ENDPOINT", "http://127.0.0.1:8080/tts")
    payload = {
        "text": text,
        "language": language,
        "ref_audio": str(ref_voice) if ref_voice else None,
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        out_wav.write_bytes(resp.read())


def synth_edge_tts(text: str, language: str, out_wav: Path) -> None:
    voice_map = {
        "en": "en-IN-PrabhatNeural",
        "hi": "hi-IN-MadhurNeural",
        "te": "te-IN-MohanNeural",
    }
    mp3_path = out_wav.with_suffix(".mp3")
    subprocess.run(
        ["edge-tts", "--voice", voice_map.get(language, "en-IN-PrabhatNeural"), "--text", text, "--write-media", str(mp3_path)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(mp3_path), "-ar", "24000", "-ac", "1", str(out_wav)],
        check=True,
    )
    mp3_path.unlink(missing_ok=True)


def format_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    hrs, rem = divmod(ms, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms_part = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms_part:03d}"


def write_srt(timed: list[TimedSegment], out_srt: Path) -> None:
    """Split each spoken segment into crisp 6-word caption chunks so subtitles stay 1 line."""
    lines: list[str] = []
    idx = 1
    for seg in timed:
        words = seg.narration.strip().split()
        if not words:
            continue
        chunks = [" ".join(words[i : i + 6]) for i in range(0, len(words), 6)]
        seg_dur = max(0.5, seg.end_sec - seg.start_sec)
        total_words = len(words)
        cur = seg.start_sec
        for ch in chunks:
            ch_dur = seg_dur * (len(ch.split()) / total_words)
            lines.append(f"{idx}")
            lines.append(f"{format_srt_time(cur)} --> {format_srt_time(cur + ch_dur)}")
            lines.append(ch)
            lines.append("")
            cur += ch_dur
            idx += 1
    out_srt.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate voice-cloned audio + SRT + timestamps.")
    parser.add_argument("--episode", required=True, help="Input episode.json")
    parser.add_argument("--out-dir", required=True, help="Output directory for audio artifacts")
    parser.add_argument("--engine", choices=["chatterbox", "qwen_local", "edge_tts", "mock"], default="chatterbox")
    parser.add_argument("--ref-voice", default="", help="Path to your reference voice .wav")
    parser.add_argument("--bgm", default="", help="Optional no-copyright BGM .wav/.mp3")
    args = parser.parse_args()

    spec = EpisodeSpec.from_json(Path(args.episode))
    out_dir = Path(args.out_dir)
    seg_dir = out_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    ref_voice = Path(args.ref_voice) if args.ref_voice else None

    timed: list[TimedSegment] = []
    concat_list: list[str] = []
    cursor = 0.0

    for seg in spec.segments:
        wav_path = seg_dir / f"{seg.id}.wav"
        if args.engine == "mock":
            write_silence_wav(wav_path, seg.target_duration_sec)
        elif args.engine == "chatterbox":
            synth_chatterbox(seg.narration, spec.language, ref_voice, wav_path)
        elif args.engine == "qwen_local":
            synth_qwen_local(seg.narration, spec.language, ref_voice, wav_path)
        elif args.engine == "edge_tts":
            synth_edge_tts(seg.narration, spec.language, wav_path)

        dur = ffprobe_duration(wav_path)
        timed.append(
            TimedSegment(
                id=seg.id,
                start_sec=round(cursor, 3),
                end_sec=round(cursor + dur, 3),
                narration=seg.narration,
                audio_file=str(wav_path),
            )
        )
        cursor += dur
        concat_list.append(f"file '{wav_path.resolve()}'")

    concat_txt = out_dir / "concat.txt"
    concat_txt.write_text("\n".join(concat_list) + "\n", encoding="utf-8")

    voice_wav = out_dir / "voice_only.wav"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-af", "highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,loudnorm=I=-16:TP=-1.5",
            "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(voice_wav),
        ],
        check=True,
    )

    final_wav = out_dir / "audio.wav"
    if args.bgm and Path(args.bgm).exists():
        # Mix voice with softly ducked BGM (-22 dB)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(voice_wav),
                "-stream_loop",
                "-1",
                "-i",
                args.bgm,
                "-filter_complex",
                "[1:a]volume=0.08[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[out]",
                "-map",
                "[out]",
                str(final_wav),
            ],
            check=True,
        )
    else:
        final_wav.write_bytes(voice_wav.read_bytes())

    (out_dir / "timestamps.json").write_text(
        json.dumps([asdict(t) for t in timed], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    write_srt(timed, out_dir / "captions.srt")
    print(f"[audio_gen] Wrote {final_wav} ({cursor:.2f}s) + captions.srt")


if __name__ == "__main__":
    main()
