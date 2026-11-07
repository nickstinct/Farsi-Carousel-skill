#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Dynamic Font Registry
----------------------------
Scans the fonts/ directory, inspects TTF/OTF/WOFF2 files, and automatically
generates @font-face CSS blocks with weight matching. This allows users to drop
any Persian font library (IranSans, Dana, Pelak, Shabnam, etc.) without manual CSS editing.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Any

BASE_DIR = Path(__file__).resolve().parent.parent
FONTS_DIR = BASE_DIR / "fonts"

WEIGHT_PATTERNS = {
    "thin": 100,
    "ultralight": 200,
    "light": 300,
    "regular": 400,
    "normal": 400,
    "medium": 500,
    "semibold": 600,
    "demibold": 600,
    "bold": 700,
    "extrabold": 800,
    "ultrabold": 800,
    "black": 900,
    "heavy": 900
}


def guess_font_family_and_weight(filename: str) -> Dict[str, Any]:
    name = Path(filename).stem
    ext = Path(filename).suffix.lower()

    # Determine format
    fmt = "truetype" if ext == ".ttf" else ("opentype" if ext == ".otf" else "woff2")

    # Detect weight from filename
    lower_name = name.lower().replace("-", " ").replace("_", " ")
    detected_weight = 400
    for w_name, w_val in WEIGHT_PATTERNS.items():
        if w_name in lower_name.split():
            detected_weight = w_val
            break

    # Extract family name by stripping known weight keywords
    family_tokens = []
    for token in name.replace("_", "-").split("-"):
        if token.lower() not in WEIGHT_PATTERNS:
            family_tokens.append(token)

    family_name = "-".join(family_tokens) if family_tokens else name

    return {
        "filename": filename,
        "family": family_name,
        "weight": detected_weight,
        "format": fmt
    }


def scan_available_fonts() -> List[Dict[str, Any]]:
    if not FONTS_DIR.exists():
        return []

    fonts = []
    valid_exts = {".ttf", ".otf", ".woff2", ".woff"}
    for f in FONTS_DIR.iterdir():
        if f.is_file() and f.suffix.lower() in valid_exts:
            info = guess_font_family_and_weight(f.name)
            fonts.append(info)

    return fonts


def generate_font_faces_css() -> str:
    """Generates CSS @font-face rules for all fonts discovered in fonts/."""
    fonts = scan_available_fonts()
    rules = []
    for f in fonts:
        rel_path = f"../fonts/{f['filename']}"
        rule = f"""@font-face {{
  font-family: '{f['family']}';
  src: url('{rel_path}') format('{f['format']}');
  font-weight: {f['weight']};
  font-style: normal;
  font-display: swap;
}}"""
        rules.append(rule)

    return "\n\n".join(rules)


if __name__ == "__main__":
    found = scan_available_fonts()
    print(f"Discovered {len(found)} font files:")
    for f in found:
        print(f" - {f['family']} (Weight {f['weight']}) -> {f['filename']}")
    print("\nGenerated CSS Preview:\n")
    print(generate_font_faces_css())
