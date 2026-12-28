#!/usr/bin/env python3
"""Light Editorial high-CTR 1280x720 thumbnail generator (with optional right-side photo)."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import EpisodeSpec  # noqa: E402

THUMB_W, THUMB_H = 1280, 720
PAPER_BG = (248, 247, 243)
INK = (17, 24, 39)
ACCENT = (220, 38, 38)


def load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def generate_thumbnail(
    hook_text: str,
    channel_name: str,
    out_png: Path,
    bg_image: Path | None = None,
    badge_text: str = "REAL MATH",
) -> Path:
    canvas = Image.new("RGB", (THUMB_W, THUMB_H), PAPER_BG)
    draw = ImageDraw.Draw(canvas)

    if bg_image and bg_image.exists():
        photo = Image.open(bg_image).convert("RGB")
        photo = ImageOps.fit(photo, (620, THUMB_H), method=Image.Resampling.LANCZOS)
        canvas.paste(photo, (660, 0))
        draw.rectangle([660, 0, 668, THUMB_H], fill=ACCENT)

    # Left crisp paper panel
    draw.rectangle([0, 0, 660, THUMB_H], fill=PAPER_BG)
    draw.rectangle([0, 0, 20, THUMB_H], fill=ACCENT)

    badge_font = load_font(28)
    hook_font = load_font(60)
    channel_font = load_font(26)

    draw.rectangle([54, 52, 54 + 240, 102], fill=ACCENT)
    draw.text((74, 61), badge_text.upper()[:16], fill=(255, 255, 255), font=badge_font)

    lines = textwrap.wrap(hook_text.strip().upper(), width=12)[:4]
    y = 160
    for idx, line in enumerate(lines):
        if idx == len(lines) - 1:
            # Yellow highlighter bar behind final punchline
            draw.rectangle([48, y + 6, 625, y + 82], fill=(254, 240, 138))
        draw.text((54, y), line, fill=INK, font=hook_font)
        y += 86

    draw.text((54, THUMB_H - 68), channel_name.upper()[:32], fill=(71, 85, 105), font=channel_font)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, quality=95)
    return out_png


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a 1280x720 light editorial thumbnail.")
    parser.add_argument("--episode", default="")
    parser.add_argument("--hook", default="")
    parser.add_argument("--channel-name", default="SuryaEcos")
    parser.add_argument("--badge", default="REAL MATH")
    parser.add_argument("--bg-image", default="")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    hook = args.hook
    if not hook and args.episode:
        spec = EpisodeSpec.from_json(Path(args.episode))
        hook = " ".join(spec.title.split("—")[0].split()[:5])
    if not hook:
        hook = "THE REAL NUMBERS"

    bg = Path(args.bg_image) if args.bg_image else None
    out = generate_thumbnail(hook, args.channel_name, Path(args.out), bg_image=bg, badge_text=args.badge)
    print(f"[thumbnail_gen] Wrote -> {out}")


if __name__ == "__main__":
    main()
