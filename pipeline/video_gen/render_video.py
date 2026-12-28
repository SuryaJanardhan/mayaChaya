#!/usr/bin/env python3
"""Module 3: video_gen — Light Editorial Documentary Compositor + FFmpeg Zoompan + R2 Upload.

Visual hierarchy (Warm Paper Light Theme):
  1. source_image : Real photo with subtle Ken Burns zoompan + editorial caption bar
  2. news_clipping (data_card with highlight_quote) : Realistic article card + yellow highlighter
  3. stat_chart (data_card with numbers/bullets) : Crisp metric callout + comparison bars
  4. text_card : Clean editorial chapter/takeaway card
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import EpisodeSpec  # noqa: E402
from reviewers.gatekeeper import run_gatekeeper  # noqa: E402
from video_gen.chart_gen import render_data_chart  # noqa: E402
from video_gen.copyright_check import enforce_copyright_fallback  # noqa: E402
from video_gen.intro_outro import build_intro, build_outro  # noqa: E402
from video_gen.thumbnail_gen import generate_thumbnail  # noqa: E402

WIDTH, HEIGHT = 1920, 1080
PAPER_BG = (248, 247, 243)      # Warm off-white editorial paper
CARD_BG = (255, 255, 255)       # Crisp white card
INK = (17, 24, 39)              # Deep slate ink
MUTED = (100, 116, 139)         # Slate muted
BORDER = (226, 232, 240)        # Subtle border
ACCENT = (220, 38, 38)          # Editorial crimson
HIGHLIGHT = (254, 240, 138)     # Marker yellow


def load_font(size: int, bold: bool = True) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    if Path(path).exists():
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_photo_frame(seg: dict, out_png: Path, title_font, body_font, small_font) -> None:
    """Light editorial frame featuring a real downloaded photo + headline + source badge."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER_BG)
    draw = ImageDraw.Draw(img)

    # Subtle paper dot/grid texture
    for x in range(80, WIDTH, 120):
        draw.line([(x, 0), (x, HEIGHT)], fill=(238, 236, 230), width=1)

    photo_path = Path(seg.get("asset_path", ""))
    photo = Image.open(photo_path).convert("RGB")
    photo = ImageOps.fit(photo, (1120, 820), method=Image.Resampling.LANCZOS)

    # Soft drop shadow + crisp white photo mat
    draw.rectangle([748, 138, 1868, 958], fill=(226, 224, 218))
    draw.rectangle([730, 120, 1850, 940], fill=CARD_BG, outline=BORDER, width=3)
    img.paste(photo, (730, 120))

    # Left editorial column
    draw.rectangle([70, 120, 84, 250], fill=ACCENT)
    draw.text((108, 124), seg.get("chapter", "EVIDENCE").upper(), fill=ACCENT, font=small_font)

    headline = seg.get("headline") or "Primary Reference"
    h_lines = textwrap.wrap(headline, width=20)[:3]
    y = 180
    for hl in h_lines:
        draw.text((108, y), hl, fill=INK, font=title_font)
        y += 68

    y += 28
    for pt in seg.get("body_points", [])[:3]:
        for bl in textwrap.wrap(f"• {pt}", width=30)[:2]:
            draw.text((108, y), bl, fill=(51, 65, 85), font=body_font)
            y += 44
        y += 14

    prov = seg.get("provenance") or {}
    attr = prov.get("attribution") or prov.get("source_url", "Wikimedia Commons")
    draw.text((730, 962), f"Photo Source: {attr[:70]}", fill=MUTED, font=small_font)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def render_editorial_card(seg: dict, out_png: Path, title_font, body_font, small_font, chart_tmp: Path | None = None) -> None:
    """Light theme editorial card: uses real Matplotlib charts when numeric data exists."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER_BG)
    draw = ImageDraw.Draw(img)

    for x in range(80, WIDTH, 120):
        draw.line([(x, 0), (x, HEIGHT)], fill=(238, 236, 230), width=1)

    draw.rectangle([108, 98, WIDTH - 92, HEIGHT - 92], fill=(226, 224, 218))
    draw.rectangle([90, 80, WIDTH - 110, HEIGHT - 110], fill=CARD_BG, outline=BORDER, width=3)
    draw.rectangle([90, 80, WIDTH - 110, 94], fill=ACCENT)

    chapter = seg.get("chapter", "ANALYSIS").upper()
    draw.text((140, 122), f"SURYAECOS  /  {chapter}", fill=ACCENT, font=small_font)

    headline = seg.get("headline") or "Key Breakdown"
    draw.text((140, 172), headline[:54], fill=INK, font=title_font)

    quote = seg.get("highlight_quote", "").strip()
    points = seg.get("body_points", [])[:4]

    chart_path = None
    if seg.get("visual_kind") == "data_card" and chart_tmp is not None:
        chart_path = render_data_chart(headline, points, chart_tmp, chapter=chapter)

    if chart_path and chart_path.exists():
        ch = Image.open(chart_path).convert("RGB").resize((1560, 560), Image.Resampling.LANCZOS)
        img.paste(ch, (150, 260))
        y = 835
    else:
        y = 290
        for pt in points:
            for line in textwrap.wrap(f"• {pt}", width=62)[:2]:
                draw.text((140, y), line, fill=(30, 41, 59), font=body_font)
                y += 48
            y += 14

    if quote and not chart_path:
        box_top = max(y + 18, 665)
        draw.rectangle([140, box_top, WIDTH - 160, box_top + 175], fill=(254, 249, 195), outline=(234, 179, 8), width=3)
        draw.rectangle([140, box_top, 156, box_top + 175], fill=ACCENT)
        q_lines = textwrap.wrap(f'"{quote}"', width=62)[:3]
        qy = box_top + 24
        for ql in q_lines:
            draw.text((180, qy), ql, fill=INK, font=body_font)
            qy += 46

    prov = seg.get("provenance") or {}
    source_label = prov.get("attribution") or prov.get("source_url", "Editorial Analysis")
    draw.text((140, HEIGHT - 155), f"Source: {source_label[:85]}", fill=MUTED, font=small_font)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def upload_to_r2(local_dir: Path, episode_id: str) -> None:
    import boto3  # type: ignore

    client = boto3.client(
        "s3",
        endpoint_url=os.environ["R2_ENDPOINT_URL"],
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
        region_name="auto",
    )
    bucket = os.environ["R2_BUCKET"]
    for fname in ["final.mp4", "thumbnail.png", "captions.srt", "metadata.json"]:
        fpath = local_dir / fname
        if fpath.exists():
            key = f"queue/{episode_id}/{fname}"
            client.upload_file(str(fpath), bucket, key)
            print(f"[video_gen] Uploaded -> s3://{bucket}/{key}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Light Editorial video with FFmpeg zoompan cuts.")
    parser.add_argument("--episode", required=True)
    parser.add_argument("--audio-dir", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--channel-name", default="SuryaEcos")
    parser.add_argument("--with-intro-outro", action="store_true")
    parser.add_argument("--upload-r2", action="store_true")
    parser.add_argument("--allow-silent-mock", action="store_true")
    parser.add_argument("--skip-review", action="store_true")
    args = parser.parse_args()

    spec = EpisodeSpec.from_json(Path(args.episode))
    for w in enforce_copyright_fallback(spec.segments):
        print(f"[copyright_check] {w}")

    audio_dir = Path(args.audio_dir)
    timestamps = json.loads((audio_dir / "timestamps.json").read_text(encoding="utf-8"))
    ts_map = {t["id"]: t for t in timestamps}

    out_dir = Path(args.out_dir)
    clips_dir = out_dir / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    title_font = load_font(56, bold=True)
    body_font = load_font(34, bold=False)
    small_font = load_font(25, bold=True)

    concat_entries: list[str] = []
    thumb_bg: Path | None = None

    for idx, seg in enumerate(spec.segments):
        t = ts_map[seg.id]
        dur = max(0.5, float(t["end_sec"]) - float(t["start_sec"]))
        frames = max(15, int(round(dur * 30)))
        png_path = clips_dir / f"{seg.id}.png"
        mp4_path = clips_dir / f"{seg.id}.mp4"
        seg_dict = asdict(seg)

        if seg.visual_kind == "source_video" and seg.asset_path and Path(seg.asset_path).exists():
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-stream_loop",
                    "-1",
                    "-i",
                    seg.asset_path,
                    "-t",
                    f"{dur:.3f}",
                    "-vf",
                    "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,fade=t=in:st=0:d=0.18,format=yuv420p",
                    "-an",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    str(mp4_path),
                ],
                check=True,
            )
            concat_entries.append(f"file '{mp4_path.resolve()}'")
            continue

        if seg.visual_kind == "source_image" and seg.asset_path and Path(seg.asset_path).exists():
            if thumb_bg is None:
                thumb_bg = Path(seg.asset_path)
            render_photo_frame(seg_dict, png_path, title_font, body_font, small_font)
        else:
            render_editorial_card(seg_dict, png_path, title_font, body_font, small_font, chart_tmp=clips_dir / f"{seg.id}_chart.png")

        # Subtle Ken Burns zoom (1.0 -> 1.045) + fade-in so cuts feel alive, never static
        zoom_vf = (
            f"scale=2040:1148,"
            f"zoompan=z='min(zoom+0.00025,1.05)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080:fps=30,"
            f"fade=t=in:st=0:d=0.18,format=yuv420p"
        )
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
                zoom_vf,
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
    srt_file = audio_dir / "captions.srt"
    sub_style = "FontName=DejaVu Sans,FontSize=14,PrimaryColour=&H00FFFFFF,OutlineColour=&H00111827,BorderStyle=3,BackColour=&H99111827,Outline=1,Shadow=0,MarginV=22"
    if srt_file.exists():
        esc_srt = str(srt_file).replace(":", "\\:")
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
                "-vf",
                f"subtitles='{esc_srt}':force_style='{sub_style}'",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-shortest",
                str(body_mp4),
            ],
            check=True,
        )
    else:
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
    if len(hook_text.split()) > 4:
        hook_text = " ".join(hook_text.split()[-4:])
    generate_thumbnail(hook_text, args.channel_name, out_dir / "thumbnail.png", bg_image=thumb_bg)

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
