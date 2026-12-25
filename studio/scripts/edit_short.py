#!/usr/bin/env python3
"""
Edit & re-render a single mayaChaya Short (#51-#100) without touching any other video.

How per-scene editing works:
- Every video's editable source lives in Git:
    studio/src/epics/stories/spec_<id>_auto.json   (beats, text, set, puppets, poses, pauses, title)
    studio/src/epics/stories/epic-short-<id>.json  (compiled frame-timing manifest)
- Per-sentence audio WAVs are cached outside Git:
    /home/antigravity/mayachaya-tools/chatterbox/lines-epic-short-<id>/raw_<i>_b<n>_s<s>.wav

Usage:
  # Visual-only edit (changed set/puppets/pose/title/auraAtX in spec_<id>_auto.json) -> FAST (no TTS!)
  python3 studio/scripts/edit_short.py 55 --visual-only

  # Text edit on one beat (only clears cached WAVs for beat b3, keeps all others!)
  /home/antigravity/mayachaya-tools/chatterbox/venv/bin/python studio/scripts/edit_short.py 55 --regen-beat b3

  # Full rebuild of one video's audio + visuals
  /home/antigravity/mayachaya-tools/chatterbox/venv/bin/python studio/scripts/edit_short.py 55 --regen-all
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
STORIES_DIR = STUDIO / "src/epics/stories"
OUT_DIR = STUDIO / "out"
CATALOG = STUDIO / "src/epics/catalog/scripts_50_v2.json"
CHATTERBOX_HOME = Path("/home/antigravity/mayachaya-tools/chatterbox")

sys.path.insert(0, str(STUDIO / "scripts"))
from batch_generate_50_v2 import build_audio_chatterbox, load_chatterbox, render_short


def sync_visuals_only(spec_path: Path, timing_path: Path) -> None:
    """Copy updated visual/metadata fields from spec JSON into compiled timing JSON without changing audio timing."""
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    timing = json.loads(timing_path.read_text(encoding="utf-8"))
    assert len(spec["beats"]) == len(timing["beats"]), "Beat count changed; omit --visual-only to rebuild audio timing."

    timing["title"] = spec["title"]
    timing["subtitle"] = spec["subtitle"]
    for sb, tb in zip(spec["beats"], timing["beats"]):
        for key in ("set", "puppets", "highlightColor", "auraAtX", "title", "subtitle", "camera", "vfx"):
            if key in sb:
                tb[key] = sb[key]
            elif key in tb and key in ("auraAtX", "title", "subtitle", "camera", "vfx"):
                tb.pop(key, None)
    timing_path.write_text(json.dumps(timing, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def clear_beat_cache(slug: str, beat_id: str | None) -> int:
    cache_dir = CHATTERBOX_HOME / f"lines-{slug}"
    if not cache_dir.exists():
        return 0
    pattern = f"raw_*_{beat_id}_s*.wav" if beat_id else "raw_*.wav"
    removed = 0
    for f in cache_dir.glob(pattern):
        f.unlink()
        removed += 1
    return removed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("id", help="Script ID, e.g. 55")
    ap.add_argument("--visual-only", action="store_true", help="Skip TTS and re-render only visual/layout edits")
    ap.add_argument("--regen-beat", default=None, help="Clear cached WAVs only for one beat id (e.g. b3) and rebuild")
    ap.add_argument("--regen-all", action="store_true", help="Clear all cached WAVs for this Short and rebuild")
    ap.add_argument("--ref-wav", default=None)
    ap.add_argument("--bgm", default=None)
    args = ap.parse_args()

    sid = args.id
    slug = f"epic-short-{sid}"
    spec_path = STORIES_DIR / f"spec_{sid}_auto.json"
    timing_path = STORIES_DIR / f"{slug}.json"
    out_mp4 = OUT_DIR / f"{slug}.mp4"

    if not spec_path.exists():
        sys.exit(f"Missing spec file: {spec_path}")

    if args.visual_only:
        if not timing_path.exists():
            sys.exit(f"Missing timing JSON (run full build first): {timing_path}")
        sync_visuals_only(spec_path, timing_path)
        print(f"VISUAL_SYNC_OK [{slug}] (0 TTS regenerated)", flush=True)
    else:
        if args.regen_all:
            n = clear_beat_cache(slug, None)
            print(f"CACHE_CLEARED [{slug}] all ({n} wavs)", flush=True)
        elif args.regen_beat:
            n = clear_beat_cache(slug, args.regen_beat)
            print(f"CACHE_CLEARED [{slug}] beat={args.regen_beat} ({n} wavs)", flush=True)

        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        model = load_chatterbox()
        bgm_path = Path(args.bgm) if args.bgm else None
        _, timing_path = build_audio_chatterbox(spec, model, args.ref_wav, bgm_path)

    render_short(timing_path, out_mp4)

    # Mark edited video back to pending_review in catalog
    if CATALOG.exists():
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        for entry in data["scripts"]:
            if entry["id"] == sid:
                entry["local_render"] = f"studio/out/{slug}.mp4"
                entry["review_status"] = "pending_review"
                break
        CATALOG.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"EDIT_DONE [{slug}] -> {out_mp4}", flush=True)


if __name__ == "__main__":
    main()
