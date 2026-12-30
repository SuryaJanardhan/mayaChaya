#!/usr/bin/env python3
"""Reusable Stage-2 (Audio) & Stage-3 (Render + Upload) runner for Sheets 3-6 (#101-#300).

Exact Sheet 1 audio parity:
- ChatterboxMultilingualTTS (dreams-base-ref-24k.wav, exag=0.46, cfg=0.50, temp=0.68, rep=1.8)
- Auto-retry runaway/short sentences with calmer temperature (0.55, 0.48)
- Real public-domain bansuri-e-bass-pd.ogg BGM (eq -3dB@2200Hz, vol=0.38, loudnorm -15.5 LUFS)

Render parity:
- EpicShortDynamic with all 10 sets, 13 presets, EpicProps, EpicVfx, partBadge, 1.5s nameTag
- Fixed ShortsCaptions.tsx (e9dc640, zero post-speech replay), 1080x1920 30fps CRF-16
- Optional --upload pushes directly to mayachaya-shorts-s{3,4,5,6} (x-upsert: true)

Usage examples:
  python3 studio/scripts/build_batch_200.py --sheet 3 --mode audio --resume
  python3 studio/scripts/build_batch_200.py --sheet 3 --mode render --resume --upload
  python3 studio/scripts/build_batch_200.py --sheet 3 --only 101,102 --mode all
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
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
CATALOG = STUDIO / "src/epics/catalog"
FPS = 30

SHEET_FILES = {
    3: ("scripts_101_150.json", "mayachaya-shorts-s3"),
    4: ("scripts_151_200.json", "mayachaya-shorts-s4"),
    5: ("scripts_201_250.json", "mayachaya-shorts-s5"),
    6: ("scripts_251_300.json", "mayachaya-shorts-s6"),
}

DEFAULT_CHATTERBOX = Path("/media/surya/windows/mayaChaya-tools/chatterbox")
DEFAULT_REF_WAV = "/media/surya/windows/mayaChaya-tools/audio-lib/dreams-base-ref-24k.wav"
DEFAULT_BGM = "/media/surya/windows/mayaChaya-tools/audio-lib/bansuri-e-bass-pd.ogg"


def split_sentences(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]


def build_prop_placements(prop_ids: list[str]) -> list[dict]:
    slots = [(110, 868, 0.92), (610, 868, 0.92), (360, 862, 0.85), (260, 875, 0.80)]
    return [
        {"id": pid, "x": slots[i][0], "y": slots[i][1], "scale": slots[i][2]}
        for i, pid in enumerate(prop_ids[:4])
    ]


def build_puppets(entry: dict, beat_idx: int, total: int) -> list[dict]:
    chars = entry["characters"]
    tags = entry.get("nameTags", [])
    xs = [360] if len(chars) == 1 else ([220, 500] if len(chars) == 2 else [165, 360, 555])
    scale = 1.08 if len(chars) <= 2 else 0.98
    active = beat_idx % len(chars)
    puppets = []
    for i, preset in enumerate(chars[:3]):
        is_act = i == active
        pup = {
            "preset": preset,
            "x": xs[i],
            "y": 890,
            "scale": scale,
            "facing": "right" if xs[i] < 340 else ("left" if xs[i] > 380 else "front"),
            "leftArm": "rest" if is_act else "namaste",
            "rightArm": "speak" if is_act else "rest",
            "speaking": is_act,
            "action": "bow_deep" if (is_act and beat_idx == total - 1) else "idle",
        }
        if beat_idx == 0 and i < len(tags):
            pup["nameTag"] = tags[i]
        puppets.append(pup)
    return puppets


def load_sheet_entries(sheet: int) -> tuple[list[dict], str]:
    fname, bucket = SHEET_FILES[sheet]
    spec_path = CATALOG / fname.replace("scripts_", "director_specs_")
    if spec_path.exists():
        data = json.loads(spec_path.read_text(encoding="utf-8"))
        return data["specs"], bucket
    data = json.loads((CATALOG / fname).read_text(encoding="utf-8"))
    return data["scripts"], bucket


def build_audio_and_story(entry: dict, ref_wav: str, bgm_path: str, sheet: int, model, ta) -> tuple[Path, Path]:
    sid = int(entry["id"])
    slug = f"epic-short-{sid}"
    audio_dir = STUDIO / f"public/assets/sheet{sheet}"
    stories_dir = STUDIO / f"src/epics/stories/sheet{sheet}"
    audio_dir.mkdir(parents=True, exist_ok=True)
    stories_dir.mkdir(parents=True, exist_ok=True)
    out_mp3 = audio_dir / f"{slug}.mp3"
    out_json = stories_dir / f"{slug}.json"

    built_beats = []
    vo_inputs: list[str] = []
    filter_parts: list[str] = []
    cursor = 0.60

    # Prefer pre-analyzed director_specs beat array (zero render-time guesswork).
    spec_beats = entry.get("beats")
    if spec_beats:
        beat_count = len(spec_beats)
    else:
        dialogues = entry["dialogues"]
        beat_count = len(dialogues)
        props = build_prop_placements(entry.get("props", []))
        vfx_list = [
            {"type": v, "intensity": 0.72, **({"y": 430} if v == "rays" else {})}
            for v in entry.get("vfx", [])
        ]

    with tempfile.TemporaryDirectory(prefix=f"mc_b{sid}_") as td:
        work = Path(td)
        for i in range(beat_count):
            sb = spec_beats[i] if spec_beats else None
            text = sb["text"] if sb else entry["dialogues"][i]
            tts_text = (sb.get("tts_text") if sb else None) or text
            # Emotion-based pacing & warmth (calm storytelling, slightly lifted hook/climax, serene closing)
            if i == beat_count - 1:
                exag = 0.43
            elif i == 0:
                exag = 0.50
            elif i == beat_count - 2:
                exag = 0.52
            else:
                exag = 0.46
            model.prepare_conditionals(ref_wav, exaggeration=exag)
            sents = split_sentences(tts_text)
            parts = []
            for si, sent in enumerate(sents):
                raw = work / f"raw_{i}_{si}.wav"
                pt = work / f"trim_{i}_{si}.wav"
                wc = max(1, len(sent.split()))
                min_s, max_s = max(0.55, wc * 0.22), max(4.8, wc * 0.96)
                for temp, rep in [(0.66, 1.85), (0.54, 2.0), (0.48, 2.1)]:
                    wav = model.generate(
                        sent, language_id="en", exaggeration=exag,
                        cfg_weight=0.50, temperature=temp, repetition_penalty=rep,
                    )
                    ta.save(str(raw), wav, model.sr)
                    subprocess.run(
                        [
                            "ffmpeg", "-y", "-v", "error", "-i", str(raw),
                            "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=0.91",
                            "-ar", "48000", "-ac", "2", str(pt),
                        ],
                        check=True,
                    )
                    d = float(subprocess.check_output(
                        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(pt)]
                    ).decode().strip())
                    if min_s <= d <= max_s:
                        break
                parts.append(pt)

            trim = work / f"trim_{i}.wav"
            if len(parts) == 1:
                shutil.copy2(str(parts[0]), str(trim))
            else:
                sil = work / f"sil_{i}.wav"
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "0.52", str(sil)], check=True)
                ct = work / f"c_{i}.txt"
                ct.write_text("\n".join(f"file '{p}'" for k, pf in enumerate(parts) for p in ([pf, sil] if k < len(parts) - 1 else [pf])) + "\n")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(ct), "-ar", "48000", "-ac", "2", str(trim)], check=True)

            dur = float(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(trim)]
            ).decode().strip())
            start_s = round(cursor, 3)
            end_s = round(cursor + dur, 3)
            pause_after = 1.9 if i == beat_count - 1 else 0.88
            beat = {
                "id": f"b{i+1}",
                "set": sb["set"] if sb else entry["set"],
                "text": text,
                **({"title": entry["title"].upper(), "subtitle": entry["subtitle"].upper()} if i == 0 else {}),
                **({"partBadge": entry["partBadge"]} if (i == 0 and entry.get("partBadge")) else {}),
                "highlightColor": "#ffe48f",
                "auraAtX": sb["auraAtX"] if sb else 360,
                **({"camera": sb["camera"]} if (sb and sb.get("camera")) else {}),
                "startS": start_s,
                "endS": end_s,
                "startFrame": int(round(start_s * FPS)),
                "spokenEndFrame": int(round(end_s * FPS)),
                "endFrame": int(round((end_s + pause_after) * FPS)),
                "puppets": sb["puppets"] if sb else build_puppets(entry, i, beat_count),
                "props": sb["props"] if sb else props,
                "vfx": sb["vfx"] if sb else vfx_list,
            }
            built_beats.append(beat)
            vo_inputs.extend(["-i", str(trim)])
            filter_parts.append(f"[{i+1}:a]adelay={int(round(start_s*1000))}|{int(round(start_s*1000))}[v{i}]")
            cursor = end_s + pause_after

        total_dur = round(cursor, 3)
        bgm_off = entry["audio"]["bgm_offset"]
        vo_lbl = "".join(f"[v{i}]" for i in range(beat_count))
        fc = (
            ";".join(filter_parts)
            + f";{vo_lbl}amix=inputs={beat_count}:normalize=0,highpass=f=65,equalizer=f=3000:t=q:w=1.2:g=0.9,volume=1.12[vo];"
            + f"[0:a]atrim=start={bgm_off:.1f}:end={bgm_off + total_dur:.3f},asetpts=PTS-STARTPTS,"
            + f"aresample=48000,highpass=f=80,equalizer=f=2200:t=q:w=1.2:g=-3.0,afade=t=in:st=0:d=1.2,afade=t=out:st={total_dur - 2.4:.2f}:d=2.4,volume=0.38[bgm];"
            + "[bgm][vo]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15.5:TP=-1.5:LRA=9[out]"
        )
        tmp_mp3 = work / "mix.mp3"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", bgm_path, *vo_inputs, "-filter_complex", fc, "-map", "[out]", "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(tmp_mp3)],
            check=True,
        )
        shutil.move(str(tmp_mp3), str(out_mp3))

    timing = {
        "title": entry["title"],
        "subtitle": entry["subtitle"],
        "fps": FPS,
        "durationS": total_dur,
        "durationInFrames": int(round(total_dur * FPS)),
        "audioFile": f"assets/sheet{sheet}/{slug}.mp3",
        "beats": built_beats,
    }
    out_json.write_text(json.dumps(timing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_json, out_mp3


def render_mp4(sheet: int, sid: int, concurrency: int) -> Path:
    slug = f"epic-short-{sid}"
    story_json = STUDIO / f"src/epics/stories/sheet{sheet}/{slug}.json"
    out_dir = STUDIO / f"out/sheet{sheet}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = out_dir / f"{slug}.mp4"
    tmp_mp4 = out_dir / f".tmp-{slug}.mp4"
    story = json.loads(story_json.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix=f"mc_r_{sid}_") as td:
        props = Path(td) / "props.json"
        props.write_text(json.dumps({"story": story}), encoding="utf-8")
        subprocess.run(
            [
                str(STUDIO / "node_modules/.bin/remotion"), "render",
                "src/index.ts", "EpicShortDynamic", str(tmp_mp4),
                f"--props={props}", "--crf=16", f"--concurrency={concurrency}", "--is-production=false",
            ],
            cwd=STUDIO, check=True,
        )
    tmp_mp4.replace(out_mp4)
    return out_mp4


def upload_mp4(bucket: str, mp4: Path, retries: int = 5) -> int:
    supa = os.environ["SUPABASE_URL"].rstrip("/")
    key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    data = mp4.read_bytes()
    url = f"{supa}/storage/v1/object/{bucket}/{mp4.name}"
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(
                url,
                data=data,
                method="POST",
                headers={
                    "apikey": key,
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "video/mp4",
                    "x-upsert": "true",
                },
            )
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.status
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                wait = min(30, 3 * attempt)
                print(f"UPLOAD_RETRY {mp4.name} attempt {attempt}/{retries} ({exc}) waiting {wait}s", flush=True)
                time.sleep(wait)
    assert last_err is not None
    raise last_err


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", type=int, choices=[3, 4, 5, 6], required=True)
    ap.add_argument("--mode", choices=["audio", "render", "all"], default="audio")
    ap.add_argument("--only", default="")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--upload", action="store_true")
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--ref-wav", default=os.getenv("MC_REF_WAV", DEFAULT_REF_WAV))
    ap.add_argument("--bgm", default=os.getenv("MC_BGM_PATH", DEFAULT_BGM))
    ap.add_argument("--chatterbox-root", default=os.getenv("MC_CHATTERBOX_ROOT", str(DEFAULT_CHATTERBOX)))
    args = ap.parse_args()

    entries, bucket = load_sheet_entries(args.sheet)
    if args.only:
        want = {x.strip() for x in args.only.split(",") if x.strip()}
        entries = [e for e in entries if e["id"] in want]

    model = ta = None
    if args.mode in ("audio", "all"):
        cb = Path(args.chatterbox_root)
        if cb.exists():
            os.environ.setdefault("HF_HOME", str(cb / "hf-cache"))
            os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(cb / "hf-cache" / "hub"))
            os.environ.setdefault("TORCH_HOME", str(cb / "hf-cache" / "torch"))
            sys.path.insert(0, str(cb / "pkgs"))
        import torch
        import torchaudio as ta_mod
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        ta = ta_mod
        torch.set_num_threads(max(1, min(args.threads, os.cpu_count() or 1)))
        model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        model.prepare_conditionals(args.ref_wav, exaggeration=0.46)

    for idx, e in enumerate(entries, 1):
        sid = int(e["id"])
        t0 = time.time()
        mp3 = STUDIO / f"public/assets/sheet{args.sheet}/epic-short-{sid}.mp3"
        sj = STUDIO / f"src/epics/stories/sheet{args.sheet}/epic-short-{sid}.json"
        if args.mode in ("audio", "all"):
            if not (args.resume and mp3.exists() and sj.exists()):
                build_audio_and_story(e, args.ref_wav, args.bgm, args.sheet, model, ta)
                print(f"[{idx}/{len(entries)}] AUDIO_OK #{sid} ({time.time()-t0:.1f}s)", flush=True)
        if args.mode in ("render", "all"):
            mp4 = STUDIO / f"out/sheet{args.sheet}/epic-short-{sid}.mp4"
            if not (args.resume and mp4.exists()):
                mp4 = render_mp4(args.sheet, sid, args.concurrency)
                print(f"[{idx}/{len(entries)}] RENDER_OK #{sid} ({mp4.stat().st_size//1024}KB)", flush=True)
            if args.upload:
                st = upload_mp4(bucket, mp4)
                print(f"[{idx}/{len(entries)}] UPLOAD_OK #{sid} -> {bucket}/{mp4.name} HTTP {st}", flush=True)


if __name__ == "__main__":
    main()
