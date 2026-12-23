#!/usr/bin/env python3
"""
VM-portable CLI audio + exact-timing builder for mayaChaya Untold Indian Epics Shorts.
Uses edge-tts (natural Indian-English voice) with real sentence pauses + either local
Public Domain bansuri-e-bass-pd.ogg (if provided) or a pure original synthesized
warm tanpura/flute ambient bed (100% copyright-safe, zero external downloads).

Usage:
  python3 studio/scripts/build_epic_story_vm.py <spec.json> [--voice en-IN-PrabhatNeural] [--bgm path/to/pd.ogg]
"""
import argparse
import asyncio
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FPS = 30
SR = 48000


def synthesize_ambient_bed(out_wav: Path, duration_s: float) -> None:
    """Pure original warm tanpura + gentle flute-like harmonic pad (CC0/original, zero samples)."""
    n = int(SR * (duration_s + 2.0))
    t = np.arange(n, dtype=np.float64) / SR

    # Tanpura-inspired Sa-Pa-Sa drone (D2=73.42, A2=110.0, D3=146.83, F#3=185.0 gentle 3rd, A3=220.0)
    freqs = [73.42, 110.00, 146.83, 220.00]
    amps = [0.16, 0.13, 0.10, 0.05]
    bed = np.zeros(n, dtype=np.float64)
    for idx, (f, a) in enumerate(zip(freqs, amps)):
        # Slow organic breathing modulation per harmonic
        lfo = 0.78 + 0.22 * np.sin(2 * np.pi * (0.07 + idx * 0.021) * t + idx * 1.1)
        wave = (
            0.65 * np.sin(2 * np.pi * f * t)
            + 0.22 * np.sin(2 * np.pi * 2 * f * t)
            + 0.08 * np.sin(2 * np.pi * 3 * f * t)
        )
        bed += a * lfo * wave

    # Gentle slow bansuri-like melodic swells (Raga Bhupali pentatonic: D4, E4, F#4, A4, B4, D5)
    notes = [293.66, 329.63, 369.99, 440.00, 493.88, 440.00, 369.99, 329.63]
    note_len = 4.6
    flute = np.zeros(n, dtype=np.float64)
    for i in range(int(duration_s / note_len) + 1):
        start = i * note_len
        if start >= duration_s + 1.0:
            break
        f = notes[i % len(notes)]
        s0 = int(start * SR)
        s1 = min(n, int((start + note_len * 0.92) * SR))
        lt = np.arange(s1 - s0, dtype=np.float64) / SR
        dur_l = max(0.1, (s1 - s0) / SR)
        env = np.sin(np.pi * lt / dur_l) ** 1.6
        vib = 1.0 + 0.003 * np.sin(2 * np.pi * 4.2 * lt)
        tone = 0.8 * np.sin(2 * np.pi * f * vib * lt) + 0.14 * np.sin(2 * np.pi * 2 * f * vib * lt)
        flute[s0:s1] += 0.11 * env * tone

    mono = bed + flute
    # Slight stereo widening via gentle delay
    shift = int(0.014 * SR)
    left = mono
    right = np.concatenate([np.zeros(shift), mono[:-shift]]) * 0.96
    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) or 1.0
    stereo = (stereo / peak * 0.45 * 32767.0).astype(np.int16)

    import wave
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())


