#!/usr/bin/env python3
"""Generic high-CTR 1280x720 editorial thumbnail generator."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import textwrap

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from shared.schema import EpisodeSpec  # noqa: E402

THUMB_W, THUMB_H = 1280, 720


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
    """Create a 1280x720 documentary-style thumbnail with high-contrast hook text."""
    canvas = Image.new("RGB", (THUMB_W, THUMB_H), (12, 15, 22))

    if bg_image and bg_image.exists():
        bg = Image.open(bg_image).convert("RGB").resize((THUMB_W, THUMB_H))
        bg = ImageEnhance.Brightness(bg).enhance(0.45)
        canvas.paste(bg, (0, 0))

    draw = ImageDraw.Draw(canvas)

    # Left dark gradient-style panel for crisp text readability
    draw.rectangle([0, 0, 760, THUMB_H], fill=(14, 17, 25))
    draw.rectangle([0, 0, 18, THUMB_H], fill=(239, 68, 68))

    badge_font = load_font(30)
    hook_font = load_font(82)
    channel_font = load_font(28)

    # Top badge
    draw.rectangle([56, 54, 56 + 260, 108], fill=(239, 68, 68))
    draw.text((74, 64), badge_text.upper()[:16], fill=(255, 255, 255), font=badge_font)

    # Main 2-4 line bold hook
    lines = textwrap.wrap(hook_text.strip(), width=16)[:4]
    y = 155
    for idx, line in enumerate(lines):
        color = (254, 240, 138) if idx == len(lines) - 1 else (248, 250, 252)
        draw.text((56, y), line, fill=color, font=hook_font)
        y += 102

    # Bottom channel stamp
    draw.text((56, THUMB_H - 72), channel_name.upper()[:32], fill=(148, 163, 184), font=channel_font)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_png, quality=95)
    return out_png


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a 1280x720 editorial thumbnail.")
    parser.add_argument("--episode", default="", help="Optional episode.json to derive hook/channel")
    parser.add_argument("--hook", default="", help="Override thumbnail hook text")
    parser.add_argument("--channel-name", default="THE REAL LEDGER")
    parser.add_argument("--badge", default="CASE STUDY")
    parser.add_argument("--bg-image", default="")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    hook = args.hook
    if not hook and args.episode:
        spec = EpisodeSpec.from_json(Path(args.episode))
        hook = spec.title.split("—")[0].strip()
    if not hook:
        hook = "THE REAL NUMBERS"

    bg = Path(args.bg_image) if args.bg_image else None
    out = generate_thumbnail(hook, args.channel_name, Path(args.out), bg_image=bg, badge_text=args.badge)
    print(f"[thumbnail_gen] Wrote -> {out}")


if __name__ == "__main__":
    main()
