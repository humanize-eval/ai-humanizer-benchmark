"""Bidirectional multilingual NLI fidelity (`mDeBERTa-v3-xnli`) + `bge-m3` embedding similarity.

Supports two execution backends:
  - `ml` (production publication mode): Loads `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`
    for bidirectional entailment/contradiction and `BAAI/bge-m3` for multilingual dense cosine similarity.
  - `lite` (offline dev/CI mode): Fast lexical content-word + character n-gram cosine approximation
    so unit tests and local dry-runs execute without PyTorch/GPU downloads.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

DEFAULT_NLI_MODEL = "MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7"
DEFAULT_EMB_MODEL = "BAAI/bge-m3"

_WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]{2,}")


def _cosine_counter(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    dot = sum(a[k] * b[k] for k in common)
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def _lite_fidelity(source_text: str, rewrite_text: str) -> dict[str, Any]:
    """Deterministic offline proxy (clearly tagged `fidelity_mode='lite'`)."""
    src = (source_text or "").lower()
    rew = (rewrite_text or "").lower()
    if not src.strip() or not rew.strip():
        return {
            "nli_fwd": 0.0,
            "nli_bwd": 0.0,
            "nli_contradict": 1.0,
            "nli_score": 0.0,
            "bge_m3_cos": 0.0,
            "fidelity_mode": "lite",
        }
    sw = Counter(_WORD_RE.findall(src))
    rw = Counter(_WORD_RE.findall(rew))
    sc = Counter(src[i : i + 4] for i in range(max(0, len(src) - 3)))
    rc = Counter(rew[i : i + 4] for i in range(max(0, len(rew) - 3)))

    word_cos = _cosine_counter(sw, rw)
    char_cos = _cosine_counter(sc, rc)
    # Directional content coverage proxies
    fwd = sum(min(sw[k], rw[k]) for k in rw) / max(1, sum(rw.values()))
    bwd = sum(min(sw[k], rw[k]) for k in sw) / max(1, sum(sw.values()))
    # Rescale smoothly so legitimate paraphrases (different words, same topic) score realistically
    nli_fwd = min(1.0, 0.35 + 0.65 * (0.5 * fwd + 0.5 * char_cos))
    nli_bwd = min(1.0, 0.35 + 0.65 * (0.5 * bwd + 0.5 * char_cos))
    harm = (2 * nli_fwd * nli_bwd / (nli_fwd + nli_bwd)) if (nli_fwd + nli_bwd) > 0 else 0.0
    cos = min(1.0, 0.55 * word_cos + 0.45 * char_cos)
    return {
        "nli_fwd": round(float(nli_fwd), 4),
        "nli_bwd": round(float(nli_bwd), 4),
        "nli_contradict": 0.0,
        "nli_score": round(float(harm), 4),
        "bge_m3_cos": round(float(cos), 4),
        "fidelity_mode": "lite",
    }


class SemanticFidelityScorer:
    """Lazy-loading bidirectional mDeBERTa-v3 NLI + BGE-M3 scorer."""

    def __init__(
        self,
        mode: str = "auto",
        nli_model: str = DEFAULT_NLI_MODEL,
        emb_model: str = DEFAULT_EMB_MODEL,
        device: str | None = None,
    ) -> None:
        self.nli_model_name = nli_model
        self.emb_model_name = emb_model
        self.device = device
        self.mode = mode
        self._nli_tok = None
        self._nli_mdl = None
        self._emb_mdl = None
        self._id_entail = 0
        self._id_contra = 2

        if mode == "auto":
            try:
                import torch  # noqa: F401
                import transformers  # noqa: F401
                from sentence_transformers import SentenceTransformer  # noqa: F401

                self.mode = "ml"
            except ImportError:
                self.mode = "lite"

    def _ensure_loaded(self) -> None:
        if self.mode != "ml" or self._nli_mdl is not None:
            return
        import torch
        from sentence_transformers import SentenceTransformer
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        dev = self.device or ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
        self.device = dev
        self._nli_tok = AutoTokenizer.from_pretrained(self.nli_model_name)
        self._nli_mdl = AutoModelForSequenceClassification.from_pretrained(self.nli_model_name).to(dev)
        self._nli_mdl.eval()
        id2label = {int(k): v.lower() for k, v in self._nli_mdl.config.id2label.items()}
        for idx, lbl in id2label.items():
            if "entail" in lbl:
                self._id_entail = idx
            elif "contra" in lbl:
                self._id_contra = idx
        self._emb_mdl = SentenceTransformer(self.emb_model_name, device=dev)

    def _nli_pair(self, premise: str, hypothesis: str) -> tuple[float, float]:
        import torch

        assert self._nli_tok is not None and self._nli_mdl is not None
        enc = self._nli_tok(
            [premise],
            [hypothesis],
            truncation=True,
            max_length=512,
            padding=True,
            return_tensors="pt",
        ).to(self.device)
        with torch.no_grad():
            probs = torch.softmax(self._nli_mdl(**enc).logits, dim=-1).squeeze(0).tolist()
        return float(probs[self._id_entail]), float(probs[self._id_contra])

    def score_batch(self, pairs: list[tuple[str, str]]) -> list[dict[str, Any]]:
        if self.mode == "lite":
            return [_lite_fidelity(s, r) for s, r in pairs]

        self._ensure_loaded()
        assert self._emb_mdl is not None
        srcs = [p[0] or "" for p in pairs]
        rews = [p[1] or "" for p in pairs]
        e_src = self._emb_mdl.encode(srcs, normalize_embeddings=True, show_progress_bar=False)
        e_rew = self._emb_mdl.encode(rews, normalize_embeddings=True, show_progress_bar=False)

        out: list[dict[str, Any]] = []
        for (src, rew), vs, vr in zip(pairs, e_src, e_rew):
            if not src.strip() or not rew.strip():
                out.append({
                    "nli_fwd": 0.0, "nli_bwd": 0.0, "nli_contradict": 1.0,
                    "nli_score": 0.0, "bge_m3_cos": 0.0, "fidelity_mode": "ml",
                })
                continue
            # Split long documents by paragraph pairs if needed; fall back to full 512-tok passage
            ef, cf = self._nli_pair(src, rew)
            eb, cb = self._nli_pair(rew, src)
            harm = (2 * ef * eb / (ef + eb)) if (ef + eb) > 0 else 0.0
            contra = max(cf, cb)
            nli_score = max(0.0, harm - 0.5 * contra)
            cos = float(max(0.0, min(1.0, float((vs * vr).sum()))))
            out.append({
                "nli_fwd": round(ef, 4),
                "nli_bwd": round(eb, 4),
                "nli_contradict": round(contra, 4),
                "nli_score": round(nli_score, 4),
                "bge_m3_cos": round(cos, 4),
                "fidelity_mode": "ml",
            })
        return out
