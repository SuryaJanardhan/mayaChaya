#!/usr/bin/env python3
"""Overlapped multi-core batch pipeline for mayaChaya Sheets 3-6 (#101-#300).

Hardware-tuned for 8 CPU cores / 15 GiB RAM (Chatterbox ~4.5 GB + Remotion ~2.5 GB):
  - Process A (Audio Producer, 4 CPU threads): generates TTS continuously (no render pauses).
  - Process B (Render + Upload Consumer, --concurrency=4): renders & uploads every finished
    story JSON immediately IN PARALLEL with TTS, tracking uploaded IDs in uploaded_index.json
    so restarts never re-upload completed videos.

Wall-clock per video drops from (TTS + Render + Upload) to max(TTS, Render + Upload).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
OUT = STUDIO / "out"
UPLOADED_IDX = OUT / "uploaded_index.json"
LOG_PATH = OUT / "batch_200_parallel.log"

SHEETS = [
    (3, "mayachaya-shorts-s3", range(101, 151)),
    (4, "mayachaya-shorts-s4", range(151, 201)),
    (5, "mayachaya-shorts-s5", range(201, 251)),
    (6, "mayachaya-shorts-s6", range(251, 301)),
]


def load_env() -> dict[str, str]:
    env = os.environ.copy()
    dreams_env = Path("/home/surya/Desktop/Dreams/.env")
    if dreams_env.exists():
        for line in dreams_env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                if k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
                    env[k] = v.strip().strip('"').strip("'")
    return env


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}\n"
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(line)
    print(line, end="", flush=True)


def load_uploaded() -> set[str]:
    if UPLOADED_IDX.exists():
        try:
            return set(json.loads(UPLOADED_IDX.read_text(encoding="utf-8")))
        except Exception:
            pass
    # Seed #101-#147 as already confirmed HTTP 200 in prior batch_200_local.log
    seeded: set[str] = set()
    old_log = OUT / "batch_200_local.log"
    if old_log.exists():
        for line in old_log.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "UPLOAD_OK #" in line and "HTTP 200" in line:
                try:
                    sid = line.split("UPLOAD_OK #", 1)[1].split()[0]
                    seeded.add(sid)
                except Exception:
                    pass
    save_uploaded(seeded)
    return seeded


def save_uploaded(uploaded: set[str]) -> None:
    tmp = UPLOADED_IDX.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(uploaded, key=lambda x: int(x)), indent=2) + "\n", encoding="utf-8")
    tmp.replace(UPLOADED_IDX)


def audio_worker(env: dict[str, str], done_event: threading.Event, err_holder: list[BaseException]) -> None:
    try:
        for sheet, _bucket, _rng in SHEETS:
            # Skip sheets where all 50 audio + story JSONs already exist
            missing = [
                sid for sid in _rng
                if not (
                    (STUDIO / f"public/assets/sheet{sheet}/epic-short-{sid}.mp3").exists()
                    and (STUDIO / f"src/epics/stories/sheet{sheet}/epic-short-{sid}.json").exists()
                )
            ]
            if not missing:
                log(f"AUDIO sheet{sheet}: all 50 already done, skipping.")
                continue
            log(f"AUDIO sheet{sheet}: starting ({len(missing)} missing, threads=4)...")
            subprocess.run(
                [
                    "python3", "-u",
                    str(STUDIO / "scripts/build_batch_200.py"),
                    "--sheet", str(sheet),
                    "--mode", "audio",
                    "--resume",
                    "--threads", "4",
                ],
                env=env,
                check=True,
                stdout=LOG_PATH.open("a", encoding="utf-8"),
                stderr=subprocess.STDOUT,
            )
            log(f"AUDIO sheet{sheet}: FINISHED.")
    except BaseException as exc:
        err_holder.append(exc)
        log(f"AUDIO ERROR: {exc}")
    finally:
        done_event.set()


def render_upload_worker(env: dict[str, str], audio_done: threading.Event, err_holder: list[BaseException]) -> None:
    sys.path.insert(0, str(STUDIO / "scripts"))
    import build_batch_200 as bb

    # Propagate Supabase env into os.environ for bb.upload_mp4
    for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
        if k in env:
            os.environ[k] = env[k]

    uploaded = load_uploaded()
    log(f"RENDER/UPLOAD worker started (concurrency=4, already_uploaded={len(uploaded)})")

    try:
        while True:
            did_work = False
            for sheet, bucket, rng in SHEETS:
                for sid in rng:
                    sid_s = str(sid)
                    if sid_s in uploaded:
                        continue
                    mp3 = STUDIO / f"public/assets/sheet{sheet}/epic-short-{sid}.mp3"
                    sj = STUDIO / f"src/epics/stories/sheet{sheet}/epic-short-{sid}.json"
                    if not (mp3.exists() and sj.exists()):
                        continue

                    did_work = True
                    mp4 = STUDIO / f"out/sheet{sheet}/epic-short-{sid}.mp4"
                    if not mp4.exists():
                        t0 = time.time()
                        log(f"RENDER start #{sid} (sheet{sheet})...")
                        mp4 = bb.render_mp4(sheet, sid, concurrency=4)
                        log(f"RENDER_OK #{sid} ({mp4.stat().st_size//1024}KB, {time.time()-t0:.1f}s)")
                    st = bb.upload_mp4(bucket, mp4, retries=5)
                    uploaded.add(sid_s)
                    save_uploaded(uploaded)
                    log(f"UPLOAD_OK #{sid} -> {bucket}/{mp4.name} HTTP {st} (total_uploaded={len(uploaded)}/200)")

            if audio_done.is_set() and not did_work:
                break
            if not did_work:
                time.sleep(6)
    except BaseException as exc:
        err_holder.append(exc)
        log(f"RENDER/UPLOAD ERROR: {exc}")


def main() -> None:
    env = load_env()
    log("=== LAUNCHING OVERLAPPED 8-CORE PIPELINE (4-thread TTS || 4-worker Render+Upload) ===")
    audio_done = threading.Event()
    errs: list[BaseException] = []

    ta = threading.Thread(target=audio_worker, args=(env, audio_done, errs), daemon=False)
    tr = threading.Thread(target=render_upload_worker, args=(env, audio_done, errs), daemon=False)
    ta.start()
    tr.start()
    ta.join()
    tr.join()

    if errs:
        log(f"PIPELINE FAILED with {len(errs)} error(s): {errs}")
        sys.exit(1)
    log("=== ALL_200_PARALLEL_DONE ===")


if __name__ == "__main__":
    main()
