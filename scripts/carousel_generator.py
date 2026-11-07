#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tabaghe Persian Carousel Generator
---------------------------------
Transforms structured carousel content (JSON or YAML) into pixel-perfect 1080x1350
Instagram portrait slides with complete Persian typography formatting and chosen design systems.
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, List

# Import our typography engine
sys.path.insert(0, str(Path(__file__).parent))
from persian_typography import process_persian_content, to_persian_numerals
from font_registry import generate_font_faces_css


BASE_DIR = Path(__file__).resolve().parent.parent


def load_brand(brand_id: str) -> Dict[str, Any]:
    brand_path = BASE_DIR / "brands" / f"{brand_id}.json"
    if not brand_path.exists():
        fallback_path = BASE_DIR / "brands" / "tabaghe.json"
        if fallback_path.exists():
            print(f"[هشدار] پروفایل برند '{brand_id}' یافت نشد؛ از برند پیش‌فرض طبقه استفاده می‌شود.")
            brand_path = fallback_path
        else:
            raise FileNotFoundError(f"Brand profile not found: {brand_path}")

    with open(brand_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_slide_header(brand: Dict[str, Any], kicker: str, numeral_mode: str) -> str:
    logo_cfg = brand.get("logo", {})
    logo_type = logo_cfg.get("type", "text")
    kicker_formatted = process_persian_content(kicker, numeral_mode=numeral_mode, isolate_latin=True)

    if logo_type == "image":
        img_src = logo_cfg.get("image_path", "")
        brand_name_fa = brand.get("name_fa", "حقیقت بیوتی")
        subtext = logo_cfg.get("subtext", "BEAUTY SHOP")
        return f"""
    <div class="slide-header">
      <div class="brand-badge" style="gap: 16px;">
        <img src="{img_src}" alt="{brand_name_fa}" class="brand-logo-img" style="width: 52px; height: 52px; border-radius: 50%; object-fit: cover; border: 1.5px solid var(--border-color, rgba(255,255,255,0.2)); box-shadow: 0 4px 12px rgba(0,0,0,0.25);" />
        <div>
          <span class="brand-logo-text" style="display:block; font-size:22px; line-height: 1.2;">{brand_name_fa}</span>
          <span class="brand-subtext" style="font-size:13px; opacity:0.75; letter-spacing: 1.5px;">{subtext}</span>
        </div>
      </div>
      <div class="category-kicker">{kicker_formatted}</div>
    </div>
    """

    logo_text = logo_cfg.get("text", brand.get("name_fa", "طَـبَـقَـه"))
    subtext = logo_cfg.get("subtext", "STUDIO")

    return f"""
    <div class="slide-header">
      <div class="brand-badge">
        <span class="brand-logo-text">{logo_text}</span>
        <span class="brand-subtext">{subtext}</span>
      </div>
      <div class="category-kicker">{kicker_formatted}</div>
    </div>
    """


def build_slide_footer(brand: Dict[str, Any], current_slide: int, total_slides: int, is_last: bool, numeral_mode: str) -> str:
    handle = brand.get("handle", "@tabaghe.agency")

    if numeral_mode == "persian":
        cur_str = to_persian_numerals(str(current_slide).zfill(2))
        tot_str = to_persian_numerals(str(total_slides).zfill(2))
        counter = f"{cur_str} / {tot_str}"
        swipe_label = "ورق بزنید"
    else:
        counter = f"{str(current_slide).zfill(2)} / {str(total_slides).zfill(2)}"
        swipe_label = "ورق بزنید"

    swipe_html = f'<div class="swipe-indicator"><span>{swipe_label}</span> <span class="swipe-arrow">←</span></div>' if not is_last else '<div class="swipe-indicator"><span>پایان</span></div>'

    return f"""
    <div class="slide-footer">
      <div class="footer-handle">{handle}</div>
      <div class="footer-counter">{counter}</div>
      {swipe_html}
    </div>
    """


def render_slide_body(slide_data: Dict[str, Any], numeral_mode: str) -> str:
    stype = slide_data.get("type", "standard")

    def fmt(txt):
        return process_persian_content(txt or "", numeral_mode=numeral_mode, isolate_latin=True)

    if stype == "hook":
        badge = slide_data.get("badge")
        badge_html = f'<div class="magazine-badge bold-tag beauty-tag">{fmt(badge)}</div>' if badge else ""
        title = fmt(slide_data.get("title", ""))
        subtitle = fmt(slide_data.get("subtitle", ""))
        img = slide_data.get("image")
        is_trans = ("transparent" in str(img).lower()) or slide_data.get("transparent", False)
        frame_cls = "product-hero-frame transparent-mode" if is_trans else "product-hero-frame"
        img_html = f'<div class="product-hero-container"><div class="{frame_cls}"><img src="{img}" alt="{title}" /></div></div>' if img else ""
        return f"""
        <div class="slide-body">
          {badge_html}
          <h1 class="hook-title">{title}</h1>
          <p class="hook-subtitle">{subtitle}</p>
          {img_html}
        </div>
        """

    elif stype == "context":
        title = fmt(slide_data.get("title", ""))
        lead = fmt(slide_data.get("lead", ""))
        body = fmt(slide_data.get("body", ""))
        callout = slide_data.get("callout")
        callout_html = f'<div class="magazine-callout">{fmt(callout)}</div>' if callout else ""
        img = slide_data.get("image")
        is_trans = ("transparent" in str(img).lower()) or slide_data.get("transparent", False)
        frame_cls = "product-hero-frame transparent-mode" if is_trans else "product-hero-frame"
        img_html = f'<div class="product-hero-container" style="margin:16px 0;"><div class="{frame_cls}" style="height:380px;"><img src="{img}" alt="{title or lead}" /></div></div>' if img else ""

        return f"""
        <div class="slide-body">
          <h2 class="content-lead">{title or lead}</h2>
          <p class="content-body">{body}</p>
          {img_html}
          {callout_html}
        </div>
        """

    elif stype in ("product_split", "product_showcase"):
        title = fmt(slide_data.get("title", ""))
        lead = fmt(slide_data.get("lead", ""))
        products = slide_data.get("products", [])
        prod_html = ""
        for p in products:
            p_img = p.get("image", "")
            p_title = fmt(p.get("title", ""))
            p_desc = fmt(p.get("desc", ""))
            p_tag = fmt(p.get("badge", ""))
            b_tag = f'<span class="beauty-tag" style="font-size:18px; padding:4px 16px; margin-bottom:8px;">{p_tag}</span>' if p_tag else ""
            is_p_trans = ("transparent" in str(p_img).lower()) or p.get("transparent", False)
            img_cls = "product-split-img transparent-mode" if is_p_trans else "product-split-img"
            img_tag = f'<img src="{p_img}" class="{img_cls}" alt="{p_title}" />' if p_img else ""
            prod_html += f"""
            <div class="product-split-card">
              {img_tag}
              <div class="product-split-info">
                {b_tag}
                <h4>{p_title}</h4>
                <p>{p_desc}</p>
              </div>
            </div>
            """

        return f"""
        <div class="slide-body">
          <h2 class="content-lead">{title}</h2>
          {f'<p class="content-body" style="margin-bottom:18px;">{lead}</p>' if lead else ''}
          <div>
            {prod_html}
          </div>
        </div>
        """

    elif stype == "cards":
        title = fmt(slide_data.get("title", ""))
        lead = fmt(slide_data.get("lead", ""))
        cards = slide_data.get("cards", [])

        cards_html = ""
        for c in cards:
            c_title = fmt(c.get("title", ""))
            c_desc = fmt(c.get("desc", ""))
            c_badge = fmt(c.get("badge", ""))
            b_tag = f'<span class="tag-pill" style="background:rgba(255,255,255,0.08); font-size:14px; margin-bottom:8px;">{c_badge}</span>' if c_badge else ""
            cards_html += f"""
            <div class="info-card">
              {b_tag}
              <div class="card-title">{c_title}</div>
              <div class="card-desc">{c_desc}</div>
            </div>
            """

        return f"""
        <div class="slide-body">
          <h2 class="content-lead">{title}</h2>
          {f'<p class="content-body" style="margin-bottom:20px;">{lead}</p>' if lead else ''}
          <div class="cards-container">
            {cards_html}
          </div>
        </div>
        """

    elif stype == "comparison":
        title = fmt(slide_data.get("title", ""))
        lead = fmt(slide_data.get("lead", ""))
        wrong = fmt(slide_data.get("wrong", ""))
        right = fmt(slide_data.get("right", ""))
        wrong_label = fmt(slide_data.get("wrong_label", "رویکرد منسوخ و سنتی"))
        right_label = fmt(slide_data.get("right_label", "رویکرد نوین و سیستماتیک"))

        return f"""
        <div class="slide-body">
          <h2 class="content-lead">{title}</h2>
          {f'<p class="content-body">{lead}</p>' if lead else ''}
          <div class="comparison-container">
            <div class="comparison-row wrong">
              <div>
                <div style="font-size:17px; opacity:0.8; margin-bottom:4px;">✕ {wrong_label}</div>
                <div>{wrong}</div>
              </div>
            </div>
            <div class="comparison-row right">
              <div>
                <div style="font-size:17px; opacity:0.9; margin-bottom:4px;">✓ {right_label}</div>
                <div>{right}</div>
              </div>
            </div>
          </div>
        </div>
        """

    elif stype == "summary":
        title = fmt(slide_data.get("title", "چکیده و فرمول عملی (ذخیره کنید)"))
        lead = fmt(slide_data.get("lead", "برای بازبینی در پروژه‌های آینده این پست را ذخیره نمایید."))
        items = slide_data.get("items", [])

        items_html = ""
        for idx, item in enumerate(items, 1):
            num = to_persian_numerals(str(idx).zfill(2)) if numeral_mode == "persian" else str(idx).zfill(2)
            i_title = fmt(item.get("title", ""))
            i_desc = fmt(item.get("desc", ""))
            items_html += f"""
            <div class="takeaway-item">
              <div class="takeaway-number">{num}</div>
              <div class="takeaway-text">
                <h4>{i_title}</h4>
                <p>{i_desc}</p>
              </div>
            </div>
            """

        return f"""
        <div class="slide-body">
          <h2 class="content-lead">{title}</h2>
          <p class="content-body" style="margin-bottom:24px;">{lead}</p>
          <div class="takeaways-grid">
            {items_html}
          </div>
        </div>
        """

    elif stype == "cta":
        title = fmt(slide_data.get("title", "همراه با استودیو طبقه"))
        body = fmt(slide_data.get("body", "برای دریافت مشاوره دیزاین هویت برند یا دریافت فایل منبع، در دایرکت پیام دهید."))
        button_text = fmt(slide_data.get("button_text", "ارسال پیام در دایرکت"))
        chips = slide_data.get("chips", ["ذخیره پست", "اشتراک‌گذاری با تیم", "ارسال دیدگاه"])
        chips_html = " ".join([f'<span class="tag-pill" style="background:rgba(255,255,255,0.08); font-size:16px;">{fmt(c)}</span>' for c in chips])

        return f"""
        <div class="slide-body">
          <div class="cta-box">
            <h2 class="cta-title">{title}</h2>
            <p class="content-body" style="text-align:center; max-width:700px; margin:0 auto 28px auto;">{body}</p>
            <div style="display:flex; justify-content:center; gap:12px; margin-bottom:28px;">
              {chips_html}
            </div>
            <div>
              <div class="cta-action-pill">{button_text} ←</div>
            </div>
          </div>
        </div>
        """

    else:
        # Default text / quote slide
        title = fmt(slide_data.get("title", ""))
        body = fmt(slide_data.get("body", ""))
        quote = slide_data.get("quote")
        quote_html = f'<div class="pull-quote"><div class="pull-quote-text">{fmt(quote.get("text", ""))}</div><span class="pull-quote-author">{fmt(quote.get("author", ""))}</span></div>' if quote else ""

        return f"""
        <div class="slide-body">
          <h2 class="content-lead">{title}</h2>
          <p class="content-body">{body}</p>
          {quote_html}
        </div>
        """


def generate_carousel_html(config: Dict[str, Any], output_path: Path) -> Path:
    brand_id = config.get("brand", "tabaghe")
    theme_name = config.get("design_system", "editorial")
    kicker = config.get("category", "روایت بصری و دیزاین")
    slides = config.get("slides", [])
    total_slides = len(slides)

    brand = load_brand(brand_id)
    numeral_mode = brand.get("typography", {}).get("numeral_format", "persian")
    font_family_override = config.get("font_family") or brand.get("typography", {}).get("font_family_primary")

    # Read Core CSS, Theme CSS, and Auto-discovered font-faces
    core_css_path = BASE_DIR / "design_systems" / "core.css"
    theme_css_path = BASE_DIR / "design_systems" / f"{theme_name}.css"

    with open(core_css_path, "r", encoding="utf-8") as f:
        core_css = f.read()

    theme_css = ""
    if theme_css_path.exists():
        with open(theme_css_path, "r", encoding="utf-8") as f:
            theme_css = f.read()

    dynamic_font_faces = generate_font_faces_css()
    font_override_css = f":root {{ --font-persian: '{font_family_override}', 'Vazirmatn', sans-serif !important; }}" if font_family_override else ""

    # Generate slides HTML
    slides_markup = []
    for idx, slide_data in enumerate(slides, 1):
        is_last = (idx == total_slides)
        header_html = build_slide_header(brand, kicker, numeral_mode)
        body_html = render_slide_body(slide_data, numeral_mode)
        footer_html = build_slide_footer(brand, idx, total_slides, is_last, numeral_mode)

        slide_html = f"""
        <section class="carousel-slide" id="slide-{idx}">
          <div class="slide-inner">
            {header_html}
            {body_html}
            {footer_html}
          </div>
        </section>
        """
        slides_markup.append(slide_html)

    full_html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{config.get("title", "Tabaghe Persian Carousel")}</title>
  <style>
/* Automatically Discovered Font-Faces */
{dynamic_font_faces}

{font_override_css}

{core_css}

{theme_css}
  </style>
</head>
<body class="{theme_name}-theme">
  <main class="carousel-container">
{"".join(slides_markup)}
  </main>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    return output_path


def build_carousel(spec_path: str, render_png: bool = True, scale: int = 2) -> Dict[str, Any]:
    with open(spec_path, "r", encoding="utf-8") as f:
        if spec_path.endswith(".json"):
            config = json.load(f)
        else:
            import yaml
            config = yaml.safe_load(f)

    carousel_id = config.get("id", Path(spec_path).stem)
    out_dir = BASE_DIR / "dist" / carousel_id
    html_out = out_dir / "index.html"

    print(f"[سازنده طبقه] در حال ساخت کاروسل '{carousel_id}'...")
    generate_carousel_html(config, html_out)
    print(f"✓ فایل HTML کاروسل ایجاد شد: {html_out}")

    png_paths = []
    if render_png:
        from render import run_render
        print(f"[سازنده طبقه] آغاز رندر اسلایدها با مقیاس {scale}x...")
        ret = run_render(str(html_out), str(out_dir), scale=scale)
        if ret == 0:
            png_paths = sorted(list(out_dir.glob("slide-*.png")))
            print(f"✓ تمام اسلایدها ({len(png_paths)} عدد) رندر شدند.")
        else:
            print(f"[هشدار] رندر اسلایدها با کد {ret} خاتمه یافت.")

    return {
        "carousel_id": carousel_id,
        "html_path": str(html_out),
        "output_dir": str(out_dir),
        "png_count": len(png_paths),
        "png_paths": [str(p) for p in png_paths]
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("استفاده: python3 carousel_generator.py <مشخصات_کاروسل.json>")
        sys.exit(1)

    spec = sys.argv[1]
    res = build_carousel(spec, render_png=True, scale=2)
    print("خروجی:", json.dumps(res, indent=2, ensure_ascii=False))
