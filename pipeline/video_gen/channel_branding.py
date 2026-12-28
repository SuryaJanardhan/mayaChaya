#!/usr/bin/env python3
"""Generate YouTube Channel Icon (800x800) and Banner (2560x1440, 1546x423 safe zone)."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICON_SIZE = 800
BANNER_W, BANNER_H = 2560, 1440


def load_font(size: int) -> ImageFont.ImageFont | ImageFont.FreeTypeFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_icon(channel_name: str, lang_tag: str, out_png: Path) -> Path:
    img = Image.new("RGB", (ICON_SIZE, ICON_SIZE), (12, 15, 22))
    draw = ImageDraw.Draw(img)

    # Editorial frame & accent bar
    draw.rectangle([40, 40, ICON_SIZE - 40, ICON_SIZE - 40], outline=(38, 46, 64), width=4)
    draw.rectangle([40, 40, ICON_SIZE - 40, 58], fill=(239, 68, 68))

    mono_font = load_font(260)
    sub_font = load_font(44)
    tag_font = load_font(34)

    # Monogram
    initials = "".join(w[0].upper() for w in channel_name.split()[:2]) or "ST"
    draw.text((ICON_SIZE // 2, 330), initials, fill=(248, 250, 252), font=mono_font, anchor="mm")

    # Channel name + optional language pill
    draw.text((ICON_SIZE // 2, 540), channel_name.upper()[:22], fill=(254, 240, 138), font=sub_font, anchor="mm")
    if lang_tag:
        draw.rectangle([280, 605, 520, 665], fill=(239, 68, 68))
        draw.text((ICON_SIZE // 2, 635), lang_tag.upper(), fill=(255, 255, 255), font=tag_font, anchor="mm")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, quality=95)
    return out_png


def make_banner(channel_name: str, tagline: str, lang_tag: str, out_png: Path) -> Path:
    img = Image.new("RGB", (BANNER_W, BANNER_H), (10, 12, 18))
    draw = ImageDraw.Draw(img)

    # Subtle background grid lines for TV/Desktop scale
    for x in range(0, BANNER_W, 160):
        draw.line([(x, 0), (x, BANNER_H)], fill=(20, 24, 34), width=2)
    for y in range(0, BANNER_H, 160):
        draw.line([(0, y), (BANNER_W, y)], fill=(20, 24, 34), width=2)

    # Safe zone centered: 1546x423 -> x: [507, 2053], y: [508, 931]
    sx0, sy0, sx1, sy1 = 507, 508, 2053, 931
    draw.rectangle([sx0, sy0, sx1, sy1], fill=(14, 18, 27), outline=(42, 50, 68), width=3)
    draw.rectangle([sx0, sy0, sx0 + 18, sy1], fill=(239, 68, 68))

    title_font = load_font(104)
    sub_font = load_font(38)
    pill_font = load_font(30)

    title_txt = channel_name if not lang_tag else f"{channel_name} • {lang_tag}"
    draw.text((BANNER_W // 2, 675), title_txt.upper(), fill=(248, 250, 252), font=title_font, anchor="mm")
    draw.text((BANNER_W // 2, 785), tagline, fill=(254, 240, 138), font=sub_font, anchor="mm")
    draw.text((BANNER_W // 2, 865), "REAL MATH  •  PRIMARY SOURCES  •  NO HYPE", fill=(148, 163, 184), font=pill_font, anchor="mm")

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, quality=95)
    return out_png


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate YouTube channel icon and banner PNGs.")
    parser.add_argument("--channel-name", default="SuryaTeaches")
    parser.add_argument("--lang-tag", default="", help="e.g. Telugu, Hindi, or empty for English")
    parser.add_argument("--tagline", default="Politics  •  Business  •  Tech  —  Explained Clearly")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    suffix = f"_{args.lang_tag.lower()}" if args.lang_tag else "_en"
    icon = make_icon(args.channel_name, args.lang_tag, out_dir / f"icon{suffix}.png")
    banner = make_banner(args.channel_name, args.tagline, args.lang_tag, out_dir / f"banner{suffix}.png")
    print(f"[channel_branding] Generated {icon} + {banner}")


if __name__ == "__main__":
    main()
