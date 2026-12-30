#!/usr/bin/env python3
"""Generate print-ready, lifetime-free permanent static QR codes (PNG & SVG).

Uses Error Correction Level 'H' (30% damage recovery) so a custom royal couple
monogram badge sits cleanly in the center while scanning instantly on all phones.

Usage:
    python3 scripts/generate_qr.py --url "https://j55884486-hash.github.io/wedding-story/" --monogram "D&K"
"""

from __future__ import annotations

import argparse
from pathlib import Path

import qrcode
from qrcode.constants import ERROR_CORRECT_H
from PIL import Image, ImageDraw, ImageFont


def load_serif_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def generate_png_qr(
    url: str,
    output_path: Path,
    monogram: str = "D&K",
    fg_hex: str = "#374225",
    bg_hex: str = "#FDFBF7",
    gold_hex: str = "#C5A059",
    size: int = 1200,
) -> None:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=24,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fg_hex, back_color=bg_hex).convert("RGBA")
    img = img.resize((size, size), Image.NEAREST)

    # Draw subtle luxury gold outer hairline frame while keeping full quiet zone clear
    draw = ImageDraw.Draw(img)
    pad = 16
    draw.rectangle([pad, pad, size - pad, size - pad], outline=gold_hex, width=5)

    # Draw clean circular center badge (max ~21% width, well inside ECC 'H' 30% tolerance)
    cx, cy = size // 2, size // 2
    r_outer = int(size * 0.112)
    r_inner = int(size * 0.098)
    draw.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=bg_hex, outline=gold_hex, width=6)
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], outline=fg_hex, width=2)

    font = load_serif_font(int(size * 0.064))
    bbox = draw.textbbox((0, 0), monogram, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw / 2, cy - th / 2 - bbox[1]), monogram, fill=fg_hex, font=font)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(output_path, quality=98, dpi=(300, 300))
    print(f"Saved PNG QR (300 DPI, ECC-H): {output_path} -> {size}x{size}")


def generate_svg_qr(
    url: str,
    output_path: Path,
    monogram: str = "D&K",
    fg_hex: str = "#374225",
    bg_hex: str = "#FDFBF7",
    gold_hex: str = "#C5A059",
) -> None:
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n = len(matrix)
    cell = 10
    total = n * cell
    cx = total / 2
    cy = total / 2
    r_clear = total * 0.115

    rects = []
    for r, row in enumerate(matrix):
        for c, val in enumerate(row):
            if not val:
                continue
            mx = c * cell + cell / 2
            my = r * cell + cell / 2
            if ((mx - cx) ** 2 + (my - cy) ** 2) ** 0.5 < r_clear * 0.96:
                continue
            rects.append(f'<rect x="{c * cell}" y="{r * cell}" width="{cell}" height="{cell}" fill="{fg_hex}"/>')

    safe_monogram = (
        monogram.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" width="{total}" height="{total}" role="img" aria-label="Permanent Wedding Story QR Code for {safe_monogram}">
  <rect width="{total}" height="{total}" fill="{bg_hex}"/>
  <rect x="6" y="6" width="{total - 12}" height="{total - 12}" fill="none" stroke="{gold_hex}" stroke-width="2.5"/>
  <g>
    {"".join(rects)}
  </g>
  <circle cx="{cx}" cy="{cy}" r="{r_clear}" fill="{bg_hex}" stroke="{gold_hex}" stroke-width="3.2"/>
  <circle cx="{cx}" cy="{cy}" r="{r_clear * 0.87}" fill="none" stroke="{fg_hex}" stroke-width="1"/>
  <text x="{cx}" y="{cy + total * 0.022}" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="{total * 0.064}" font-weight="700" fill="{fg_hex}" letter-spacing="1">{safe_monogram}</text>
</svg>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")
    print(f"Saved SVG QR (vector, ECC-H): {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate permanent static wedding QR codes")
    parser.add_argument("--url", required=True, help="Permanent HTTPS URL encoded in the QR code")
    parser.add_argument("--monogram", default="D&K", help="Center monogram text (default: D&K)")
    parser.add_argument("--out-dir", type=Path, default=Path("assets/qr"))
    parser.add_argument("--fg", default="#374225", help="Foreground hex matching card text")
    parser.add_argument("--bg", default="#FDFBF7", help="High-contrast light background hex")
    parser.add_argument("--gold", default="#C5A059", help="Accent gold hex")
    args = parser.parse_args()

    generate_png_qr(args.url, args.out_dir / "wedding_story_qr.png", args.monogram, args.fg, args.bg, args.gold)
    generate_svg_qr(args.url, args.out_dir / "wedding_story_qr.svg", args.monogram, args.fg, args.bg, args.gold)


if __name__ == "__main__":
    main()
