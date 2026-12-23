#!/usr/bin/env python3
"""
Generic CLI audio + exact-timing builder for mayaChaya Untold Indian Epics Shorts.
Usage: python3 studio/scripts/build_epic_story.py <spec.json>
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path("/home/surya/Desktop/mayaChaya")
INSTALL_ROOT = Path("/media/surya/windows/mayaChaya-tools/chatterbox")
os.environ.setdefault("HF_HOME", str(INSTALL_ROOT / "hf-cache"))
os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(INSTALL_ROOT / "hf-cache" / "hub"))
os.environ.setdefault("TORCH_HOME", str(INSTALL_ROOT / "hf-cache" / "torch"))
sys.path.insert(0, str(INSTALL_ROOT / "pkgs"))

import torch
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

REF_WAV = "/media/surya/windows/mayaChaya-tools/audio-lib/dreams-base-ref-24k.wav"
BGM_PATH = "/media/surya/windows/mayaChaya-tools/audio-lib/bansuri-e-bass-pd.ogg"
FPS = 30


def build_story(spec_path: Path, model: ChatterboxMultilingualTTS) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    slug = spec["slug"]
    out_mp3 = ROOT / f"studio/public/assets/{slug}.mp3"
    out_json = ROOT / f"studio/src/epics/stories/{slug}.json"
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    cache_dir = INSTALL_ROOT / f"lines-{slug}"
    cache_dir.mkdir(parents=True, exist_ok=True)

    cursor = 0.60
    built_beats = []

    with tempfile.TemporaryDirectory(prefix=f"mc_{slug}_") as td:
        work = Path(td)
        vo_inputs = []
        filter_parts = []

        for i, beat in enumerate(spec["beats"]):
            sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", beat["text"].strip()) if s.strip()]
            sentence_pause = float(beat.get("sentencePause", 0.42))
            trim = work / f"trim_{i}.wav"
            part_files = []

            for si, sent in enumerate(sentences):
                raw = cache_dir / f"raw_{i}_{beat['id']}_s{si}.wav"
                part_trim = work / f"trim_{i}_s{si}.wav"
                t1 = time.time()
                if not raw.exists():
                    wav = model.generate(
                        sent,
                        language_id="en",
                        audio_prompt_path=REF_WAV,
                        exaggeration=0.48,
                        cfg_weight=0.50,
                        temperature=0.68,
                        repetition_penalty=1.8,
                    )
                    ta.save(str(raw), wav, model.sr)
                    print(f"  [{slug}] beat {i} ({beat['id']}.{si}): {time.time() - t1:.1f}s gen", flush=True)
                else:
                    print(f"  [{slug}] beat {i} ({beat['id']}.{si}): reused cache", flush=True)

                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(raw),
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=0.94",
                        "-ar", "48000", "-ac", "2", str(part_trim),
                    ],
                    check=True,
                )
                part_files.append(part_trim)

            if len(part_files) == 1:
                shutil.copy2(str(part_files[0]), str(trim))
            else:
                sil = work / f"sil_{i}.wav"
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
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
                        "-ar", "48000", "-ac", "2", str(trim),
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
            pause_after = 1.8 if i == len(spec["beats"]) - 1 else float(beat.get("pauseAfter", 0.68)) + 0.22
            built_beats.append({
                "id": beat["id"],
                "set": beat["set"],
                "text": beat["text"],
                **({"title": beat["title"]} if "title" in beat else {}),
                **({"subtitle": beat["subtitle"]} if "subtitle" in beat else {}),
                "highlightColor": beat.get("highlightColor", "#66e3ff"),
                **({"auraAtX": beat["auraAtX"]} if "auraAtX" in beat else {}),
                "startS": start_s,
                "endS": end_s,
                "startFrame": int(round(start_s * FPS)),
                "spokenEndFrame": int(round(end_s * FPS)),
                "endFrame": int(round((end_s + pause_after) * FPS)),
                "puppets": beat["puppets"],
            })
            print(f"    -> dur={dur:.2f}s @ {start_s:.2f}s..{end_s:.2f}s (+{pause_after:.2f}s)", flush=True)
            vo_inputs.extend(["-i", str(trim)])
            filter_parts.append(f"[{i + 1}:a]adelay={int(round(start_s * 1000))}|{int(round(start_s * 1000))}[v{i}]")
            cursor = end_s + pause_after

        total_dur = round(cursor, 3)
        total_frames = int(round(total_dur * FPS))
        vo_labels = "".join(f"[v{i}]" for i in range(len(spec["beats"])))
        bgm_offset = float(spec.get("bgmOffset", 0.0))
        fc = (
            ";".join(filter_parts)
            + f";{vo_labels}amix=inputs={len(spec['beats'])}:normalize=0,"
            + "highpass=f=65,equalizer=f=3000:t=q:w=1.2:g=0.9,volume=1.12[vo];"
            + f"[0:a]atrim=start={bgm_offset:.1f}:end={bgm_offset + total_dur:.3f},asetpts=PTS-STARTPTS,"
            + "aresample=48000,highpass=f=80,equalizer=f=2200:t=q:w=1.2:g=-3.0,"
            + f"afade=t=in:st=0:d=1.2,afade=t=out:st={total_dur - 2.4:.2f}:d=2.4,volume=0.38[bgm];"
            + "[bgm][vo]amix=inputs=2:duration=first:normalize=0,"
            + "loudnorm=I=-15.5:TP=-1.5:LRA=9[out]"
        )
        tmp_out = work / "mix.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", BGM_PATH, *vo_inputs,
                "-filter_complex", fc, "-map", "[out]",
                "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2",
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
    out_json.write_text(json.dumps(timing, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"OK [{slug}]: {out_mp3} ({out_mp3.stat().st_size} bytes), total={total_dur:.2f}s ({total_frames} frames)", flush=True)


def main() -> None:
    specs = [Path(p) for p in sys.argv[1:]]
    if not specs:
        print("Usage: build_epic_story.py <spec1.json> [spec2.json ...]", file=sys.stderr)
        sys.exit(1)
    torch.set_num_threads(max(1, os.cpu_count() or 4))
    t0 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    print(f"MODEL_LOADED in {time.time() - t0:.1f}s", flush=True)
    for sp in specs:
        build_story(sp, model)


if __name__ == "__main__":
    main()
