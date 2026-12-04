"""SHA-256 cached AI detector runner, importer, and Human-Control FPR calibration.

Every detector call is cached in `data_cache/detectors.sqlite` keyed by `(detector, sha256(text))`
so unchanged/no-op outputs or re-runs NEVER pay twice.

All detector scores are normalized to `p_human` in [0, 1] (`1.0 - p_ai`), where higher = judged
more human-written. Binary `pass` is `p_human >= threshold` (default 0.50).
"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx
import numpy as np

from ..io_utils import CACHE_DIR, load_env, read_jsonl, sha256_text, utc_now

COMMERCIAL_DETECTORS = ("gptzero", "originality", "copyleaks", "pangram", "zerogpt")
OPEN_DETECTORS = ("binoculars", "fast_detectgpt", "radar")
ALL_DETECTORS = COMMERCIAL_DETECTORS + OPEN_DETECTORS


class DetectorCache:
    def __init__(self, db_path: Path | None = None) -> None:
        p = db_path or (CACHE_DIR / "detectors.sqlite")
        p.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(p), check_same_thread=False, timeout=60)
        self._db.execute(
            "create table if not exists det ("
            "detector text, text_sha text, p_human real, p_ai real, "
            "label text, raw_json text, fetched_at text, "
            "primary key (detector, text_sha))"
        )
        self._db.commit()

    def get(self, detector: str, text_sha: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._db.execute(
                "select p_human, p_ai, label, raw_json, fetched_at from det where detector=? and text_sha=?",
                (detector, text_sha),
            ).fetchone()
        if not row:
            return None
        return {
            "detector": detector,
            "text_sha": text_sha,
            "p_human": row[0],
            "p_ai": row[1],
            "label": row[2],
            "raw": json.loads(row[3]) if row[3] else None,
            "fetched_at": row[4],
            "cached": True,
        }

    def put(self, detector: str, text_sha: str, p_human: float, label: str = "", raw: Any = None) -> dict[str, Any]:
        p_h = float(max(0.0, min(1.0, p_human)))
        p_a = round(1.0 - p_h, 6)
        ts = utc_now()
        with self._lock:
            self._db.execute(
                "insert or replace into det values (?,?,?,?,?,?,?)",
                (detector, text_sha, round(p_h, 6), p_a, label, json.dumps(raw, ensure_ascii=False), ts),
            )
            self._db.commit()
        return {
            "detector": detector,
            "text_sha": text_sha,
            "p_human": round(p_h, 6),
            "p_ai": p_a,
            "label": label,
            "raw": raw,
            "fetched_at": ts,
            "cached": False,
        }


def _call_gptzero(client: httpx.Client, text: str) -> tuple[float, str, Any]:
    key = os.environ["GPTZERO_API_KEY"]
    r = client.post(
        "https://api.gptzero.me/v2/predict/text",
        headers={"x-api-key": key, "Content-Type": "application/json"},
        json={"document": text, "multilingual": True},
        timeout=60,
    )
    r.raise_for_status()
    j = r.json()
    doc = (j.get("documents") or [{}])[0]
    p_ai = doc.get("completely_generated_prob")
    if p_ai is None:
        probs = doc.get("class_probabilities") or {}
        p_ai = float(probs.get("ai", 0.0)) + 0.5 * float(probs.get("mixed", 0.0))
    return 1.0 - float(p_ai), str(doc.get("predicted_class") or ""), j


def _extract_originality_score(j: dict[str, Any]) -> tuple[float, str]:
    """Extract `(p_human, label)` from Originality.ai v3 (`model-5.0`) or legacy v1/v2 JSON."""
    res = j.get("results") if isinstance(j.get("results"), dict) else j
    ai_obj = res.get("ai") if isinstance(res.get("ai"), dict) else {}
    # Originality.ai v3 `model-5.0` returns `ai_assisted_percent` in [0, 100] + `prediction_label`
    if isinstance(ai_obj.get("ai_assisted_percent"), (int, float)):
        pct = float(ai_obj["ai_assisted_percent"])
        p_a = pct / 100.0
        p_h = max(0.0, min(1.0, 1.0 - p_a))
        lbl = str(ai_obj.get("prediction_label") or ("human" if p_h >= 0.5 else "ai"))
        return p_h, lbl
    # Legacy / alternate models: `confidence` or `score` dict ({original/human, ai})
    for cand in (ai_obj.get("confidence"), ai_obj.get("score"), res.get("score"), j.get("score")):
        if not isinstance(cand, dict) or not cand:
            continue
        low = {str(k).lower(): v for k, v in cand.items() if isinstance(v, (int, float))}
        orig = low.get("original") if "original" in low else low.get("human")
        ai_v = low.get("ai")
        if orig is not None:
            p_h = float(orig) / 100.0 if float(orig) > 1.0 else float(orig)
            lbl = str(ai_obj.get("prediction_label") or ("human" if p_h >= 0.5 else "ai"))
            return max(0.0, min(1.0, p_h)), lbl
        if ai_v is not None:
            p_a = float(ai_v) / 100.0 if float(ai_v) > 1.0 else float(ai_v)
            p_h = 1.0 - p_a
            lbl = str(ai_obj.get("prediction_label") or ("human" if p_h >= 0.5 else "ai"))
            return max(0.0, min(1.0, p_h)), lbl
    raise ValueError(f"Unrecognized Originality.ai response keys: {list(res.keys())} / ai={list(ai_obj.keys())}")


def _call_originality(client: httpx.Client, text: str) -> tuple[float, str, Any]:
    key = os.environ.get("ORIGINALITY_API_KEY") or os.environ["ORIGINALITY_AI_API_KEY"]
    model_ver = os.environ.get("ORIGINALITY_AI_MODEL", "").strip()
    payload: dict[str, Any] = {
        "content": text,
        "check_ai": True,
        "check_plagiarism": False,
        "check_facts": False,
        "check_readability": False,
        "check_grammar": False,
        "storeScan": False,
    }
    if model_ver:
        payload["aiModelVersion"] = model_ver
    r = client.post(
        "https://api.originality.ai/api/v3/scan",
        headers={"X-OAI-API-KEY": key, "Content-Type": "application/json", "Accept": "application/json"},
        json=payload,
        timeout=60,
    )
    r.raise_for_status()
    j = r.json()
    p_human, lbl = _extract_originality_score(j)
    return p_human, lbl, j


def _call_pangram(client: httpx.Client, text: str) -> tuple[float, str, Any]:
    key = os.environ["PANGRAM_API_KEY"]
    r = client.post(
        "https://text.api.pangramlabs.com",
        headers={"x-api-key": key, "Content-Type": "application/json"},
        json={"text": text},
        timeout=60,
    )
    r.raise_for_status()
    j = r.json()
    p_ai = float(j.get("ai_likelihood", j.get("fraction_ai", 0.5)))
    return 1.0 - p_ai, str(j.get("prediction") or ""), j


def _call_zerogpt(client: httpx.Client, text: str) -> tuple[float, str, Any]:
    key = os.environ["ZEROGPT_API_KEY"]
    r = client.post(
        "https://api.zerogpt.com/api/detect/detectText",
        headers={"ApiKey": key, "Content-Type": "application/json"},
        json={"input_text": text},
        timeout=60,
    )
    r.raise_for_status()
    j = r.json()
    data = j.get("data") or j
    pct_ai = float(data.get("fakePercentage", 50.0))
    return max(0.0, min(1.0, 1.0 - pct_ai / 100.0)), str(data.get("feedback") or ""), j


_API_CALLERS = {
    "gptzero": _call_gptzero,
    "originality": _call_originality,
    "pangram": _call_pangram,
    "zerogpt": _call_zerogpt,
}


def run_commercial_detectors(
    items: list[dict[str, Any]],
    detectors: list[str],
    workers: int = 6,
    cache: DetectorCache | None = None,
) -> list[dict[str, Any]]:
    """Run selected commercial detector APIs over `items=[{doc_id, tool_id, text}]` with caching."""
    load_env()
    cache = cache or DetectorCache()
    results: list[dict[str, Any]] = []
    client = httpx.Client(timeout=60)

    def one(det_name: str, item: dict[str, Any]) -> dict[str, Any]:
        text = (item.get("text") or "").strip()
        if not text:
            return {"doc_id": item["doc_id"], "tool_id": item["tool_id"], "detector": det_name, "p_human": None, "error": "empty_text"}
        h = sha256_text(text)
        hit = cache.get(det_name, h)
        if hit is not None:
            return {
                "doc_id": item["doc_id"],
                "tool_id": item["tool_id"],
                "detector": det_name,
                "p_human": hit["p_human"],
                "p_ai": hit["p_ai"],
                "label": hit["label"],
                "cached": True,
                "error": "",
            }
        caller = _API_CALLERS.get(det_name)
        if caller is None:
            return {
                "doc_id": item["doc_id"],
                "tool_id": item["tool_id"],
                "detector": det_name,
                "p_human": None,
                "error": f"unsupported_api:{det_name} (use import-detectors for external JSONL)",
            }
        last_err = ""
        for attempt in range(3):
            try:
                p_h, lbl, raw = caller(client, text)
                saved = cache.put(det_name, h, p_h, lbl, raw)
                return {
                    "doc_id": item["doc_id"],
                    "tool_id": item["tool_id"],
                    "detector": det_name,
                    "p_human": saved["p_human"],
                    "p_ai": saved["p_ai"],
                    "label": saved["label"],
                    "cached": False,
                    "error": "",
                }
            except (ValueError, httpx.ConnectError) as e:
                last_err = f"{type(e).__name__}: {e}"
                break
            except Exception as e:  # noqa: BLE001
                last_err = f"{type(e).__name__}: {e}"
                time.sleep(1.5 * (attempt + 1))
        return {"doc_id": item["doc_id"], "tool_id": item["tool_id"], "detector": det_name, "p_human": None, "error": last_err}

    jobs = [(d, it) for d in detectors for it in items]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(one, d, it) for d, it in jobs]
        for fut in futs:
            results.append(fut.result())
    client.close()
    return results


def load_detector_matrix(path: Path) -> dict[tuple[str, str], dict[str, float]]:
    """Load `detectors.jsonl` into `{(tool_id, doc_id): {detector: p_human}}`.

    Accepts either `p_human` directly or `p_ai` (auto-converted as `1 - p_ai`).
    """
    mat: dict[tuple[str, str], dict[str, float]] = {}
    for row in read_jsonl(path):
        tid = row.get("tool_id")
        did = row.get("doc_id")
        det = (row.get("detector") or "").lower().strip()
        if not (tid and did and det):
            continue
        p_h = row.get("p_human")
        if p_h is None and row.get("p_ai") is not None:
            p_h = 1.0 - float(row["p_ai"])
        if p_h is None:
            continue
        mat.setdefault((tid, did), {})[det] = float(max(0.0, min(1.0, float(p_h))))
    return mat


def calibrate_human_fpr(
    det_matrix: dict[tuple[str, str], dict[str, float]],
    human_doc_ids: set[str],
    threshold: float = 0.50,
    max_fpr: float = 0.15,
) -> dict[str, dict[str, Any]]:
    """Compute each detector's false-positive rate on genuine unmodified Human Control texts.

    Detectors with `fpr > max_fpr` (when `n_human >= 10`) are flagged `included=False` for the
    calibrated panel so noisy detectors that falsely flag real human prose cannot distort rankings.
    """
    by_det: dict[str, list[float]] = {}
    for (tid, did), dmap in det_matrix.items():
        if tid == "human_control" or did in human_doc_ids:
            if tid != "human_control" and ("human_control", did) in det_matrix:
                continue
            for det, p_h in dmap.items():
                by_det.setdefault(det, []).append(p_h)

    report: dict[str, dict[str, Any]] = {}
    for det, vals in sorted(by_det.items()):
        arr = np.asarray(vals, float)
        fp = int(np.sum(arr < threshold))
        fpr = float(fp / len(arr)) if len(arr) else 0.0
        included = (fpr <= max_fpr) if len(arr) >= 10 else True
        report[det] = {
            "n_human": len(arr),
            "false_positives": fp,
            "human_fpr": round(fpr, 4),
            "mean_p_human_on_human": round(float(arr.mean()), 4),
            "threshold": threshold,
            "included_in_panel": included,
        }
    return report
