#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Context-to-Carousel Generator
------------------------------------
Ingests a topic or context brief, brand guidelines, and font preferences,
structures the 5-stage Swipe Funnel, and triggers compilation and rendering.
"""

import os
import sys
import json
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
from carousel_generator import build_carousel
from font_registry import scan_available_fonts


def create_carousel_from_context(
    topic: str,
    brand_id: str = "tabaghe",
    design_system: str = "editorial",
    category: str = "دیزاین و استراتژی برند",
    font_family: str = None,
    output_id: str = None,
    render_png: bool = True
):
    carousel_id = output_id or f"carousel_{topic[:15].strip().replace(' ', '_')}"
    # sanitize id
    carousel_id = "".join([c if c.isalnum() or c == '_' else '' for c in carousel_id]) or "custom_carousel"

    # Verify font if provided
    available_fonts = scan_available_fonts()
    font_families = list(set(f["family"] for f in available_fonts))

    chosen_font = font_family or (font_families[0] if font_families else "Vazirmatn")

    # Build the 5-stage Swipe Funnel structure
    spec = {
        "id": carousel_id,
        "title": topic,
        "brand": brand_id,
        "design_system": design_system,
        "category": category,
        "font_family": chosen_font,
        "slides": [
            {
                "type": "hook",
                "badge": "راهنمای تخصصی طبقه",
                "title": f"چگونه <span class=\"highlight\">{topic}</span> قواعد بازی را تغییر می‌دهد؟",
                "subtitle": "تحلیل عمیق و راهنمای عملی گام‌به‌گام برای پیاده‌سازی اصولی در پروژه‌ها و سازمان‌های مدرن."
            },
            {
                "type": "context",
                "lead": "چرا رویکردهای سنتی دیگر پاسخگوی نیاز امروز نیستند؟",
                "body": f"در مواجهه با {topic}، اغلب تیم‌ها دچار پراکندگی و تصمیم‌گیری‌های مقطعی می‌شوند. ایجاد یک مدل سیستماتیک و منسجم، کلید پیشگیری از اتلاف منابع و حفظ تمرکز است.",
                "callout": "«کیفیت نهایی یک اثر حاصل تصمیم‌های نامرئی در مرحله زیرساخت و دیزاین سیستم است.»"
            },
            {
                "type": "cards",
                "title": "۳ ستون کلیدی در پیاده‌سازی موفق",
                "lead": "اصول بنیادینی که باید مد نظر قرار دهید:",
                "cards": [
                    {
                        "badge": "ستون اول",
                        "title": "یکپارچگی و شفافیت ساختار",
                        "desc": "تعریف دقیق متغیرها، استانداردسازی فرآیندها و کاهش اصطکاک میان اعضای تیم."
                    },
                    {
                        "badge": "ستون دوم",
                        "title": "انعطاف‌پذیری و مقیاس‌پذیری",
                        "desc": "طراحی الگوهایی که با گسترش ابعاد محصول یا سازمان، نیاز به بازنویسی مجدد نداشته باشند."
                    },
                    {
                        "badge": "ستون سوم",
                        "title": "سنجش مداوم و بازخورد بلادرنگ",
                        "desc": "پایش نتایج واقعی، تحلیل رفتار کاربران و اعمال بهینه‌سازی‌های مستمر."
                    }
                ]
            },
            {
                "type": "summary",
                "title": "چکیده و فرمول عملی (حتماً ذخیره کنید)",
                "lead": "برای ارزیابی و بازبینی در جلسات آینده، این ۴ اصل را ذخیره کنید:",
                "items": [
                    {
                        "title": "حفظ سادگی و پرهیز از پیچیدگی غیرضروری",
                        "desc": "ساده‌ترین راه‌حلی که مسأله را به طور کامل حل می‌کند، بهترین راه‌حل است."
                    },
                    {
                        "title": "استفاده از دیزاین سیستم‌های پایدار",
                        "desc": "پایبندی به استایل‌گایدها و زبان بصری تعریف شده برند."
                    },
                    {
                        "title": "مستندسازی و اشتراک دانش تیمی",
                        "desc": "ثبت تجربه‌ها برای تسریع آموزش و توسعه اعضای جدید."
                    },
                    {
                        "title": "تمرکز بر ارزش خلق شده برای مخاطب",
                        "desc": "اولویت‌بخشی به اثرگذاری بر رضایت و رفع نیازهای کاربر نهایی."
                    }
                ]
            },
            {
                "type": "cta",
                "title": "همراه با استودیو خلاقیت طبقه",
                "body": "برای پیاده‌سازی این راهکارها در سازمان خود یا دریافت کانسپت بصری اختصاصی، در دایرکت با ما در تماس باشید.",
                "button_text": "شروع همکاری و مشاوره",
                "chips": ["ذخیره برای تیم", "اشتراک‌گذاری", "دیدگاه شما چیست؟"]
            }
        ]
    }

    # Save generated spec
    spec_path = BASE_DIR / "dist" / f"{carousel_id}_spec.json"
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)

    print(f"[کانتکست طبقه] مشخصات کاروسل بر پایه گایدلاین تولید شد: {spec_path}")

    # Build and Render
    return build_carousel(str(spec_path), render_png=render_png, scale=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="تولید خودکار کاروسل از کانتکست و گایدلاین")
    parser.add_argument("--topic", required=True, help="موضوع یا متن کانتکست کاروسل")
    parser.add_argument("--brand", default="tabaghe", help="شناسه برند (مثلاً tabaghe, mina-boutique, pulse-tech)")
    parser.add_argument("--style", default="editorial", help="سبک دیزاین (editorial, magazine, educational, luxury, commercial, bold)")
    parser.add_argument("--font", default=None, help="نام فونت موجود در پوشه fonts")
    parser.add_argument("--id", default=None, help="شناسه خروجی کاروسل")

    args = parser.parse_args()
    res = create_carousel_from_context(
        topic=args.topic,
        brand_id=args.brand,
        design_system=args.style,
        font_family=args.font,
        output_id=args.id,
        render_png=True
    )
    print("خروجی نهایی:", json.dumps(res, indent=2, ensure_ascii=False))
