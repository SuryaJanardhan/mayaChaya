#!/usr/bin/env python3
"""
Resumable batch producer for all 50 Untold Indian Epics Shorts.
- Loads Chatterbox Multilingual CPU ONCE (saves ~7 min across 42 videos).
- Uses EpicShortDynamic (--props) to render 1080x1920 CRF-16 HD MP4s directly.
- Auto-checks ffmpeg -xerror, extracts contact sheet, and updates scripts_50.json
  with local_render + review_status='pending_review' (NEVER auto-uploads!).

Usage:
  python3 studio/scripts/batch_generate_50.py --limit 1   # smoke test next 1
  python3 studio/scripts/batch_generate_50.py             # render all remaining
"""
import argparse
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
STUDIO = ROOT / "studio"
CATALOG_JSON = STUDIO / "src/epics/catalog/scripts_50.json"
STORIES_DIR = STUDIO / "src/epics/stories"
OUT_DIR = STUDIO / "out"
AUDIO_DIR = STUDIO / "public/assets"
LOG_FILE = OUT_DIR / "batch_50.log"

INSTALL_ROOT = Path("/media/surya/windows/mayaChaya-tools/chatterbox")
os.environ.setdefault("HF_HOME", str(INSTALL_ROOT / "hf-cache"))
os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(INSTALL_ROOT / "hf-cache" / "hub"))
os.environ.setdefault("TORCH_HOME", str(INSTALL_ROOT / "hf-cache" / "torch"))
sys.path.insert(0, str(INSTALL_ROOT / "pkgs"))

REF_WAV = "/media/surya/windows/mayaChaya-tools/audio-lib/dreams-base-ref-24k.wav"
BGM_PATH = "/media/surya/windows/mayaChaya-tools/audio-lib/bansuri-e-bass-pd.ogg"
FPS = 30


def log(msg: str) -> None:
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def layout_puppets(chars: list[str], beat_idx: int, total_beats: int) -> tuple[list[dict], int]:
    """Place 1-4 distinct generalized puppets cleanly with opposing gaze & beat-matched actions."""
    n = len(chars)
    if n == 1:
        xs = [360]
        scale = 1.12
    elif n == 2:
        xs = [225, 485]
        scale = 1.06
    elif n == 3:
        xs = [165, 360, 555]
        scale = 0.98
    else:
        chars = chars[:4]
        xs = [118, 272, 412, 572]
        scale = 0.90

    active_i = beat_idx % len(chars)
    puppets = []
    for i, preset in enumerate(chars):
        is_active = i == active_i
        facing = "right" if xs[i] < 340 else ("left" if xs[i] > 380 else "front")
        left_arm = "rest"
        right_arm = "rest"
        action = None

        if preset in ("guardian_gold", "sage_elder"):
            left_arm = "hold_staff" if not is_active and beat_idx == 0 else ("namaste" if preset == "guardian_gold" else "hold_staff")
            right_arm = "speak" if is_active else ("namaste" if preset == "guardian_gold" else "rest")
        elif preset in ("royal_blue_archer", "lakshmana_guard", "prince_tan"):
            if is_active and beat_idx == total_beats - 1:
                right_arm = "hold_bow"
                action = "raise_bow"
            elif is_active:
                right_arm = "speak" if beat_idx % 2 == 1 else "hold_bow"
                action = "bow_deep" if beat_idx == total_beats - 2 else None
            else:
                right_arm = "hold_bow" if beat_idx == 0 else "namaste"
                left_arm = "namaste" if right_arm == "namaste" else "rest"
        elif preset == "woman_grace":
            left_arm = "rest" if is_active else "namaste"
            right_arm = "speak" if is_active else "namaste"
            action = "bow_deep" if beat_idx == total_beats - 1 else None
        else:
            right_arm = "speak" if is_active else "rest"

        pup = {
            "preset": preset,
            "x": xs[i],
            "y": 888 if len(chars) <= 2 else 894,
            "scale": scale,
            "facing": facing,
            "leftArm": left_arm,
            "rightArm": right_arm,
            **({"speaking": True} if is_active else {}),
            **({"action": action} if action else {}),
        }
        puppets.append(pup)
    return puppets, xs[active_i]


