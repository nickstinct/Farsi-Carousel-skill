#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Persian Typography & RTL Engine for Tabaghe Instagram Carousel Skill
-------------------------------------------------------------------
Provides robust typography utilities:
- Persian vs Arabic character normalization (ی/ي, ک/ك)
- Half-space (ZWNJ / نیم‌فاصله) insertion for prefixes, suffixes, and compounds
- Persian / Latin numeral conversion
- Bidirectional isolation for mixed Persian/Latin text (preventing inverted punctuation)
- Persian punctuation standardization («گیومه»، ؟، ،، ؛)
"""

import re
import html

# Character maps
ARABIC_TO_PERSIAN_CHARS = {
    '\u064A': '\u06CC',  # ي -> ی
    '\u0649': '\u06CC',  # ى -> ی
    '\u0643': '\u06A9',  # ك -> ک
    '\u06C0': '\u0647\u0654',  # ۀ -> هٔ
    '\u0629': '\u062A',  # ة -> ت (optional contextually, standard in loans)
}

LATIN_TO_PERSIAN_DIGITS = {
    '0': '۰', '1': '۱', '2': '۲', '3': '۳', '4': '۴',
    '5': '۵', '6': '۶', '7': '۷', '8': '۸', '9': '۹'
}

PERSIAN_TO_LATIN_DIGITS = {v: k for k, v in LATIN_TO_PERSIAN_DIGITS.items()}

ARABIC_TO_PERSIAN_DIGITS = {
    '٠': '۰', '١': '۱', '٢': '۲', '٣': '۳', '٤': '۴',
    '٥': '۵', '٦': '۶', '٧': '۷', '٨': '۸', '٩': '۹'
}

ZWNJ = '\u200c'


def normalize_persian_chars(text: str) -> str:
    """Replaces Arabic-specific characters with proper Persian equivalents."""
    if not text:
        return text
    for ar, fa in ARABIC_TO_PERSIAN_CHARS.items():
        text = text.replace(ar, fa)
    for ar_digit, fa_digit in ARABIC_TO_PERSIAN_DIGITS.items():
        text = text.replace(ar_digit, fa_digit)
    return text


def to_persian_numerals(text: str) -> str:
    """Converts ASCII digits to Persian digits."""
    if not text:
        return text
    res = []
    for ch in text:
        res.append(LATIN_TO_PERSIAN_DIGITS.get(ch, ch))
    return "".join(res)


def to_latin_numerals(text: str) -> str:
    """Converts Persian digits to ASCII digits."""
    if not text:
        return text
    res = []
    for ch in text:
        res.append(PERSIAN_TO_LATIN_DIGITS.get(ch, ch))
    return "".join(res)


def apply_zwnj(text: str) -> str:
    """
    Applies Persian Zero-Width Non-Joiner (نیم‌فاصله) rules:
    - Prefix: می / نمی (e.g. می شود -> می‌شود)
    - Suffixes: ها, هایی, های, تر, ترین (e.g. ایده ها -> ایده‌ها, سریع تر -> سریع‌تر)
    - Possessive suffixes after silent 'h': خانه ام -> خانه‌ام
    """
    if not text:
        return text

    # Remove existing unnecessary spaces around ZWNJ
    text = re.sub(rf'\s*{ZWNJ}\s*', ZWNJ, text)

    # Prefix: می / نمی followed by space and Persian word
    # Matches 'می ' or 'نمی ' followed by word characters
    text = re.sub(r'(^|\s)(ن?می)\s+([\u0600-\u06FF]+)', rf'\1\2{ZWNJ}\3', text)

    # Suffix: ها / های / هایی / هایم / هایت / هایش / هایمان / هایتان / هایشان
    ha_pattern = r'([\u0600-\u06FF])\s+(ها|های|هایی|هایم|هایت|هایش|هایمان|هایتان|هایشان)\b'
    text = re.sub(ha_pattern, rf'\1{ZWNJ}\2', text)

    # Suffix: تر / ترین
    tar_pattern = r'([\u0600-\u06FF])\s+(تر|ترین)\b'
    text = re.sub(tar_pattern, rf'\1{ZWNJ}\2', text)

    # Suffix: ای / ام / ات / اش / مان / تان / شان after 'ه'
    text = re.sub(r'([\u0600-\u06FF]ه)\s+(ای|ام|ات|اش|مان|تان|شان)\b', rf'\1{ZWNJ}\2', text)

    # Common compound prepositions & words
    compounds = [
        ("فوق العاده", f"فوق{ZWNJ}العاده"),
        ("دست اندرکاران", f"دست{ZWNJ}اندرکاران"),
        ("تصمیم گیری", f"تصمیم{ZWNJ}گیری"),
        ("نتیجه گیری", f"نتیجه{ZWNJ}گیری"),
        ("به کارگیری", f"به{ZWNJ}کارگیری"),
        ("چشم انداز", f"چشم{ZWNJ}انداز"),
        ("پیش فرض", f"پیش{ZWNJ}فرض"),
        ("کاربرپسند", f"کاربر{ZWNJ}پسند"),
        ("اندازه گیری", f"اندازه{ZWNJ}گیری"),
        ("رو به رو", f"رو{ZWNJ}به{ZWNJ}رو"),
        ("گفت و گو", "گفت‌وگو"),
    ]
    for orig, comp in compounds:
        text = text.replace(orig, comp)

    return text


def format_persian_punctuation(text: str) -> str:
    """
    Standardizes quotation marks to Persian guillemets (« »)
    and maps standard punctuation to Persian equivalents.
    """
    if not text:
        return text

    # Convert English quotes around Persian text to guillemets
    # "متن" or “متن” -> «متن»
    text = re.sub(r'["“]([\u0600-\u06FF\s0-9۰-۹،؛؟\.\-_/]+?)["”]', r'«\1»', text)

    # Normalize standalone question marks and commas in Persian context
    # If preceded by Persian character, convert ? to ؟ and , to ،
    text = re.sub(r'([\u0600-\u06FF])\?', r'\1؟', text)
    text = re.sub(r'([\u0600-\u06FF]),', r'\1،', text)
    text = re.sub(r'([\u0600-\u06FF]);', r'\1؛', text)

    # Ensure clean spacing around guillemets
    text = re.sub(r'\s*«\s*', ' «', text)
    text = re.sub(r'\s*»\s*', '» ', text)

    # Clean multiple spaces
    text = re.sub(r'[ ]{2,}', ' ', text).strip()
    return text


def isolate_mixed_script(text: str, wrap_tag: str = "bdi") -> str:
    """
    Finds Latin words, acronyms, or numbers inside Persian text and wraps them
    in <bdi> (or <span dir="ltr">) so punctuation and RTL reading order remain intact.
    Does not wrap HTML tags or attributes.
    """
    if not text:
        return text

    # Pattern for Latin words/phrases/technical terms (e.g. "Playwright", "UI/UX", "AI 2.0", "@tabaghe.agency")
    # Matches words starting with ASCII letters or symbols
    latin_pattern = r'(?<![\w/&])([a-zA-Z0-9_\-@\.\+:]{2,}(?:\s+[a-zA-Z0-9_\-@\.\+:]{1,})*)(?![\w/&])'

    def replacer(match):
        val = match.group(1)
        # Avoid wrapping if it looks like an HTML tag or HTML entity
        if val.startswith('<') or val.startswith('&') or val.endswith(';'):
            return val
        return f'<{wrap_tag} class="latin-isolate">{val}</{wrap_tag}>'

    # Split text into HTML tags and plain text segments so we only isolate plain text
    parts = re.split(r'(<[^>]+>)', text)
    for i in range(len(parts)):
        if not parts[i].startswith('<'):
            parts[i] = re.sub(latin_pattern, replacer, parts[i])

    return "".join(parts)


def process_persian_content(text: str, numeral_mode: str = "persian", isolate_latin: bool = True) -> str:
    """
    Complete pipeline to sanitize, format, and enhance Persian text for carousels:
    1. Normalizes characters (Persian glyphs)
    2. Applies ZWNJ (نیم‌فاصله)
    3. Formats Persian punctuation
    4. Applies chosen numeral mode ('persian' or 'latin')
    5. Isolates mixed script (Latin phrases) with <bdi>
    """
    if not text:
        return ""

    out = normalize_persian_chars(text)
    out = apply_zwnj(out)
    out = format_persian_punctuation(out)

    if numeral_mode == "persian":
        out = to_persian_numerals(out)
    elif numeral_mode == "latin":
        out = to_latin_numerals(out)

    if isolate_latin:
        out = isolate_mixed_script(out)

    return out


if __name__ == "__main__":
    test_text = 'در سال 2026، سیستم جدید "AI" برای طراحی Carousel اینستاگرام معرفی شد! می تواند فوق العاده باشد.'
    processed = process_persian_content(test_text, numeral_mode="persian", isolate_latin=True)
    print("Original :", test_text)
    print("Processed:", processed)
