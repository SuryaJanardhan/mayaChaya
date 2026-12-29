#!/usr/bin/env python3
"""
Rebuild Sheet 2 Shorts (#51-#100) using exact Sheet 1 Chatterbox audio engine + real PD bansuri BGM
+ fixed captions (e9dc640) + layout v2 visuals, verify decode, and upsert into Supabase mayachaya-shorts-s2.

Reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY from environment (zero secrets in Git).
Usage:
  /home/antigravity/mayachaya-tools/chatterbox/venv/bin/python studio/scripts/rebuild_sheet2_s1_audio.py
  /home/antigravity/mayachaya-tools/chatterbox/venv/bin/python studio/scripts/rebuild_sheet2_s1_audio.py --ids 51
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
STORIES_DIR = STUDIO / "src/epics/stories"
ASSETS_DIR = STUDIO / "public/assets"
OUT_DIR = STUDIO / "out"
CATALOG = STUDIO / "src/epics/catalog/scripts_50_v2.json"

CHATTERBOX_HOME = Path("/home/antigravity/mayachaya-tools/chatterbox")
AUDIO_LIB = Path("/home/antigravity/mayachaya-tools/audio-lib")
REF_WAV = str(AUDIO_LIB / "dreams-base-ref-24k.wav")
BGM_PATH = AUDIO_LIB / "bansuri-e-bass-pd.ogg"
BUCKET = "mayachaya-shorts-s2"

FPS = 30
SR = 48000
SENTENCE_PAUSE = 0.46
BEAT_PAUSE = 0.78
TAIL_PAUSE = 1.80

os.environ.setdefault("HF_HOME", str(CHATTERBOX_HOME / "hf-cache"))
os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(CHATTERBOX_HOME / "hf-cache" / "hub"))
os.environ.setdefault("TORCH_HOME", str(CHATTERBOX_HOME / "hf-cache" / "torch"))


def wrap_word_boundary(title: str, max_chars: int = 24) -> str:
    t = title.upper().strip()
    if len(t) <= max_chars:
        return t
    kept = []
    for w in t.split():
        if sum(len(x) for x in kept) + len(kept) + len(w) > max_chars:
            break
        kept.append(w)
    return " ".join(kept) if kept else t.split()[0]


def ffprobe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]
        ).decode().strip()
    )


def generate_sentence(model, ta, text: str, out_wav: Path, tag: str) -> float:
    """Generate sentence with exact Sheet 1 params; retry once with tighter settings if runaway."""
    t0 = time.time()
    wav = model.generate(
        text,
        language_id="en",
        exaggeration=0.46,
        cfg_weight=0.50,
        temperature=0.68,
        repetition_penalty=1.8,
    )
    ta.save(str(out_wav), wav, model.sr)
    dur = ffprobe_dur(out_wav)
    max_ok = max(6.0, len(text.split()) * 0.85 + 2.5)
    print(f"  [{tag}] {dur:.2f}s (gen {time.time() - t0:.1f}s)", flush=True)

    if dur > max_ok:
        retry_wav = out_wav.with_name(out_wav.stem + "_retry.wav")
        t1 = time.time()
        wav2 = model.generate(
            text,
            language_id="en",
            exaggeration=0.46,
            cfg_weight=0.50,
            temperature=0.55,
            repetition_penalty=2.0,
        )
        ta.save(str(retry_wav), wav2, model.sr)
        dur2 = ffprobe_dur(retry_wav)
        print(f"  [{tag}] RETRY {dur2:.2f}s (was {dur:.2f}s > {max_ok:.1f}s, gen {time.time() - t1:.1f}s)", flush=True)
        if dur2 < dur:
            shutil.move(str(retry_wav), str(out_wav))
            dur = dur2
        else:
            retry_wav.unlink(missing_ok=True)
    return dur


def build_audio(sid: int, spec_path: Path, model, ta) -> tuple[Path, Path, float]:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    slug = f"epic-short-{sid:02d}"
    out_mp3 = ASSETS_DIR / f"{slug}.mp3"
    out_json = STORIES_DIR / f"{slug}.json"
    cache_dir = CHATTERBOX_HOME / f"lines-s1audio-{slug}"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Ensure word-boundary title
    if spec["beats"] and "title" in spec["beats"][0]:
        spec["beats"][0]["title"] = wrap_word_boundary(spec["beats"][0]["title"], 24)

    cursor = 0.60
    built_beats = []
    with tempfile.TemporaryDirectory(prefix=f"mc_s1_{slug}_") as td:
        work = Path(td)
        vo_inputs = []
        filter_parts = []

        for i, beat in enumerate(spec["beats"]):
            sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", beat["text"].strip()) if s.strip()]
            trim = work / f"trim_{i}.wav"
            part_files = []

            for si, sent in enumerate(sentences):
                raw = cache_dir / f"raw_{i}_{beat['id']}_s{si}.wav"
                part_trim = work / f"trim_{i}_s{si}.wav"
                if not raw.exists():
                    generate_sentence(model, ta, sent, raw, f"{slug}.{beat['id']}.s{si}")
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error", "-i", str(raw),
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=0.94",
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
                    ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", f"{SENTENCE_PAUSE:.3f}", str(sil)],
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
                    ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-ar", str(SR), "-ac", "2", str(trim)],
                    check=True,
                )

            dur = ffprobe_dur(trim)
            start_s = round(cursor, 3)
            end_s = round(cursor + dur, 3)
            pause_after = TAIL_PAUSE if i == len(spec["beats"]) - 1 else BEAT_PAUSE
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
        bgm_offset = (sid * 9) % 72
        vo_labels = "".join(f"[v{i}]" for i in range(len(spec["beats"])))
        fc = (
            ";".join(filter_parts)
            + f";{vo_labels}amix=inputs={len(spec['beats'])}:normalize=0,"
            + "highpass=f=65,equalizer=f=3000:t=q:w=1.2:g=0.9,volume=1.12[vo];"
            + f"[0:a]atrim=start={bgm_offset:.1f}:end={bgm_offset + total_dur:.3f},asetpts=PTS-STARTPTS,"
            + f"aresample={SR},highpass=f=80,equalizer=f=2200:t=q:w=1.2:g=-3.0,"
            + f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0.1, total_dur - 2.4):.2f}:d=2.4,volume=0.38[bgm];"
            + "[bgm][vo]amix=inputs=2:duration=first:normalize=0,"
            + "loudnorm=I=-15.5:TP=-1.5:LRA=9[out]"
        )
        tmp_out = work / "mix.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(BGM_PATH), *vo_inputs,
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
    return out_mp3, out_json, total_dur


def render_and_verify(timing_json: Path, out_mp4: Path) -> None:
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
                print(f"RETRY render {out_mp4.name} ({attempt + 1}/2)", flush=True)
                time.sleep(5)
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(out_mp4), "-f", "null", "-"], check=True)
    finally:
        Path(props_path).unlink(missing_ok=True)


def upload_supabase(out_mp4: Path, supa_url: str, supa_key: str) -> int:
    data = out_mp4.read_bytes()
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(
                f"{supa_url}/storage/v1/object/{BUCKET}/{out_mp4.name}",
                data=data,
                method="POST",
                headers={
                    "apikey": supa_key,
                    "Authorization": f"Bearer {supa_key}",
                    "Content-Type": "video/mp4",
                    "x-upsert": "true",
                },
            )
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.status
        except Exception as e:
            if attempt == 3:
                raise
            print(f"RETRY_UPLOAD {out_mp4.name} attempt={attempt} err={e}", flush=True)
            time.sleep(3 * attempt)
    raise RuntimeError("Unreachable")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*", type=int, help="Optional subset of IDs (default: 51..100)")
    args = ap.parse_args()

    supa_url = os.environ["SUPABASE_URL"].rstrip("/")
    supa_key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    assert Path(REF_WAV).exists(), f"Missing {REF_WAV}"
    assert BGM_PATH.exists(), f"Missing {BGM_PATH}"

    ids = args.ids if args.ids else list(range(51, 101))
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    torch.set_num_threads(max(1, os.cpu_count() or 4))
    t0 = time.time()
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    model.prepare_conditionals(REF_WAV, exaggeration=0.46)
    print(f"CHATTERBOX_READY_WITH_REF in {time.time() - t0:.1f}s (ids={len(ids)})", flush=True)

    rendered = 0
    uploaded = 0
    for sid in ids:
        ts = time.time()
        spec_path = STORIES_DIR / f"spec_{sid}_auto.json"
        if not spec_path.exists():
            print(f"SKIP #{sid}: missing {spec_path}", flush=True)
            continue
        print(f"=== START #{sid} ===", flush=True)
        _, timing_json, dur = build_audio(sid, spec_path, model, ta)
        out_mp4 = OUT_DIR / f"epic-short-{sid:02d}.mp4"
        render_and_verify(timing_json, out_mp4)
        rendered += 1
        status = upload_supabase(out_mp4, supa_url, supa_key)
        uploaded += 1
        print(f"DONE #{sid} dur={dur:.2f}s bytes={out_mp4.stat().st_size} supa={status} elapsed={time.time() - ts:.1f}s [{rendered}/{len(ids)}]", flush=True)

    print(f"ALL_DONE rendered={rendered}/{len(ids)} uploaded={uploaded}/{len(ids)}", flush=True)


if __name__ == "__main__":
    main()
