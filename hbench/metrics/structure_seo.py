"""Deterministic structural & SEO preservation audit.

Measures preservation of:
  - Markdown headings (`#`, `##`, `###`)
  - Bullet / numbered lists
  - Paragraph breaks (penalizing collapsing multi-paragraph text into one wall of text)
  - Required target SEO keyphrases (case-insensitive substring / normalized whitespace match)
"""
from __future__ import annotations

import re
from typing import Any

_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+\S+", re.M)
_LIST_ITEM_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+\S+", re.M)


def _norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").lower()).strip()


def _paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", (text or "").strip()) if p.strip()]


def score_structure_seo(
    source_text: str,
    rewrite_text: str,
    required_keywords: list[str] | None = None,
) -> dict[str, Any]:
    source_text = source_text or ""
    rewrite_text = rewrite_text or ""

    src_h = len(_HEADING_RE.findall(source_text))
    rew_h = len(_HEADING_RE.findall(rewrite_text))
    heading_ret = min(1.0, rew_h / src_h) if src_h > 0 else None

    src_li = len(_LIST_ITEM_RE.findall(source_text))
    rew_li = len(_LIST_ITEM_RE.findall(rewrite_text))
    list_ret = min(1.0, rew_li / src_li) if src_li > 0 else None

    src_p = max(1, len(_paragraphs(source_text)))
    rew_p = len(_paragraphs(rewrite_text))
    if src_p == 1:
        para_score = 1.0 if rew_p >= 1 else 0.0
    else:
        para_score = min(1.0, rew_p / src_p) * min(1.0, (src_p * 1.6) / max(1, rew_p))

    kws = [k.strip() for k in (required_keywords or []) if k and k.strip()]
    rew_norm = _norm_ws(rewrite_text)
    kw_hits = sum(1 for kw in kws if _norm_ws(kw) in rew_norm)
    kw_ret = (kw_hits / len(kws)) if kws else None

    # Combine applicable components cleanly
    parts: list[tuple[float, float]] = [(0.25, para_score)]
    if heading_ret is not None:
        parts.append((0.30, heading_ret))
    if list_ret is not None:
        parts.append((0.15, list_ret))
    if kw_ret is not None:
        parts.append((0.40, kw_ret))

    w_tot = sum(w for w, _ in parts)
    combined = sum(w * v for w, v in parts) / w_tot if w_tot else 1.0

    return {
        "structure_score": round(float(combined), 4),
        "src_headings": src_h,
        "rew_headings": rew_h,
        "heading_retention": round(float(heading_ret), 4) if heading_ret is not None else None,
        "list_retention": round(float(list_ret), 4) if list_ret is not None else None,
        "para_score": round(float(para_score), 4),
        "kw_total": len(kws),
        "kw_hits": kw_hits,
        "keyword_retention": round(float(kw_ret), 4) if kw_ret is not None else None,
    }
