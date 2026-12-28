#!/usr/bin/env python3
"""Generic channel Intro (3.5s) and Outro (5.0s) MP4 generator (1920x1080 @ 30fps)."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1920, 1080


def load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _render_clip_from_png(png_path: Path, out_mp4: Path, duration: float, fade_sec: float = 0.4) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    fade_out_start = max(0.1, duration - fade_sec)
    vf = (
        f"scale=1920:1080,fps=30,format=yuv420p,"
        f"fade=t=in:st=0:d={fade_sec},fade=t=out:st={fade_out_start:.2f}:d={fade_sec}"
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
            "-f",
            "lavfi",
            "-i",
            "anullsrc=channel_layout=mono:sample_rate=24000",
            "-t",
            f"{duration:.2f}",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_mp4),
        ],
        check=True,
    )


def build_intro(channel_name: str, tagline: str, out_mp4: Path, duration: float = 3.5) -> Path:
    png = out_mp4.with_suffix(".png")
    img = Image.new("RGB", (WIDTH, HEIGHT), (248, 247, 243))
    draw = ImageDraw.Draw(img)

    title_font = load_font(84)
    sub_font = load_font(34)

    draw.rectangle([720, 405, 1200, 415], fill=(220, 38, 38))
    draw.text((WIDTH // 2, 465), channel_name.upper(), fill=(17, 24, 39), font=title_font, anchor="mm")
    draw.text((WIDTH // 2, 555), tagline, fill=(71, 85, 105), font=sub_font, anchor="mm")

    png.parent.mkdir(parents=True, exist_ok=True)
    img.save(png)
    _render_clip_from_png(png, out_mp4, duration=duration)
    png.unlink(missing_ok=True)
    return out_mp4


def build_outro(channel_name: str, cta_text: str, out_mp4: Path, duration: float = 5.0) -> Path:
    png = out_mp4.with_suffix(".png")
    img = Image.new("RGB", (WIDTH, HEIGHT), (248, 247, 243))
    draw = ImageDraw.Draw(img)

    title_font = load_font(52)
    small_font = load_font(28)

    draw.text((WIDTH // 2, 140), cta_text, fill=(17, 24, 39), font=title_font, anchor="mm")
    # Two YouTube End-Screen safe boxes (left: Next Video, right: Subscribe / Playlist)
    draw.rectangle([220, 280, 860, 640], fill=(255, 255, 255), outline=(203, 213, 225), width=4)
    draw.text((540, 460), "NEXT CASE STUDY", fill=(71, 85, 105), font=small_font, anchor="mm")

    draw.rectangle([1060, 280, 1700, 640], fill=(254, 249, 195), outline=(220, 38, 38), width=4)
    draw.text((1380, 460), f"SUBSCRIBE • {channel_name.upper()}", fill=(17, 24, 39), font=small_font, anchor="mm")

    draw.text((WIDTH // 2, 920), "Sources & citations in description • Think beyond the headline.", fill=(100, 116, 139), font=small_font, anchor="mm")

    png.parent.mkdir(parents=True, exist_ok=True)
    img.save(png)
    _render_clip_from_png(png, out_mp4, duration=duration)
    png.unlink(missing_ok=True)
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Build generic channel intro.mp4 and outro.mp4.")
    parser.add_argument("--channel-name", default="SuryaEcos")
    parser.add_argument("--tagline", default="Politics • Business • Tech — Explained With Real Math")
    parser.add_argument("--cta", default="Question the headline. Follow the numbers.")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    intro = build_intro(args.channel_name, args.tagline, out_dir / "intro.mp4")
    outro = build_outro(args.channel_name, args.cta, out_dir / "outro.mp4")
    print(f"[intro_outro] Built {intro} + {outro}")


if __name__ == "__main__":
    main()
