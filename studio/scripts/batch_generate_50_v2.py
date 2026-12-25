#!/usr/bin/env python3
"""
Resumable batch producer for mayaChaya Sheet 2 (scripts #51-#100).
Uses Chatterbox Multilingual CPU (when installed in /home/antigravity/mayachaya-tools/chatterbox)
with automatic fallback to edge-tts only if --engine edge is passed.
Renders 1080x1920 CRF-16 HD via Remotion src/epics-entry.tsx EpicShortDynamic,
verifies ffmpeg -xerror decode, extracts 2x2 contact sheet, and updates scripts_50_v2.json.

Usage:
  python3 studio/scripts/batch_generate_50_v2.py --engine chatterbox --ids 52 53
  python3 studio/scripts/batch_generate_50_v2.py --engine chatterbox   # runs all missing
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

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
CATALOG = STUDIO / "src/epics/catalog/scripts_50_v2.json"
STORIES_DIR = STUDIO / "src/epics/stories"
ASSETS_DIR = STUDIO / "public/assets"
OUT_DIR = STUDIO / "out"
FPS = 30
SR = 48000

CHATTERBOX_HOME = Path("/home/antigravity/mayachaya-tools/chatterbox")


def build_spec_from_script(entry: dict) -> dict:
    sid = entry["id"]
    slug = f"epic-short-{sid}"
    chars = entry["required_chars"]
    set_name = entry["set"]
    dialogues = entry["dialogues"]

    # Grounded horizontal slots for 2 or 3 puppets (never overlapping)
    if len(chars) == 2:
        slots = [(245, "right"), (475, "left")]
    else:
        slots = [(175, "right"), (360, "right"), (545, "left")]

    beats = []
    for bi, line in enumerate(dialogues):
        puppets = []
        is_last = bi == len(dialogues) - 1
        for ci, preset in enumerate(chars[:3]):
            x, facing = slots[ci]
            left_arm = "hold_staff" if preset in ("sage_elder", "guardian_gold") else "rest"
            right_arm = "hold_bow" if preset in ("royal_blue_archer", "lakshmana_guard") and bi == len(dialogues) - 2 else "rest"
            action = None
            if is_last:
                left_arm = "namaste"
                right_arm = "namaste"
                action = "bow_deep" if ci == 1 else None
            elif ci == 1 and bi == 1:
                right_arm = "speak"
            elif ci == 1 and bi == 2 and preset in ("royal_blue_archer", "lakshmana_guard"):
                action = "bow_deep"
                left_arm = "namaste"
                right_arm = "namaste"
            p = {
                "preset": preset,
                "x": x,
                "y": 888 if ci == 1 else 892,
                "scale": 1.02 if ci == 1 else 0.94,
                "facing": facing,
                "leftArm": left_arm,
                "rightArm": right_arm,
                **({"speaking": True} if right_arm == "speak" else {}),
                **({"action": action} if action else {}),
            }
            puppets.append(p)

        beat = {
            "id": f"b{bi + 1}",
            "set": set_name if bi != len(dialogues) - 2 else ("mountain_sunburst" if set_name == "palace_arch_night" else set_name),
            "highlightColor": "#ffe48f",
            "sentencePause": 0.44,
            "pauseAfter": 0.75 if is_last else 0.56,
            "auraAtX": slots[min(1, len(slots) - 1)][0],
            "text": line,
            "puppets": puppets,
        }
        if bi == 0:
            raw_t = entry["title"].upper().strip()
            if len(raw_t) > 24:
                words_t = raw_t.split()
                kept = []
                for wt in words_t:
                    if sum(len(x) for x in kept) + len(kept) + len(wt) > 24:
                        break
                    kept.append(wt)
                raw_t = " ".join(kept) if kept else words_t[0]
            beat["title"] = raw_t
            beat["subtitle"] = entry["subtitle"].upper()
        beats.append(beat)

    return {
        "slug": slug,
        "title": entry["title"],
        "subtitle": entry["subtitle"],
        "bgmOffset": 0.0,
        "beats": beats,
    }


def load_chatterbox():
    os.environ.setdefault("HF_HOME", str(CHATTERBOX_HOME / "hf-cache"))
    os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(CHATTERBOX_HOME / "hf-cache" / "hub"))
    os.environ.setdefault("TORCH_HOME", str(CHATTERBOX_HOME / "hf-cache" / "torch"))
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(max(1, os.cpu_count() or 4))
    t0 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    print(f"CHATTERBOX_LOADED in {time.time() - t0:.1f}s", flush=True)
    return model


def build_audio_chatterbox(spec: dict, model, ref_wav: str | None, bgm_path: Path | None) -> tuple[Path, Path]:
    import torchaudio as ta
    sys.path.insert(0, str(STUDIO / "scripts"))
    from build_epic_story_vm import synthesize_ambient_bed

    slug = spec["slug"]
    out_mp3 = ASSETS_DIR / f"{slug}.mp3"
    out_json = STORIES_DIR / f"{slug}.json"
    cache_dir = CHATTERBOX_HOME / f"lines-{slug}"
    cache_dir.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    STORIES_DIR.mkdir(parents=True, exist_ok=True)

    cursor = 0.60
    built_beats = []
    with tempfile.TemporaryDirectory(prefix=f"mc_cb_{slug}_") as td:
        work = Path(td)
        vo_inputs = []
        filter_parts = []
        for i, beat in enumerate(spec["beats"]):
            sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", beat["text"].strip()) if s.strip()]
            sentence_pause = float(beat.get("sentencePause", 0.44))
            trim = work / f"trim_{i}.wav"
            part_files = []
            for si, sent in enumerate(sentences):
                raw = cache_dir / f"raw_{i}_{beat['id']}_s{si}.wav"
                part_trim = work / f"trim_{i}_s{si}.wav"
                if not raw.exists():
                    t1 = time.time()
                    kwargs = dict(
                        language_id="en",
                        exaggeration=0.46,
                        cfg_weight=0.50,
                        temperature=0.68,
                        repetition_penalty=1.8,
                    )
                    if ref_wav and Path(ref_wav).exists():
                        kwargs["audio_prompt_path"] = ref_wav
                    wav = model.generate(sent, **kwargs)
                    ta.save(str(raw), wav, model.sr)
                    print(f"  [{slug}] {beat['id']}.s{si}: {time.time() - t1:.1f}s gen", flush=True)
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(raw),
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=0.95",
                        "-ar", str(SR), "-ac", "2", str(part_trim),
                    ],
                    check=True,
                )
                part_files.append(part_trim)

            if len(part_files) == 1:
                shutil.copy2(str(part_files[0]), str(trim))
            else:
                sil = work / f"sil_{i}.wav"
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", f"{sentence_pause:.3f}", str(sil)],
                    check=True,
                )
                concat_txt = work / f"concat_{i}.txt"
                lines = []
                for pi, pf in enumerate(part_files):
                    lines.append(f"file '{pf}'")
                    if pi < len(part_files) - 1:
                        lines.append(f"file '{sil}'")
                concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-ar", str(SR), "-ac", "2", str(trim)], check=True)

            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(trim)]).decode().strip())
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
                **({"camera": beat["camera"]} if "camera" in beat else {}),
                **({"vfx": beat["vfx"]} if "vfx" in beat else {}),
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
        bgm_file = bgm_path if (bgm_path and bgm_path.exists()) else (work / "synth_bgm.wav")
        if bgm_file.name == "synth_bgm.wav":
            synthesize_ambient_bed(bgm_file, total_dur)

        vo_labels = "".join(f"[v{i}]" for i in range(len(spec["beats"])))
        fc = (
            ";".join(filter_parts)
            + f";{vo_labels}amix=inputs={len(spec['beats'])}:normalize=0,"
            + "highpass=f=65,equalizer=f=3000:t=q:w=1.2:g=0.9,volume=1.18[vo];"
            + f"[0:a]atrim=start=0:end={total_dur:.3f},asetpts=PTS-STARTPTS,"
            + f"aresample={SR},highpass=f=70,equalizer=f=2200:t=q:w=1.2:g=-3.0,"
            + f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.1, total_dur - 2.4):.2f}:d=2.4,volume=0.34[bgm];"
            + "[bgm][vo]amix=inputs=2:duration=first:normalize=0,"
            + "loudnorm=I=-15.5:TP=-1.5:LRA=9[out]"
        )
        tmp_out = work / "mix.mp3"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(bgm_file), *vo_inputs, "-filter_complex", fc, "-map", "[out]",
             "-t", f"{total_dur:.3f}", "-ar", str(SR), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(tmp_out)],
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
    return out_mp3, out_json


def render_short(timing_json: Path, out_mp4: Path) -> None:
    story = json.loads(timing_json.read_text(encoding="utf-8"))
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
        json.dump({"story": story}, tf)
        props_path = tf.name
    try:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        cmd = [
            "npx", "remotion", "render", "src/epics-entry.tsx", "EpicShortDynamic",
            str(out_mp4), f"--props={props_path}", "--crf=16", "--concurrency=4",
            "--timeout=90000", "--is-production=false",
        ]
        for attempt in range(1, 3):
            try:
                subprocess.run(cmd, cwd=str(STUDIO), check=True)
                break
            except subprocess.CalledProcessError:
                if attempt == 2:
                    raise
                print(f"RETRY render {out_mp4.name} (attempt {attempt + 1}/2)", flush=True)
                time.sleep(5)
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(out_mp4), "-f", "null", "-"], check=True)
        sheet = out_mp4.with_name(out_mp4.stem + "-sheet.png")
        dur = max(1.0, float(story["durationS"]))
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(out_mp4), "-vf", f"fps=4/{dur:.2f},scale=360:-1,tile=2x2", "-frames:v", "1", str(sheet)],
            check=True,
        )
    finally:
        Path(props_path).unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", choices=["chatterbox", "edge"], default="chatterbox")
    ap.add_argument("--ids", nargs="*", help="Optional subset of script IDs, e.g. 51 52")
    ap.add_argument("--ref-wav", default=None)
    ap.add_argument("--bgm", default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    target_ids = set(args.ids) if args.ids else None
    todo = [
        s for s in data["scripts"]
        if (target_ids is None or s["id"] in target_ids)
        and (args.force or not s.get("local_render") or not (ROOT / s["local_render"]).exists())
    ]
    print(f"BATCH_START count={len(todo)} engine={args.engine}", flush=True)
    if not todo:
        return

    model = load_chatterbox() if args.engine == "chatterbox" else None
    bgm_path = Path(args.bgm) if args.bgm else None

    for entry in todo:
        t0 = time.time()
        sid = entry["id"]
        spec = build_spec_from_script(entry)
        slug = spec["slug"]
        spec_path = STORIES_DIR / f"spec_{sid}_auto.json"
        spec_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        if args.engine == "chatterbox":
            _, timing_json = build_audio_chatterbox(spec, model, args.ref_wav, bgm_path)
        else:
            sys.path.insert(0, str(STUDIO / "scripts"))
            from build_epic_story_vm import build_story
            _, timing_json = build_story(spec_path, "en-IN-PrabhatNeural", "-4%", bgm_path)

        out_mp4 = OUT_DIR / f"{slug}.mp4"
        render_short(timing_json, out_mp4)
        entry["local_render"] = f"studio/out/{slug}.mp4"
        entry["review_status"] = "pending_review"
        CATALOG.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"DONE #{sid} ({entry['title']}) in {time.time() - t0:.1f}s -> {out_mp4}", flush=True)


if __name__ == "__main__":
    main()
