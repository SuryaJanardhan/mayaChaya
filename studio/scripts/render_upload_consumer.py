#!/usr/bin/env python3
"""Resilient standalone Render+Upload consumer for mayaChaya Sheets 3-6.

Runs safely alongside the live Audio Producer (`task-3384`) so TTS never stops.
Unlike the first thread version, a transient DNS/network outage NEVER kills this
worker: failed uploads stay unrecorded and retry automatically on the next pass
while rendering keeps making forward progress.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
OUT = STUDIO / "out"
UPLOADED_IDX = OUT / "uploaded_index.json"
LOG_PATH = OUT / "render_upload_consumer.log"

SHEETS = [
    (3, "mayachaya-shorts-s3", range(101, 151)),
    (4, "mayachaya-shorts-s4", range(151, 201)),
    (5, "mayachaya-shorts-s5", range(201, 251)),
    (6, "mayachaya-shorts-s6", range(251, 301)),
]


def load_env() -> None:
    dreams_env = Path("/home/surya/Desktop/Dreams/.env")
    if dreams_env.exists():
        for line in dreams_env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                if k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"):
                    os.environ[k] = v.strip().strip('"').strip("'")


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
    return set()


def save_uploaded(uploaded: set[str]) -> None:
    tmp = UPLOADED_IDX.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(uploaded, key=lambda x: int(x)), indent=2) + "\n", encoding="utf-8")
    tmp.replace(UPLOADED_IDX)


def main() -> None:
    load_env()
    sys.path.insert(0, str(STUDIO / "scripts"))
    import build_batch_200 as bb

    uploaded = load_uploaded()
    log(f"=== CONSUMER STARTED (concurrency=3, resilient upload retry, uploaded={len(uploaded)}/200) ===")

    while len(uploaded) < 200:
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
                    try:
                        log(f"RENDER start #{sid} (sheet{sheet})...")
                        mp4 = bb.render_mp4(sheet, sid, concurrency=3)
                        log(f"RENDER_OK #{sid} ({mp4.stat().st_size//1024}KB, {time.time()-t0:.1f}s)")
                    except Exception as exc:
                        log(f"RENDER_ERR #{sid}: {exc} (will retry)")
                        continue

                try:
                    st = bb.upload_mp4(bucket, mp4, retries=2)
                    # Also keep unified bucket mayachaya-all-300 in sync (canonical key epic-short-NNN.mp4)
                    all_url_name = f"epic-short-{sid:03d}.mp4"
                    import urllib.request
                    req = urllib.request.Request(
                        f"{os.environ['SUPABASE_URL'].rstrip('/')}/storage/v1/object/mayachaya-all-300/{all_url_name}",
                        data=mp4.read_bytes(), method="POST",
                        headers={
                            "apikey": os.environ["SUPABASE_SERVICE_ROLE_KEY"],
                            "Authorization": f"Bearer {os.environ['SUPABASE_SERVICE_ROLE_KEY']}",
                            "Content-Type": "video/mp4",
                            "x-upsert": "true",
                        },
                    )
                    with urllib.request.urlopen(req, timeout=180) as r:
                        all_st = r.status
                    uploaded.add(sid_s)
                    save_uploaded(uploaded)
                    log(f"UPLOAD_OK #{sid} -> {bucket}/{mp4.name} HTTP {st} + mayachaya-all-300/{all_url_name} HTTP {all_st} (total_uploaded={len(uploaded)}/200)")
                except Exception as exc:
                    log(f"UPLOAD_DEFER #{sid}: {exc} (keeping local MP4, continuing renders)")

        if not did_work:
            time.sleep(10)
        else:
            time.sleep(4)

    log("=== ALL_200_RENDERED_AND_UPLOADED ===")


if __name__ == "__main__":
    main()
