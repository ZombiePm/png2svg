#!/usr/bin/env python3
"""
PNG to SVG converter using potrace bitmap tracing.
Converts PNG icons with transparency to clean vector SVG files.

Supports sprite sheets (icon in right half) and regular PNG images
with alpha channel. Any input resolution is supported.
"""

import argparse
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("Error: Pillow is required. Install with: pip install Pillow")
    sys.exit(1)


def png_to_svg(
    input_path: Path,
    output_path: Path,
    color: str = "#000000",
    crop_right_half: bool = False,
    turdsize: int = 2,
    alpha_threshold: int = 128,
) -> bool:
    """Convert a PNG image to SVG using potrace.

    Args:
        input_path: Path to input PNG file.
        output_path: Path to output SVG file.
        color: Fill color for the SVG paths (hex).
        crop_right_half: If True, use only the right half of the image (for sprite sheets).
        turdsize: Suppress speckles of up to this size (potrace --turdsize).
        alpha_threshold: Pixels with alpha above this value are considered part of the icon.

    Returns:
        True if conversion succeeded.
    """
    img = Image.open(input_path).convert("RGBA")
    w, h = img.size

    if crop_right_half:
        img = img.crop((w // 2, 0, w, h))

    # Create 1-bit bitmap: icon pixels = black, background = white
    bw = Image.new("1", img.size, 1)
    pixels = img.load()
    bw_pixels = bw.load()
    for y in range(img.height):
        for x in range(img.width):
            if pixels[x, y][3] > alpha_threshold:
                bw_pixels[x, y] = 0

    bmp_path = output_path.with_suffix(".bmp")
    bw.save(bmp_path)

    try:
        result = subprocess.run(
            ["potrace", str(bmp_path), "-s", "-o", str(output_path),
             "--flat", "--turdsize", str(turdsize)],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print(f"potrace error: {result.stderr}", file=sys.stderr)
            return False
    finally:
        bmp_path.unlink(missing_ok=True)

    if not output_path.exists():
        return False

    # Replace default black fill with requested color
    svg = output_path.read_text()
    svg = svg.replace("#000000", color)
    output_path.write_text(svg)
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Convert PNG icons to SVG using potrace bitmap tracing.",
    )
    parser.add_argument("input", nargs="+", help="Input PNG file(s) or glob pattern")
    parser.add_argument("-o", "--output", default=".", help="Output directory (default: current)")
    parser.add_argument("-c", "--color", default="#000000", help="SVG fill color (default: #000000)")
    parser.add_argument("--crop-right", action="store_true", help="Crop right half (for sprite sheets like Runkeeper icons)")
    parser.add_argument("--turdsize", type=int, default=2, help="Suppress speckles up to this size (default: 2)")
    parser.add_argument("--alpha", type=int, default=128, help="Alpha threshold 0-255 (default: 128)")
    args = parser.parse_args()

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    ok = 0
    fail = 0
    for pattern in args.input:
        for p in sorted(Path(".").glob(pattern)) if "*" in pattern else [Path(pattern)]:
            if not p.exists():
                print(f"SKIP {p} (not found)")
                fail += 1
                continue
            svg_path = out_dir / p.with_suffix(".svg").name
            if png_to_svg(p, svg_path, args.color, args.crop_right, args.turdsize, args.alpha):
                print(f"OK   {svg_path} ({svg_path.stat().st_size}b)")
                ok += 1
            else:
                print(f"FAIL {p}")
                fail += 1

    print(f"\nDone: {ok} converted, {fail} failed")


if __name__ == "__main__":
    main()
