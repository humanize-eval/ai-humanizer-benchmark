"""Deterministic factual invariant audit: numbers, percentages, currencies, dates, citations, URLs.

Measures whether a rewritten passage preserved exact quantitative facts and academic citations
without dropping, rounding destructively, or corrupting them.
"""
from __future__ import annotations

import re
from typing import Any

# Matches standalone numeric quantities including 4+ digit plain numbers, comma-grouped thousands, decimals, %, currency
_NUM_RE = re.compile(r"(?<![A-Za-z0-9_])[$€£]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?(?![A-Za-z0-9_])")
# Matches APA/Harvard parenthetical citations: (Smith, 2024), (Chen et al., 2025), (WHO, 2023a)
_PAREN_CITE_RE = re.compile(
    r"\([A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+(?:\s+(?:et\s+al\.|&|and)\s+[A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+|\s+et\s+al\.)?,?\s*(?:19|20)\d{2}[a-z]?(?:;\s*[^)]{3,40})?\)"
)
# Matches IEEE bracketed citations: [1], [12], [3, 4]
_BRACKET_CITE_RE = re.compile(r"\[\d{1,3}(?:\s*[-,–]\s*\d{1,3})*\]")
# Matches URLs
_URL_RE = re.compile(r"https?://[^\s)\]>\"']+")


def _norm_num(token: str) -> str:
    """Normalize numeric string: '$1,200.0' -> '1200', '14.3%' -> '14.3%'."""
    t = token.strip().replace(",", "")
    is_pct = t.endswith("%")
    core = t.lstrip("$€£").rstrip("%")
    if "." in core:
        core = core.rstrip("0").rstrip(".")
    return f"{core}%" if is_pct else core


def _extract_numbers(text: str) -> list[str]:
    raw = _NUM_RE.findall(text or "")
    # Normalize "14.3 percent" / "14.3 por ciento" / "14.3 %" as percentage equivalence check later
    seen: list[str] = []
    for tok in raw:
        n = _norm_num(tok)
        if n and n not in seen:
            seen.append(n)
    return seen


def _extract_citations(text: str) -> list[str]:
    found = _PAREN_CITE_RE.findall(text or "") + _BRACKET_CITE_RE.findall(text or "")
    return list(dict.fromkeys(c.strip() for c in found))


def _number_present(norm_num: str, rewrite_text: str, rewrite_nums: set[str]) -> bool:
    if norm_num in rewrite_nums:
        return True
    if norm_num.endswith("%"):
        bare = norm_num[:-1]
        # Accept "14.3 percent" / "14.3 per cent" / "14.3 por ciento" / "14.3 Prozent" / "14.3 pour cent"
        if bare in rewrite_nums and re.search(
            rf"\b{re.escape(bare)}\s*(?:%|percent|per\s+cent|por\s+ciento|por\s+cento|prozent|pour\s+cent)\b",
            rewrite_text,
            re.I,
        ):
            return True
        # Also allow bare comma-decimal European notation (14,3%)
        euro = bare.replace(".", ",")
        if euro in rewrite_text:
            return True
    else:
        euro = norm_num.replace(".", ",")
        if "." in norm_num and euro in rewrite_text:
            return True
    return False


def _citation_present(cite: str, rewrite_text: str) -> bool:
    if cite in rewrite_text:
        return True
    if cite.startswith("["):
        return cite.replace(" ", "") in rewrite_text.replace(" ", "")
    # Allow flexible conversion from "(Chen et al., 2025)" -> "Chen et al. (2025)" or "Chen and colleagues (2025)"
    year_m = re.search(r"(19|20)\d{2}[a-z]?", cite)
    author_m = re.search(r"\(([A-ZÀ-ÖØ-Þ][A-Za-zÀ-ÖØ-öø-ÿ'’\-]+)", cite)
    if year_m and author_m:
        yr = year_m.group(0)
        au = author_m.group(1)
        if re.search(rf"\b{re.escape(au)}\b.{{0,35}}\b{re.escape(yr)}\b", rewrite_text, re.I | re.S):
            return True
    return False


def score_entity_citation(
    source_text: str,
    rewrite_text: str,
    required_numbers: list[str] | None = None,
    required_citations: list[str] | None = None,
) -> dict[str, Any]:
    """Compute deterministic retention of numbers, citations, and URLs in [0, 1]."""
    source_text = source_text or ""
    rewrite_text = rewrite_text or ""

    src_nums = [_norm_num(x) for x in required_numbers] if required_numbers else _extract_numbers(source_text)
    src_nums = list(dict.fromkeys(x for x in src_nums if x))
    src_cites = list(dict.fromkeys(required_citations)) if required_citations else _extract_citations(source_text)
    src_urls = list(dict.fromkeys(_URL_RE.findall(source_text)))

    rew_nums = set(_extract_numbers(rewrite_text))

    num_hits = sum(1 for n in src_nums if _number_present(n, rewrite_text, rew_nums))
    cite_hits = sum(1 for c in src_cites if _citation_present(c, rewrite_text))
    url_hits = sum(1 for u in src_urls if u.rstrip(".,;") in rewrite_text)

    num_ret = (num_hits / len(src_nums)) if src_nums else None
    cite_ret = (cite_hits / len(src_cites)) if src_cites else None
    url_ret = (url_hits / len(src_urls)) if src_urls else None

    total_items = len(src_nums) + len(src_cites) + len(src_urls)
    if total_items == 0:
        combined = 1.0
    else:
        # Weight citations 2x when present because academic citation corruption is high-impact
        w_sum = len(src_nums) + 2 * len(src_cites) + len(src_urls)
        h_sum = num_hits + 2 * cite_hits + url_hits
        combined = h_sum / w_sum

    # Check if hallucinated new numbers were injected (informational diagnostic)
    hallucinated_nums = [n for n in rew_nums if n not in set(src_nums) and not any(n == s.rstrip("%") for s in src_nums)]

    return {
        "entity_retention": round(float(combined), 4),
        "num_total": len(src_nums),
        "num_hits": num_hits,
        "num_retention": round(float(num_ret), 4) if num_ret is not None else None,
        "cite_total": len(src_cites),
        "cite_hits": cite_hits,
        "cite_retention": round(float(cite_ret), 4) if cite_ret is not None else None,
        "url_total": len(src_urls),
        "url_retention": round(float(url_ret), 4) if url_ret is not None else None,
        "hallucinated_num_count": len(hallucinated_nums),
    }
