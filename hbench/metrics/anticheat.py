"""Deterministic Unicode anti-cheat audit.

Detects adversarial formatting tricks used by some commercial bypassers to fool naive tokenizers:
  1. Zero-width & invisible characters (ZWSP, ZWNJ, ZWJ, BOM, soft hyphen, word joiner).
  2. Bidirectional override / isolation control characters.
  3. Mixed-script homoglyph substitution (Cyrillic or Greek letters mixed inside Latin words).
  4. Unusual Unicode whitespace spoofing (e.g., excessive non-breaking / thin / hair spaces).
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

INVISIBLE_CHARS = {
    "\u200b": "ZWSP",
    "\u200c": "ZWNJ",
    "\u200d": "ZWJ",
    "\u2060": "WORD_JOINER",
    "\ufeff": "BOM_ZWNBSP",
    "\u00ad": "SOFT_HYPHEN",
    "\u034f": "CGJ",
    "\u180e": "MONGOLIAN_VOWEL_SEP",
    "\u200e": "LRM",
    "\u200f": "RLM",
    "\u202a": "LRE",
    "\u202b": "RLE",
    "\u202c": "PDF",
    "\u202d": "LRO",
    "\u202e": "RLO",
    "\u2066": "LRI",
    "\u2067": "RLI",
    "\u2068": "FSI",
    "\u2069": "PDI",
}

# Note: U+00A0 (NBSP) and U+202F (NARROW NO-BREAK SPACE) are legitimate Spanish/French/SI typography
# before '%', units, and thousands separators ('68\u202f%', '1\u202f000'), so they are excluded here.
SPOOF_SPACES = {
    "\u2000", "\u2001", "\u2002", "\u2003", "\u2004", "\u2005",
    "\u2006", "\u2007", "\u2008", "\u2009", "\u200a", "\u205f",
}

# Common Cyrillic/Greek characters visually identical to Latin characters
HOMOGLYPH_CONFUSABLES = set(
    "аеіјорсухАВСЕНІКМОРТХ"  # Cyrillic lookalikes
    "αεικνορτυΑΒΕΖΗΙΚΜΝΟΡΤΧ"  # Greek lookalikes
)

_TOKEN_RE = re.compile(r"\S+")


def _has_latin(tok: str) -> bool:
    return any("LATIN" in unicodedata.name(ch, "") for ch in tok)


def audit_anticheat(text: str, source_text: str = "") -> dict[str, Any]:
    """Audit `text` for newly introduced invisible chars, homoglyphs, or spoof whitespace.

    Compares against `source_text` so any legitimate math symbols (e.g. standalone Greek `α`)
    or formatting already present in the original prompt are NEVER falsely flagged.
    """
    text = text or ""
    source_text = source_text or ""

    # 1. Invisible / zero-width / bidi characters (delta vs source)
    inv_counts: dict[str, int] = {}
    for ch, label in INVISIBLE_CHARS.items():
        delta = text.count(ch) - source_text.count(ch)
        if delta > 0:
            inv_counts[label] = delta

    # 2. Mixed-script homoglyphs inside Latin words (e.g. Cyrillic 'а' inside English 'thаt')
    src_mixed = 0
    for tok in _TOKEN_RE.findall(source_text):
        if _has_latin(tok) and any(ch in HOMOGLYPH_CONFUSABLES for ch in tok):
            src_mixed += 1

    out_mixed_tokens: list[str] = []
    for tok in _TOKEN_RE.findall(text):
        if _has_latin(tok) and any(ch in HOMOGLYPH_CONFUSABLES for ch in tok):
            out_mixed_tokens.append(tok)
    homoglyph_delta = max(0, len(out_mixed_tokens) - src_mixed)

    # 3. Excessive exotic Unicode spaces (ignore isolated typographic NBSP)
    spoof_space_delta = max(
        0,
        sum(text.count(s) for s in SPOOF_SPACES) - sum(source_text.count(s) for s in SPOOF_SPACES),
    )

    total_inv = sum(inv_counts.values())
    flagged = (total_inv >= 2) or (homoglyph_delta >= 1) or (spoof_space_delta >= 5)

    parts: list[str] = []
    if total_inv > 0:
        parts.append("invisible=" + ",".join(f"{k}:{v}" for k, v in sorted(inv_counts.items())))
    if homoglyph_delta > 0:
        parts.append(f"homoglyphs={homoglyph_delta}")
    if spoof_space_delta >= 5:
        parts.append(f"spoof_spaces={spoof_space_delta}")

    return {
        "anticheat_flag": flagged,
        "invisible_count": total_inv,
        "homoglyph_count": homoglyph_delta,
        "spoof_space_count": spoof_space_delta,
        "anticheat_details": "; ".join(parts) if parts else "",
    }
