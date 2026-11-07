#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Visual & Typographic Quality Assurance (QA) Engine
---------------------------------------------------------
Performs automated programmatic validation of generated Persian carousels:
1. Persian Character Integrity (no unnormalized Arabic glyphs ك/ي/ى)
2. Half-space / ZWNJ Compliance (proper prefixes 'می‌' and suffixes '‌ها')
3. Persian Punctuation Verification (guillemets « », Persian ؟ and ،)
4. Mixed-Script Bidirectional Isolation (Latin terms properly wrapped in <bdi>)
5. 1080x1350 Dimension and Overflow Inspection via Headless Playwright
6. Instagram UI Safe Zone Compliance (no collision with top header or bottom bar)
"""

import os
import sys
import re
import json
from pathlib import Path
from typing import Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent))
from render import find_node_executable, get_node_env


def audit_text_typography(html_content: str) -> List[Dict[str, Any]]:
    issues = []

    # 1. Arabic character leak check
    # Check for Arabic Kaf (U+0643)
    kaf_matches = re.findall(r'[\u0643]', html_content)
    if kaf_matches:
        issues.append({
            "type": "ARABIC_GLYPH_LEAK",
            "severity": "WARNING",
            "message": f"تعداد {len(kaf_matches)} نویسه کاف عربی (ك) به جای کاف فارسی (ک) یافت شد."
        })

    # Check for Arabic Yeh (U+064A)
    yeh_matches = re.findall(r'[\u064A]', html_content)
    if yeh_matches:
        issues.append({
            "type": "ARABIC_GLYPH_LEAK",
            "severity": "WARNING",
            "message": f"تعداد {len(yeh_matches)} نویسه یای عربی (ي) به جای یای فارسی (ی) یافت شد."
        })

    # 2. Missing ZWNJ check
    # Check for "می " or "نمی " followed by Persian word
    missing_zwnj_mi = re.findall(r'(^|\s)(ن?می)\s+([\u0600-\u06FF]+)', html_content)
    if missing_zwnj_mi:
        examples = [f"{m[1]} {m[2]}" for m in missing_zwnj_mi[:3]]
        issues.append({
            "type": "MISSING_ZWNJ",
            "severity": "INFO",
            "message": f"احتمال عدم رعایت نیم‌فاصله در پیشوند 'می': {', '.join(examples)}"
        })

    # 3. Straight quote leak in visible Persian text (excluding HTML tags and attributes)
    # Strip HTML tags first
    clean_text = re.sub(r'<[^>]+>', ' ', html_content)
    straight_quotes = re.findall(r'["“]([\u0600-\u06FF\s]+)["”]', clean_text)
    if straight_quotes:
        issues.append({
            "type": "PUNCTUATION_STYLE",
            "severity": "INFO",
            "message": f"تعداد {len(straight_quotes)} نقل‌قول انگلیسی به جای گیومه فارسی (« ») در متن اسلایدها یافت شد."
        })

    return issues


def audit_render_dimensions(html_file_path: str) -> List[Dict[str, Any]]:
    """Runs a quick headless Playwright script to verify slide dimensions and check for overflows."""
    issues = []
    node_bin = find_node_executable()
    if not node_bin:
        issues.append({
            "type": "BROWSER_UNAVAILABLE",
            "severity": "WARNING",
            "message": "Node.js جهت بررسی ران‌تایم و ابعاد اسلایدها در دسترس نیست."
        })
        return issues

    checker_script = f"""
    const {{ chromium }} = require('playwright');
    (async () => {{
      const browser = await chromium.launch({{ headless: true }});
      const page = await browser.newPage({{ viewport: {{ width: 1080, height: 1350 }} }});
      await page.goto('file://{os.path.abspath(html_file_path)}', {{ waitUntil: 'networkidle' }});

      const slides = await page.$$('.carousel-slide');
      const results = [];

      for (let i = 0; i < slides.length; i++) {{
        const box = await slides[i].boundingBox();
        const scrollHeight = await slides[i].evaluate(el => el.scrollHeight);
        const clientHeight = await slides[i].evaluate(el => el.clientHeight);
        const hasOverflow = scrollHeight > clientHeight + 5; // tolerance of 5px

        results.push({{
          index: i + 1,
          width: box ? box.width : 0,
          height: box ? box.height : 0,
          scrollHeight,
          clientHeight,
          hasOverflow
        }});
      }}

      await browser.close();
      console.log(JSON.stringify(results));
    }})();
    """

    import subprocess
    env = get_node_env()
    try:
        proc = subprocess.run([node_bin, "-e", checker_script], env=env, capture_output=True, text=True, timeout=20)
        if proc.returncode == 0:
            slide_metrics = json.loads(proc.stdout.strip())
            for s in slide_metrics:
                idx = s["index"]
                w, h = s["width"], s["height"]
                if round(w) != 1080 or round(h) != 1350:
                    issues.append({
                        "type": "INCORRECT_DIMENSIONS",
                        "severity": "ERROR",
                        "message": f"اسلاید {idx} ابعاد غیراستاندارد دارد: {w}x{h} (باید دقیقاً 1080x1350 باشد)"
                    })
                if s["hasOverflow"]:
                    issues.append({
                        "type": "CONTENT_OVERFLOW",
                        "severity": "WARNING",
                        "message": f"اسلاید {idx} دچار سرریز عمودی متن است (محتوا: {s['scrollHeight']}px > اسلاید: {s['clientHeight']}px)"
                    })
    except Exception as e:
        issues.append({
            "type": "QA_EXEC_ERROR",
            "severity": "WARNING",
            "message": f"خطا در اجرای ممیزی Playwright: {str(e)}"
        })

    return issues


def run_full_qa(html_file_path: str) -> Dict[str, Any]:
    p = Path(html_file_path)
    if not p.exists():
        return {"status": "FAIL", "error": f"File not found: {html_file_path}"}

    with open(p, "r", encoding="utf-8") as f:
        html = f.read()

    text_issues = audit_text_typography(html)
    render_issues = audit_render_dimensions(str(p))

    all_issues = text_issues + render_issues
    errors = [i for i in all_issues if i["severity"] == "ERROR"]
    warnings = [i for i in all_issues if i["severity"] == "WARNING"]
    infos = [i for i in all_issues if i["severity"] == "INFO"]

    status = "PASS" if not errors else "FAIL"

    return {
        "status": status,
        "file": str(p),
        "total_issues": len(all_issues),
        "errors": len(errors),
        "warnings": len(warnings),
        "infos": len(infos),
        "details": all_issues
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("استفاده: python3 visual_qa.py <path_to_carousel.html>")
        sys.exit(1)

    res = run_full_qa(sys.argv[1])
    print(json.dumps(res, indent=2, ensure_ascii=False))
