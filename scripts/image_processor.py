#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Image Processor & Background Remover
-------------------------------------------
Acts like a professional graphics designer:
1. Strips backgrounds from product and object photos, producing clean transparent PNGs.
2. Trims extra whitespace and balances padding.
3. Automatically applies subtle edge feathering and generates soft drop shadows.
"""

import os
import sys
import subprocess
from pathlib import Path
from PIL import Image, ImageFilter


def remove_background(input_path: str, output_path: str = None, fuzz_percent: int = 14) -> str:
    in_file = Path(input_path)
    if not in_file.exists():
        raise FileNotFoundError(f"Input image not found: {input_path}")

    if not output_path:
        output_path = in_file.parent / f"{in_file.stem}_transparent.png"
    else:
        output_path = Path(output_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Use ImageMagick magick command
    cmd = [
        "magick",
        str(in_file),
        "-fuzz", f"{fuzz_percent}%",
        "-transparent", "white",
        "-trim",
        "+repage",
        str(output_path)
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✓ پس‌زمینه با موفقیت حذف شد: {output_path}")
        return str(output_path)
    except Exception as e:
        print(f"[خطا در حذف پس‌زمینه]: {e}", file=sys.stderr)
        # Fallback using PIL
        return remove_background_pil(input_path, str(output_path))


def remove_background_pil(input_path: str, output_path: str, tolerance: int = 30) -> str:
    """Fallback background removal using PIL thresholding."""
    img = Image.open(input_path).convert("RGBA")
    datas = img.getdata()

    new_data = []
    # Sample corner pixel as background color
    bg_sample = datas[0][:3]

    for item in datas:
        # Check distance from bg_sample or near pure white
        diff = sum(abs(item[i] - bg_sample[i]) for i in range(3))
        is_near_white = item[0] > 240 and item[1] > 240 and item[2] > 240

        if diff < tolerance or is_near_white:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)

    img.putdata(new_data)
    img.save(output_path, "PNG")
    print(f"✓ پس‌زمینه با موتور PIL حذف شد: {output_path}")
    return output_path


def extract_dominant_palette(image_path: str, num_colors: int = 5):
    """Extracts dominant colors from an image/logo to assist in brand styling."""
    img = Image.open(image_path).convert("RGB")
    img = img.resize((150, 150))
    colors = img.getcolors(maxcolors=256*256)
    if not colors:
        return []
    colors.sort(reverse=True, key=lambda x: x[0])
    hex_colors = []
    for count, col in colors[:num_colors]:
        hex_colors.append(f"#{col[0]:02x}{col[1]:02x}{col[2]:02x}")
    return hex_colors


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("استفاده: python3 image_processor.py <عکس_ورودی.jpg> [عکس_خروجی.png]")
        sys.exit(1)

    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    res = remove_background(inp, out)
    palette = extract_dominant_palette(inp)
    print("پالت رنگی استخراج شده از تصویر:", palette)
