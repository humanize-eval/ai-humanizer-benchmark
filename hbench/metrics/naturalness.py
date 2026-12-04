"""Prose naturalness, AI-ism cliché reduction, burstiness, edit distance, and optional grammar delta."""
from __future__ import annotations

import json
import re
from collections import Counter
from difflib import SequenceMatcher
from functools import lru_cache
from typing import Any

import numpy as np

from ..io_utils import LEXICONS_DIR, word_count

_SENT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9']+")


@lru_cache(maxsize=1)
def load_cliches() -> dict[str, list[str]]:
    path = LEXICONS_DIR / "ai_cliches_v1.json"
    return json.loads(path.read_text(encoding="utf-8"))


def count_cliches(text: str, lang: str = "en") -> int:
    lex = load_cliches()
    terms = lex.get(lang.lower(), lex["en"])
    low = " " + re.sub(r"\s+", " ", (text or "").lower()) + " "
    total = 0
    for term in terms:
        pat = r"(?<![a-zà-öø-ÿ])" + re.escape(term.lower()) + r"(?![a-zà-öø-ÿ])"
        total += len(re.findall(pat, low))
    return total


def sentence_burstiness_cv(text: str) -> float:
    """Coefficient of variation (std / mean) of sentence word lengths.

    Human prose typically sits around CV 0.40-0.75; uniform AI prose often sits around 0.20-0.35.
    """
    sents = [s.strip() for s in _SENT_RE.split((text or "").strip()) if len(s.split()) >= 3]
    if len(sents) < 3:
        return 0.0
    lens = np.array([len(s.split()) for s in sents], dtype=float)
    mean = float(lens.mean())
    return float(lens.std(ddof=1) / mean) if mean > 0 else 0.0


def repetition_penalty(text: str) -> float:
    """Detect degenerate 4-gram loops or broken word-salad repetition (0.0 = clean, 1.0 = severe)."""
    toks = _WORD_RE.findall((text or "").lower())
    if len(toks) < 20:
        return 0.0
    grams = [tuple(toks[i : i + 4]) for i in range(len(toks) - 3)]
    counts = Counter(grams)
    repeated = sum(c - 1 for c in counts.values() if c > 1)
    return min(1.0, repeated / max(1, len(grams) * 0.15))


def normalized_edit_distance(source_text: str, rewrite_text: str) -> float:
    """Word-level normalized edit fraction in [0, 1] (0 = identical copy, 1 = completely rewritten)."""
    a = _WORD_RE.findall((source_text or "").lower())
    b = _WORD_RE.findall((rewrite_text or "").lower())
    if not a and not b:
        return 0.0
    ratio = SequenceMatcher(None, a, b, autojunk=False).ratio()
    return float(max(0.0, min(1.0, 1.0 - ratio)))


def score_naturalness(
    source_text: str,
    rewrite_text: str,
    lang: str = "en",
    grammar_errors_delta: float | None = None,
) -> dict[str, Any]:
    """Compute deterministic prose naturalness indicators in [0, 1]."""
    src_wc = max(1, word_count(source_text))
    rew_wc = word_count(rewrite_text)

    if rew_wc == 0:
        return {
            "cliche_src_per_1k": round(count_cliches(source_text, lang) * 1000.0 / src_wc, 2),
            "cliche_rew_per_1k": 0.0,
            "cliche_score": 0.0,
            "burstiness_cv": 0.0,
            "burstiness_score": 0.0,
            "repetition_pen": 1.0,
            "fluency_det_score": 0.0,
            "length_ratio": 0.0,
            "edit_distance": 0.0,
            "grammar_delta": grammar_errors_delta,
        }

    c_src = count_cliches(source_text, lang) * 1000.0 / src_wc
    c_rew = count_cliches(rewrite_text, lang) * 1000.0 / rew_wc

    # High score when output has low AI-ism density AND reduces source clichés
    if c_src < 1.0:
        cliche_score = max(0.0, 1.0 - c_rew / 18.0)
    else:
        reduction = max(-0.5, min(1.0, (c_src - c_rew) / max(c_src, 4.0)))
        low_abs = max(0.0, 1.0 - c_rew / 20.0)
        cliche_score = max(0.0, min(1.0, 0.55 * (0.5 + 0.5 * reduction) + 0.45 * low_abs))

    cv = sentence_burstiness_cv(rewrite_text)
    # Target human burstiness band ~0.42..0.72; penalize robotic monotony (<0.20) or chaotic choppy text (>1.1)
    if 0.40 <= cv <= 0.75:
        burst_score = 1.0
    elif cv < 0.40:
        burst_score = max(0.0, cv / 0.40)
    else:
        burst_score = max(0.0, 1.0 - (cv - 0.75) / 0.60)

    rep = repetition_penalty(rewrite_text)
    em_dash_rate = rewrite_text.count("—") * 1000.0 / rew_wc
    em_pen = max(0.0, min(0.25, (em_dash_rate - 6.0) * 0.025))

    gram_score = 1.0
    if grammar_errors_delta is not None:
        # Penalize newly introduced grammar/spelling errors per 100 words
        gram_score = max(0.0, min(1.0, 1.0 - max(0.0, grammar_errors_delta) / 4.0))

    fluency_det = max(0.0, min(1.0, (1.0 - 0.6 * rep - em_pen) * (0.65 * gram_score + 0.35 * burst_score)))

    return {
        "cliche_src_per_1k": round(c_src, 2),
        "cliche_rew_per_1k": round(c_rew, 2),
        "cliche_score": round(float(cliche_score), 4),
        "burstiness_cv": round(float(cv), 4),
        "burstiness_score": round(float(burst_score), 4),
        "repetition_pen": round(float(rep), 4),
        "fluency_det_score": round(float(fluency_det), 4),
        "length_ratio": round(rew_wc / src_wc, 4),
        "edit_distance": round(normalized_edit_distance(source_text, rewrite_text), 4),
        "grammar_delta": round(float(grammar_errors_delta), 4) if grammar_errors_delta is not None else None,
    }
