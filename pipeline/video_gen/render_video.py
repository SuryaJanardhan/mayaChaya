#!/usr/bin/env python3
"""Module 3: video_gen — Balanced Nihar-Explains-style compositor + R2 uploader.

Visual hierarchy:
  1. Verified source_video / source_image with editorial framing + citation bar
  2. Clean dark/editorial data_card (headline, bullets, highlighted primary quote)
  3. Clean text_card fallback
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import EpisodeSpec  # noqa: E402
from reviewers.gatekeeper import run_gatekeeper  # noqa: E402
from video_gen.copyright_check import enforce_copyright_fallback  # noqa: E402
from video_gen.intro_outro import build_intro, build_outro  # noqa: E402
from video_gen.thumbnail_gen import generate_thumbnail  # noqa: E402

WIDTH, HEIGHT = 1920, 1080


def load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def render_editorial_card(seg: dict, out_png: Path, title_font, body_font, small_font) -> None:
    img = Image.new("RGB", (WIDTH, HEIGHT), (15, 18, 25))
    draw = ImageDraw.Draw(img)

    # Subtle editorial grid accent
    draw.rectangle([80, 80, WIDTH - 80, HEIGHT - 80], outline=(42, 50, 68), width=2)
    draw.rectangle([80, 80, 92, 220], fill=(239, 68, 68))

    chapter = seg.get("chapter", "ANALYSIS").upper()
    draw.text((120, 92), chapter, fill=(239, 68, 68), font=small_font)

    headline = seg.get("headline") or "Key Breakdown"
    draw.text((120, 145), headline[:64], fill=(244, 246, 250), font=title_font)

    y = 290
    for pt in seg.get("body_points", [])[:4]:
        wrapped = textwrap.wrap(f"• {pt}", width=58)
        for line in wrapped:
            draw.text((140, y), line, fill=(203, 213, 225), font=body_font)
            y += 54
        y += 14

    quote = seg.get("highlight_quote", "").strip()
    if quote:
        box_top = max(y + 20, 680)
        draw.rectangle([120, box_top, WIDTH - 120, box_top + 170], fill=(30, 36, 48), outline=(239, 68, 68), width=3)
        q_lines = textwrap.wrap(f'"{quote}"', width=62)[:3]
        qy = box_top + 28
        for ql in q_lines:
            draw.text((150, qy), ql, fill=(254, 240, 138), font=body_font)
            qy += 46

    prov = seg.get("provenance") or {}
    source_label = prov.get("source_url", "Original Editorial Graphic")
    draw.text((120, HEIGHT - 125), f"Source: {source_label}", fill=(148, 163, 184), font=small_font)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def upload_to_r2(local_dir: Path, episode_id: str) -> None:
    try:
        import boto3  # type: ignore
    except ImportError as exc:
        raise RuntimeError("boto3 is required for --upload-r2. Install pipeline/requirements.txt") from exc

    endpoint = os.environ["R2_ENDPOINT_URL"]
    bucket = os.environ["R2_BUCKET"]
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
    )
    for fname in ["final.mp4", "thumbnail.png", "captions.srt", "metadata.json"]:
        fpath = local_dir / fname
        if fpath.exists():
            key = f"queue/{episode_id}/{fname}"
            client.upload_file(str(fpath), bucket, key)
            print(f"[video_gen] Uploaded -> s3://{bucket}/{key}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render video from episode.json + audio artifacts.")
    parser.add_argument("--episode", required=True)
    parser.add_argument("--audio-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--channel-name", default="THE REAL LEDGER")
    parser.add_argument("--with-intro-outro", action="store_true", help="Prepend generic intro and append outro")
    parser.add_argument("--upload-r2", action="store_true")
    parser.add_argument("--allow-silent-mock", action="store_true")
    parser.add_argument("--skip-review", action="store_true")
    args = parser.parse_args()

    spec = EpisodeSpec.from_json(Path(args.episode))
    warnings = enforce_copyright_fallback(spec.segments)
    for w in warnings:
        print(f"[copyright_check] {w}")

    audio_dir = Path(args.audio_dir)
    timestamps = json.loads((audio_dir / "timestamps.json").read_text(encoding="utf-8"))
    ts_map = {t["id"]: t for t in timestamps}

    out_dir = Path(args.out_dir)
    clips_dir = out_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    title_font = load_font(58)
    body_font = load_font(36)
    small_font = load_font(26)

    concat_entries: list[str] = []
    for seg in spec.segments:
        t = ts_map[seg.id]
        dur = max(0.5, float(t["end_sec"]) - float(t["start_sec"]))
        png_path = clips_dir / f"{seg.id}.png"
        mp4_path = clips_dir / f"{seg.id}.mp4"

        if seg.visual_kind == "source_image" and seg.asset_path and Path(seg.asset_path).exists():
            src_img = Image.open(seg.asset_path).convert("RGB").resize((WIDTH, HEIGHT))
            src_img.save(png_path)
        else:
            from dataclasses import asdict
            render_editorial_card(asdict(seg), png_path, title_font, body_font, small_font)

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-loop",
                "1",
                "-i",
                str(png_path),
                "-t",
                f"{dur:.3f}",
                "-vf",
                "scale=1920:1080,fps=30,format=yuv420p",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                str(mp4_path),
            ],
            check=True,
        )
        concat_entries.append(f"file '{mp4_path.resolve()}'")

    concat_txt = out_dir / "video_concat.txt"
    concat_txt.write_text("\n".join(concat_entries) + "\n", encoding="utf-8")

    silent_mp4 = out_dir / "silent.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)],
        check=True,
    )

    body_mp4 = out_dir / "body.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(silent_mp4),
            "-i",
            str(audio_dir / "audio.wav"),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(body_mp4),
        ],
        check=True,
    )

    final_mp4 = out_dir / "final.mp4"
    if args.with_intro_outro:
        intro_mp4 = build_intro(args.channel_name, "Politics • Business • Tech — Real Math", clips_dir / "intro.mp4")
        outro_mp4 = build_outro(args.channel_name, "Question the headline. Follow the numbers.", clips_dir / "outro.mp4")
        wrap_txt = out_dir / "wrap_concat.txt"
        wrap_txt.write_text(
            f"file '{intro_mp4.resolve()}'\nfile '{body_mp4.resolve()}'\nfile '{outro_mp4.resolve()}'\n",
            encoding="utf-8",
        )
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(wrap_txt), "-c", "copy", str(final_mp4)],
            check=True,
        )
    else:
        final_mp4.write_bytes(body_mp4.read_bytes())

    hook_text = spec.title.split("—")[0].strip()
    generate_thumbnail(hook_text, args.channel_name, out_dir / "thumbnail.png")

    (out_dir / "captions.srt").write_text((audio_dir / "captions.srt").read_text(encoding="utf-8"), encoding="utf-8")
    metadata = {
        "episode_id": spec.episode_id,
        "channel_key": spec.channel_key,
        "language": spec.language,
        "title": spec.title,
        "description": spec.description,
        "tags": spec.tags,
        "privacy_status": spec.privacy_status,
    }
    (out_dir / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[video_gen] Rendered -> {final_mp4}")

    if not args.skip_review:
        report = run_gatekeeper(
            Path(args.episode),
            audio_dir / "audio.wav",
            final_mp4,
            out_dir / "review_report.json",
            allow_silent_mock=args.allow_silent_mock,
        )
        print(f"[gatekeeper] {report.status} (contact sheet: {report.contact_sheet})")
        if report.status != "PASS":
            raise SystemExit("Gatekeeper REJECTED output; aborting upload.")

    if args.upload_r2:
        upload_to_r2(out_dir, spec.episode_id)


if __name__ == "__main__":
    main()