async def tts_line(text: str, out_mp3: Path, voice: str, rate: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def build_story(spec_path: Path, voice: str, rate: str, bgm_override: Path | None) -> tuple[Path, Path]:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    slug = spec["slug"]
    out_mp3 = ROOT / f"studio/public/assets/{slug}.mp3"
    out_json = ROOT / f"studio/src/epics/stories/{slug}.json"
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    cursor = 0.60
    built_beats = []

    with tempfile.TemporaryDirectory(prefix=f"mc_vm_{slug}_") as td:
        work = Path(td)
        vo_inputs = []
        filter_parts = []

        for i, beat in enumerate(spec["beats"]):
            sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", beat["text"].strip()) if s.strip()]
            sentence_pause = float(beat.get("sentencePause", 0.44))
            trim = work / f"trim_{i}.wav"
            part_files = []

            for si, sent in enumerate(sentences):
                raw = work / f"raw_{i}_{si}.mp3"
                part_trim = work / f"trim_{i}_{si}.wav"
                t1 = time.time()
                asyncio.run(tts_line(sent, raw, voice, rate))
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(raw),
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ar", str(SR), "-ac", "2", str(part_trim),
                    ],
                    check=True,
                )
                print(f"  [{slug}] beat {i} ({beat['id']}.{si}): {time.time() - t1:.1f}s tts", flush=True)
                part_files.append(part_trim)

            if len(part_files) == 1:
                shutil.copy2(str(part_files[0]), str(trim))
            else:
                sil = work / f"sil_{i}.wav"
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo",
                        "-t", f"{sentence_pause:.3f}", str(sil),
                    ],
                    check=True,
                )
                concat_txt = work / f"concat_{i}.txt"
                lines = []
                for pi, pf in enumerate(part_files):
                    lines.append(f"file '{pf}'")
                    if pi < len(part_files) - 1:
                        lines.append(f"file '{sil}'")
                concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                        "-ar", str(SR), "-ac", "2", str(trim),
                    ],
                    check=True,
                )

            dur = float(
                subprocess.check_output(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(trim)]
                ).decode().strip()
            )
            start_s = round(cursor, 3)
            end_s = round(cursor + dur, 3)
            pause_after = 1.8 if i == len(spec["beats"]) - 1 else float(beat.get("pauseAfter", 0.65))
            built_beats.append({
                "id": beat["id"],
                "set": beat["set"],
                "text": beat["text"],
                **({"title": beat["title"]} if "title" in beat else {}),
                **({"subtitle": beat["subtitle"]} if "subtitle" in beat else {}),
                "highlightColor": beat.get("highlightColor", "#ffe48f"),
                **({"auraAtX": beat["auraAtX"]} if "auraAtX" in beat else {}),
                "startS": start_s,
                "endS": end_s,
                "startFrame": int(round(start_s * FPS)),
                "spokenEndFrame": int(round(end_s * FPS)),
                "endFrame": int(round((end_s + pause_after) * FPS)),
                "puppets": beat["puppets"],
            })
            vo_inputs.extend(["-i", str(trim)])
            filter_parts.append(f"[{i + 1}:a]adelay={int(round(start_s * 1000))}|{int(round(start_s * 1000))}[v{i}]")
            cursor = end_s + pause_after

        total_dur = round(cursor, 3)
        total_frames = int(round(total_dur * FPS))
        bgm_file = bgm_override if (bgm_override and bgm_override.exists()) else (work / "synth_bgm.wav")
        if bgm_file.name == "synth_bgm.wav":
            synthesize_ambient_bed(bgm_file, total_dur)

        vo_labels = "".join(f"[v{i}]" for i in range(len(spec["beats"])))
        bgm_offset = float(spec.get("bgmOffset", 0.0)) if bgm_file != (work / "synth_bgm.wav") else 0.0
        fc = (
            ";".join(filter_parts)
            + f";{vo_labels}amix=inputs={len(spec['beats'])}:normalize=0,"
            + "highpass=f=65,equalizer=f=3000:t=q:w=1.2:g=0.9,volume=1.18[vo];"
            + f"[0:a]atrim=start={bgm_offset:.1f}:end={bgm_offset + total_dur:.3f},asetpts=PTS-STARTPTS,"
            + f"aresample={SR},highpass=f=70,equalizer=f=2200:t=q:w=1.2:g=-3.0,"
            + f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.1, total_dur - 2.4):.2f}:d=2.4,volume=0.34[bgm];"
            + "[bgm][vo]amix=inputs=2:duration=first:normalize=0,"
            + "loudnorm=I=-15.5:TP=-1.5:LRA=9[out]"
        )
        tmp_out = work / "mix.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(bgm_file), *vo_inputs,
                "-filter_complex", fc, "-map", "[out]",
                "-t", f"{total_dur:.3f}", "-ar", str(SR), "-ac", "2",
                "-c:a", "libmp3lame", "-b:a", "192k", str(tmp_out),
            ],
            check=True,
        )
        shutil.move(str(tmp_out), str(out_mp3))

    timing = {
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "fps": FPS,
        "durationS": total_dur,
        "durationInFrames": total_frames,
        "audioFile": f"assets/{slug}.mp3",
        "beats": built_beats,
    }
    out_json.write_text(json.dumps(timing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK [{slug}]: {out_mp3} ({out_mp3.stat().st_size} bytes), total={total_dur:.2f}s ({total_frames} frames)", flush=True)
    return out_mp3, out_json


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", type=Path)
    ap.add_argument("--voice", default="en-IN-PrabhatNeural")
    ap.add_argument("--rate", default="-4%")
    ap.add_argument("--bgm", type=Path, default=None)
    args = ap.parse_args()
    build_story(args.spec, args.voice, args.rate, args.bgm)


if __name__ == "__main__":
    main()