def build_audio_and_timing(entry: dict, model, ta) -> tuple[Path, dict]:
    slug = f"epic-short-{entry['id']}"
    out_mp3 = AUDIO_DIR / f"{slug}.mp3"
    cache_dir = INSTALL_ROOT / f"lines-{slug}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    dialogues = entry["dialogues"]
    chars = entry["required_chars"]
    cursor = 0.60
    built_beats = []

    with tempfile.TemporaryDirectory(prefix=f"mc_{slug}_") as td:
        work = Path(td)
        vo_inputs = []
        filter_parts = []

        for i, text in enumerate(dialogues):
            sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s.strip()]
            part_files = []
            for si, sent in enumerate(sentences):
                raw = cache_dir / f"raw_{i}_s{si}.wav"
                part_trim = work / f"trim_{i}_s{si}.wav"
                if not raw.exists():
                    t1 = time.time()
                    wav = model.generate(
                        sent,
                        language_id="en",
                        audio_prompt_path=REF_WAV,
                        exaggeration=0.46,
                        cfg_weight=0.50,
                        temperature=0.68,
                        repetition_penalty=1.8,
                    )
                    ta.save(str(raw), wav, model.sr)
                    log(f"  [#{entry['id']}] b{i}.s{si}: {time.time()-t1:.1f}s gen")
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(raw),
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=0.94",
                        "-ar", "48000", "-ac", "2", str(part_trim),
                    ],
                    check=True,
                )
                part_files.append(part_trim)

            trim = work / f"trim_{i}.wav"
            if len(part_files) == 1:
                shutil.copy2(str(part_files[0]), str(trim))
            else:
                sil = work / f"sil_{i}.wav"
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.46", str(sil)],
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
                    ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-ar", "48000", "-ac", "2", str(trim)],
                    check=True,
                )

            dur = float(
                subprocess.check_output(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(trim)]
                ).decode().strip()
            )
            start_s = round(cursor, 3)
            end_s = round(cursor + dur, 3)
            pause_after = 1.8 if i == len(dialogues) - 1 else 0.78
            puppets, aura_x = layout_puppets(chars, i, len(dialogues))
            beat = {
                "id": f"b{i+1}",
                "set": entry["set"],
                "text": text,
                **({"title": entry["title"].upper(), "subtitle": entry["subtitle"].upper()} if i == 0 else {}),
                "highlightColor": "#ffe48f",
                "auraAtX": aura_x,
                "startS": start_s,
                "endS": end_s,
                "startFrame": int(round(start_s * FPS)),
                "spokenEndFrame": int(round(end_s * FPS)),
                "endFrame": int(round((end_s + pause_after) * FPS)),
                "puppets": puppets,
            }
            built_beats.append(beat)
            vo_inputs.extend(["-i", str(trim)])
            filter_parts.append(f"[{i+1}:a]adelay={int(round(start_s*1000))}|{int(round(start_s*1000))}[v{i}]")
            cursor = end_s + pause_after

        total_dur = round(cursor, 3)
        total_frames = int(round(total_dur * FPS))
        vo_labels = "".join(f"[v{i}]" for i in range(len(dialogues)))
        bgm_offset = (int(entry["id"]) * 9) % 72
        fc = (
            ";".join(filter_parts)
            + f";{vo_labels}amix=inputs={len(dialogues)}:normalize=0,"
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
        "title": entry["title"],
        "subtitle": entry["subtitle"],
        "fps": FPS,
        "durationS": total_dur,
        "durationInFrames": total_frames,
        "audioFile": f"assets/{slug}.mp3",
        "beats": built_beats,
    }
    out_json = STORIES_DIR / f"auto_{slug}.json"
    out_json.write_text(json.dumps(timing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_json, timing


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="Max videos to generate (0 = all remaining)")
    parser.add_argument("--only", default="", help="Comma-separated script IDs, e.g. 03,04")
    args = parser.parse_args()

    catalog = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
    only_ids = {s.strip() for s in args.only.split(",") if s.strip()}
    targets = [
        r for r in catalog["scripts"]
        if (only_ids and r["id"] in only_ids)
        or (not only_ids and (not r.get("local_render") or not (ROOT / r["local_render"]).exists()))
    ]
    if args.limit > 0:
        targets = targets[: args.limit]
    if not targets:
        log("ALL 50 VIDEOS ALREADY RENDERED LOCALLY!")
        return

    log(f"BATCH START: {len(targets)} video(s) queued")
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    torch.set_num_threads(max(1, os.cpu_count() or 4))
    t0 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    log(f"CHATTERBOX LOADED ONCE in {time.time()-t0:.1f}s")

    for idx, entry in enumerate(targets, 1):
        sid = entry["id"]
        slug = f"epic-short-{sid}"
        out_mp4 = OUT_DIR / f"{slug}.mp4"
        out_sheet = OUT_DIR / f"{slug}-sheet.png"
        tv = time.time()
        log(f"[{idx}/{len(targets)}] START #{sid} '{entry['title']}' ({entry['series']})")
        try:
            _, timing = build_audio_and_timing(entry, model, ta)
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as pf:
                json.dump({"story": timing}, pf)
                props_path = pf.name
            try:
                subprocess.run(
                    [
                        "npx", "remotion", "render", "src/index.ts", "EpicShortDynamic",
                        str(out_mp4), f"--props={props_path}", "--crf=16", "--concurrency=4",
                    ],
                    cwd=str(STUDIO),
                    check=True,
                    stdout=subprocess.DEVNULL,
                )
            finally:
                Path(props_path).unlink(missing_ok=True)

            # Extract 2x2 contact sheet + strict decode verify
            dur = timing["durationS"]
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(out_mp4),
                    "-vf", f"fps=4/{dur:.3f},scale=360:640,tile=2x2",
                    "-frames:v", "1", str(out_sheet),
                ],
                check=True,
            )
            subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(out_mp4), "-f", "null", "-"], check=True)

            entry["local_render"] = f"studio/out/{slug}.mp4"
            entry["review_status"] = "pending_review"
            CATALOG_JSON.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            log(f"[{idx}/{len(targets)}] DONE #{sid} -> {out_mp4.name} ({out_mp4.stat().st_size} bytes, {dur:.1f}s) in {time.time()-tv:.1f}s")
        except Exception as exc:
            log(f"[{idx}/{len(targets)}] ERROR #{sid}: {exc}")

    log(f"BATCH COMPLETE: finished {len(targets)} video(s)")


if __name__ == "__main__":
    main()
