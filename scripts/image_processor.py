#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Image Processor & AI Background Remover
-----------------------------------------------
Uses AI U-2-Net semantic segmentation (rembg) to accurately remove backgrounds
from products and objects without deleting interior highlights, white powder, or labels.
"""

import os
import sys
import subprocess
from pathlib import Path
from PIL import Image

PYTHON_CANDIDATES = [
    "/home/nick/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3",
    sys.executable
]


def find_rembg_python():
    for p in PYTHON_CANDIDATES:
        if os.path.exists(p):
            # Check if rembg is importable
            try:
                res = subprocess.run([p, "-c", "import rembg"], capture_output=True)
                if res.returncode == 0:
                    return p
            except Exception:
                continue
    return sys.executable


def remove_background(input_path: str, output_path: str = None) -> str:
    in_file = Path(input_path)
    if not in_file.exists():
        raise FileNotFoundError(f"Input image not found: {input_path}")

    if not output_path:
        output_path = in_file.parent / f"{in_file.stem}_transparent.png"
    else:
        output_path = Path(output_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    rembg_py = find_rembg_python()
    script = f"""
from rembg import remove, new_session
from PIL import Image

session = new_session('u2netp')
img = Image.open(r'{in_file}')
out = remove(img, session=session)
alpha = out.split()[-1]
bbox = alpha.getbbox()
if bbox:
    out = out.crop(bbox)
out.save(r'{output_path}')
print('OK')
"""
    try:
        proc = subprocess.run([rembg_py, "-c", script], check=True, capture_output=True, text=True)
        print(f"✓ پس‌زمینه با هوش مصنوعی (U-2-Net) با موفقیت و بدون آسیب به محتوای محصول حذف شد: {output_path}")
        return str(output_path)
    except Exception as e:
        print(f"[خطا در حذف پس‌زمینه با هوش مصنوعی]: {e}", file=sys.stderr)
        # Fallback to ImageMagick boundary floodfill
        cmd = [
            "magick",
            str(in_file),
            "-bordercolor", "white",
            "-border", "1",
            "-fuzz", "6%",
            "-fill", "none",
            "-draw", "color 0,0 floodfill",
            "-shave", "1x1",
            "-trim",
            "+repage",
            str(output_path)
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return str(output_path)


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
