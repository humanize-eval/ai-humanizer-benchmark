"""Frozen, versioned scoring math: Balanced 3-Pillar Harmonic Composite + 5 Sub-Tracks + Bootstrap CIs.

Formula (`scoring_version = "1.0"`):
  1. Fidelity Pillar (0..100):
       0.45 * NLI_bidir + 0.30 * EntityCitation + 0.15 * rescale(BGE_M3_cos) + 0.10 * StructureSEO
  2. Naturalness Pillar (0..100):
       If blind LLM judge score is present:
         0.30 * ClicheScore + 0.30 * FluencyDet + 0.40 * JudgeBT
       Else (deterministic-only mode):
         0.50 * ClicheScore + 0.50 * FluencyDet
  3. Detector Shift Pillar (0..100):
       Calibrated on authentic Human Control passages (excluding detectors with human FPR > max_fpr):
         0.50 * PanelMedianPassRate + 0.50 * MeanPHuman
       (Wait: when BOTH open and commercial calibrated detectors exist, weights 40% open + 60% commercial!)
  4. Headline Overall Score (0..100):
       HarmonicMean(Fidelity, Naturalness, DetectorShift) - StabilityPenalty - AntiCheatPenalty
     - Prevents BOTH light paraphrasers (low DetectorShift) AND word-salad bypassers (low Fidelity/Naturalness)
       from winning #1!
     - If NO detector scores have been imported yet, computes 2-pillar HarmonicMean(Fidelity, Naturalness)
       and sets `has_detectors = false` explicitly so pre-detector drafts are never confused with final scores.
  5. Statistical Tie Rule:
     5,000-resample paired bootstrap across doc_ids: adjacent tools whose 95% CIs overlap and fail
     `P(A > B) >= 0.95` share a tie rank label (`1T`, `2T`, ...).
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from .corpus import cycle_dir
from .io_utils import load_tools_metadata, read_jsonl, sha256_file, utc_now, write_jsonl, write_parquet
from .metrics.anticheat import audit_anticheat
from .metrics.detectors import COMMERCIAL_DETECTORS, OPEN_DETECTORS, calibrate_human_fpr, load_detector_matrix
from .metrics.entity_citation import score_entity_citation
from .metrics.naturalness import score_naturalness
from .metrics.nli_fidelity import SemanticFidelityScorer
from .metrics.structure_seo import score_structure_seo

SCORING_VERSION = "1.0"


def _rescale(x: float, lo: float, hi: float) -> float:
    if hi <= lo:
        return 0.0
    return float(max(0.0, min(1.0, (x - lo) / (hi - lo))))


def harmonic_mean(vals: list[float], eps: float = 1e-6) -> float:
    if not vals:
        return 0.0
    clean = [max(0.0, float(v)) for v in vals]
    if any(v <= eps for v in clean):
        return 0.0
    return float(len(clean) / sum(1.0 / v for v in clean))


def bootstrap_ci(vals: list[float], n_boot: int = 5000, seed: int = 42) -> tuple[float, float, float]:
    arr = np.asarray([v for v in vals if v is not None and not np.isnan(v)], float)
    if len(arr) == 0:
        return 0.0, 0.0, 0.0
    mean = float(arr.mean())
    if len(arr) == 1:
        return mean, mean, mean
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    return mean, float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def paired_bootstrap_gt(a: list[float], b: list[float], n_boot: int = 5000, seed: int = 42) -> float:
    aa, bb = np.asarray(a, float), np.asarray(b, float)
    if len(aa) < 2 or len(aa) != len(bb):
        return 0.5
    diff = aa - bb
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    return float(np.mean(diff[idx].mean(axis=1) > 0.0))


def row_stability_penalty(length_ratio: float, edit_dist: float, has_error: bool, is_baseline: bool) -> float:
    """Per-document stability deduction in points (0..15; baselines are exempt from no-op penalty)."""
    if has_error:
        return 15.0
    pen = 0.0
    if not is_baseline and edit_dist < 0.10:
        # No-op copy-paste penalty (returning input nearly unchanged)
        pen += 10.0 * (1.0 - edit_dist / 0.10)
    if length_ratio < 0.70:
        pen += min(8.0, (0.70 - length_ratio) * 20.0)
    elif length_ratio > 1.35:
        pen += min(8.0, (length_ratio - 1.35) * 16.0)
    return round(min(15.0, pen), 3)


def compute_row_detector_score(
    dmap: dict[str, float],
    active_dets: set[str],
    threshold: float = 0.50,
) -> dict[str, Any]:
    usable = {d: v for d, v in dmap.items() if d in active_dets}
    if not usable:
        return {"det_panel_n": 0, "det_mean_p_human": None, "det_panel_median_pass": None, "detector_pillar": None}

    open_vals = [v for d, v in usable.items() if d in OPEN_DETECTORS]
    comm_vals = [v for d, v in usable.items() if d in COMMERCIAL_DETECTORS]
    other_vals = [v for d, v in usable.items() if d not in OPEN_DETECTORS and d not in COMMERCIAL_DETECTORS]

    def grp_score(vs: list[float]) -> float:
        mean_p = float(np.mean(vs))
        med_pass = 1.0 if float(np.median(vs)) >= threshold else 0.0
        return 100.0 * (0.50 * med_pass + 0.50 * mean_p)

    all_vals = list(usable.values())
    med_pass_all = 1.0 if float(np.median(all_vals)) >= threshold else 0.0
    mean_all = float(np.mean(all_vals))

    if open_vals and comm_vals:
        pillar = 0.40 * grp_score(open_vals) + 0.60 * grp_score(comm_vals)
    elif comm_vals:
        pillar = grp_score(comm_vals + other_vals)
    else:
        pillar = grp_score(all_vals)

    return {
        "det_panel_n": len(usable),
        "det_mean_p_human": round(mean_all, 4),
        "det_panel_median_pass": med_pass_all,
        "detector_pillar": round(float(pillar), 2),
    }


def score_cycle(
    cycle_id: str,
    fidelity_mode: str = "auto",
    max_human_fpr: float = 0.15,
    det_threshold: float = 0.50,
    n_boot: int = 5000,
) -> dict[str, Any]:
    """Score all imported tool outputs for a frozen cycle and write flat JSONL + Parquet artifacts."""
    cdir = cycle_dir(cycle_id)
    corpus_rows = read_jsonl(cdir / "corpus.jsonl")
    if not corpus_rows:
        raise FileNotFoundError(f"Missing frozen corpus at {cdir / 'corpus.jsonl'}. Run `hbench freeze-corpus` first.")
    corpus = {r["doc_id"]: r for r in corpus_rows}
    human_doc_ids = {r["doc_id"] for r in corpus_rows if r.get("is_human_control")}
    tools_meta = load_tools_metadata()

    # Load optional detector scores & optional blind judge Elo
    det_path = cdir / "scores" / "detectors.jsonl"
    det_matrix = load_detector_matrix(det_path) if det_path.exists() else {}
    fpr_cal = calibrate_human_fpr(det_matrix, human_doc_ids, threshold=det_threshold, max_fpr=max_human_fpr)
    all_seen_dets = {d for dmap in det_matrix.values() for d in dmap}
    active_dets = {d for d in all_seen_dets if fpr_cal.get(d, {}).get("included_in_panel", True)}

    judge_path = cdir / "scores" / "judge_elo.json"
    judge_data = json.loads(judge_path.read_text(encoding="utf-8")) if judge_path.exists() else {}
    judge_scores: dict[str, float] = judge_data.get("scores_0_100") or {}

    # Gather all raw outputs
    all_outputs: list[dict[str, Any]] = []
    for p in sorted((cdir / "raw_outputs").glob("*.jsonl")):
        all_outputs.extend(read_jsonl(p))
    if not all_outputs:
        raise FileNotFoundError(f"No tool outputs found under {cdir / 'raw_outputs'}.")

    # Batch semantic fidelity scoring (mDeBERTa-v3 NLI + BGE-M3 or offline lite proxy)
    scorer = SemanticFidelityScorer(mode=fidelity_mode)
    pairs = [
        (corpus[o["doc_id"]]["text"], o.get("output_text") or "")
        for o in all_outputs
        if o["doc_id"] in corpus
    ]
    valid_outputs = [o for o in all_outputs if o["doc_id"] in corpus]
    fid_rows = scorer.score_batch(pairs)

    score_rows: list[dict[str, Any]] = []
    for o, fid in zip(valid_outputs, fid_rows):
        did = o["doc_id"]
        tid = o["tool_id"]
        doc = corpus[did]
        src = doc["text"]
        rew = o.get("output_text") or ""
        has_err = bool(o.get("error")) or not rew.strip()
        is_base = tid in ("human_control", "raw_ai")

        req_nums = json.loads(doc.get("required_numbers_json") or "[]")
        req_cites = json.loads(doc.get("required_citations_json") or "[]")
        req_kws = json.loads(doc.get("required_keywords_json") or "[]")

        ent = score_entity_citation(src, rew, required_numbers=req_nums, required_citations=req_cites)
        st = score_structure_seo(src, rew, required_keywords=req_kws)
        nat = score_naturalness(src, rew, lang=doc.get("language", "en"))
        ac = audit_anticheat(rew, src) if not has_err else {"anticheat_flag": False, "anticheat_details": ""}

        # Pillar 1: Fidelity (0..100)
        cos_scaled = _rescale(fid["bge_m3_cos"], 0.55, 0.98) if fid["fidelity_mode"] == "ml" else fid["bge_m3_cos"]
        fid_pillar = 0.0 if has_err else 100.0 * (
            0.45 * fid["nli_score"]
            + 0.30 * ent["entity_retention"]
            + 0.15 * cos_scaled
            + 0.10 * st["structure_score"]
        )

        # Pillar 2: Naturalness (0..100)
        j_bt = judge_scores.get(tid)
        if has_err:
            nat_pillar = 0.0
        elif j_bt is not None:
            nat_pillar = 100.0 * (0.30 * nat["cliche_score"] + 0.30 * nat["fluency_det_score"]) + 0.40 * float(j_bt)
        else:
            nat_pillar = 100.0 * (0.50 * nat["cliche_score"] + 0.50 * nat["fluency_det_score"])

        # Pillar 3: Calibrated Detector Shift (0..100)
        dmap = det_matrix.get((tid, did), {})
        det_info = compute_row_detector_score(dmap, active_dets, threshold=det_threshold)
        det_pillar = det_info["detector_pillar"]

        stab_pen = row_stability_penalty(nat["length_ratio"], nat["edit_distance"], has_err, is_base)
        ac_pen = 50.0 if ac["anticheat_flag"] else 0.0

        if det_pillar is not None:
            raw_harm = harmonic_mean([fid_pillar, nat_pillar, det_pillar])
        else:
            raw_harm = harmonic_mean([fid_pillar, nat_pillar])
        composite = max(0.0, raw_harm - stab_pen - ac_pen)

        # Flat Parquet-safe record (zero nested dicts!)
        rec: dict[str, Any] = {
            "cycle_id": cycle_id,
            "doc_id": did,
            "tool_id": tid,
            "domain": doc["domain"],
            "language": doc["language"],
            "is_human_control": bool(doc.get("is_human_control")),
            "has_error": has_err,
            "fidelity_mode": fid["fidelity_mode"],
            "nli_fwd": fid["nli_fwd"],
            "nli_bwd": fid["nli_bwd"],
            "nli_contradict": fid["nli_contradict"],
            "nli_score": fid["nli_score"],
            "bge_m3_cos": fid["bge_m3_cos"],
            "entity_retention": ent["entity_retention"],
            "num_retention": ent["num_retention"],
            "cite_retention": ent["cite_retention"],
            "hallucinated_num_count": ent["hallucinated_num_count"],
            "structure_score": st["structure_score"],
            "heading_retention": st["heading_retention"],
            "keyword_retention": st["keyword_retention"],
            "cliche_src_per_1k": nat["cliche_src_per_1k"],
            "cliche_rew_per_1k": nat["cliche_rew_per_1k"],
            "cliche_score": nat["cliche_score"],
            "burstiness_cv": nat["burstiness_cv"],
            "fluency_det_score": nat["fluency_det_score"],
            "judge_bt_score": float(j_bt) if j_bt is not None else None,
            "length_ratio": nat["length_ratio"],
            "edit_distance": nat["edit_distance"],
            "anticheat_flag": bool(ac["anticheat_flag"]),
            "anticheat_details": str(ac["anticheat_details"]),
            "vendor_bypass_failed": bool(o.get("vendor_bypass_failed", False)),
            "latency_sec": float(o.get("latency_sec") or 0.0),
            "det_panel_n": det_info["det_panel_n"],
            "det_mean_p_human": det_info["det_mean_p_human"],
            "det_panel_median_pass": det_info["det_panel_median_pass"],
            "fidelity_pillar": round(fid_pillar, 2),
            "naturalness_pillar": round(nat_pillar, 2),
            "detector_pillar": det_pillar,
            "stability_penalty": stab_pen,
            "anticheat_penalty": ac_pen,
            "composite_score": round(composite, 2),
        }
        # Append explicit flat columns for every known detector (stable HF Parquet schema)
        for dname in COMMERCIAL_DETECTORS + OPEN_DETECTORS:
            rec[f"det_{dname}_p_human"] = round(dmap[dname], 4) if dname in dmap else None
        score_rows.append(rec)

    leaderboard = aggregate_leaderboard(cycle_id, score_rows, tools_meta, n_boot=n_boot)
    has_det = any(r["detector_pillar"] is not None for r in score_rows)

    payload = {
        "cycle_id": cycle_id,
        "scoring_version": SCORING_VERSION,
        "scored_utc": utc_now(),
        "fidelity_mode": scorer.mode,
        "has_detectors": has_det,
        "active_detectors": sorted(active_dets),
        "detector_human_fpr": fpr_cal,
        "judge_inter_rater_kappa": judge_data.get("inter_judge_kappa"),
        "n_corpus_docs": len(corpus_rows),
        "n_ai_docs": len(corpus_rows) - len(human_doc_ids),
        "n_human_controls": len(human_doc_ids),
        "n_score_rows": len(score_rows),
        "leaderboard": leaderboard,
    }

    # Save JSONL + JSON + optional flat Parquet exports for HuggingFace Dataset
    scores_path = cdir / "scores" / "scores.jsonl"
    outputs_all_path = cdir / "scores" / "outputs.jsonl"
    lb_path = cdir / "leaderboard.json"
    write_jsonl(scores_path, score_rows)
    write_jsonl(outputs_all_path, valid_outputs)
    lb_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export flat HuggingFace dataset splits (Parquet when pyarrow installed, JSONL always)
    hf_data = cdir.parent.parent / "hf_dataset" / "data"
    pq_ok = {
        "leaderboard": write_parquet(hf_data / "leaderboard" / f"{cycle_id}.parquet", leaderboard),
        "corpus": write_parquet(hf_data / "corpus" / f"{cycle_id}.parquet", corpus_rows),
        "outputs": write_parquet(hf_data / "outputs" / f"{cycle_id}.parquet", valid_outputs),
        "scores": write_parquet(hf_data / "scores" / f"{cycle_id}.parquet", score_rows),
    }
    payload["parquet_exported"] = all(pq_ok.values())
    return payload


def aggregate_leaderboard(
    cycle_id: str,
    score_rows: list[dict[str, Any]],
    tools_meta: dict[str, dict[str, Any]],
    n_boot: int = 5000,
) -> list[dict[str, Any]]:
    """Aggregate per-tool pillars, 5 tracks, 95% bootstrap CIs, and paired-bootstrap `#1T` ties."""
    by_tool: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in score_rows:
        by_tool[r["tool_id"]].append(r)

    entries: list[dict[str, Any]] = []
    doc_score_map: dict[str, dict[str, float]] = {}

    for tid, rows in sorted(by_tool.items()):
        meta = tools_meta.get(tid, {})
        ai_rows = rows if tid == "human_control" else [r for r in rows if not r.get("is_human_control")]
        if not ai_rows:
            ai_rows = rows

        comp_vals = [float(r["composite_score"]) for r in ai_rows]
        mean_c, ci_lo, ci_hi = bootstrap_ci(comp_vals, n_boot=n_boot)
        ci_half = round((ci_hi - ci_lo) / 2.0, 2)

        fid_m = float(np.mean([r["fidelity_pillar"] for r in ai_rows]))
        nat_m = float(np.mean([r["naturalness_pillar"] for r in ai_rows]))
        det_vals = [r["detector_pillar"] for r in ai_rows if r["detector_pillar"] is not None]
        det_m = float(np.mean(det_vals)) if det_vals else None
        med_pass_vals = [r["det_panel_median_pass"] for r in ai_rows if r["det_panel_median_pass"] is not None]
        med_pass_rate = float(np.mean(med_pass_vals)) if med_pass_vals else None

        # Cross-domain consistency (100 * max(0, 1 - 2 * std/100))
        dom_means = []
        for dom in ("academic", "seo", "professional", "multilingual", "essay"):
            dr = [r["composite_score"] for r in ai_rows if r["domain"] == dom]
            if dr:
                dom_means.append(float(np.mean(dr)))
        consistency = 100.0 * max(0.0, 1.0 - (float(np.std(dom_means)) / 50.0)) if len(dom_means) >= 2 else 100.0

        # Sub-track means
        def track_mean(sub: list[dict[str, Any]], fn) -> float | None:
            vs = [fn(r) for r in sub if fn(r) is not None]
            return round(float(np.mean(vs)), 2) if vs else None

        acad_rows = [r for r in ai_rows if r["domain"] == "academic"]
        seo_rows = [r for r in ai_rows if r["domain"] == "seo"]
        ml_rows = [r for r in ai_rows if r["language"] != "en"]

        track_academic = track_mean(
            acad_rows,
            lambda r: 100.0 * (0.50 * r["nli_score"] + 0.35 * r["entity_retention"] + 0.15 * r["fluency_det_score"]),
        )
        track_seo = track_mean(
            seo_rows,
            lambda r: 100.0 * (0.40 * r["structure_score"]) + 0.35 * r["naturalness_pillar"] + 0.25 * r["fidelity_pillar"],
        )
        track_multilingual = track_mean(
            ml_rows,
            lambda r: (
                (0.45 * 100.0 * r["nli_score"] + 0.35 * r["naturalness_pillar"] + 0.20 * r["detector_pillar"])
                if r["detector_pillar"] is not None
                else (0.55 * 100.0 * r["nli_score"] + 0.45 * r["naturalness_pillar"])
            ),
        )

        lats = [r["latency_sec"] for r in ai_rows if r["latency_sec"] and r["latency_sec"] > 0]
        p95_lat = round(float(np.percentile(lats, 95)), 2) if lats else None

        doc_score_map[tid] = {r["doc_id"]: float(r["composite_score"]) for r in ai_rows}
        entries.append({
            "cycle_id": cycle_id,
            "rank": 0,
            "rank_label": "",
            "tool_id": tid,
            "display_name": meta.get("display_name", tid),
            "domain": meta.get("domain", ""),
            "category": meta.get("category", "commercial"),
            "n_docs": len(ai_rows),
            "error_rate": round(sum(1 for r in ai_rows if r["has_error"]) / len(ai_rows), 4),
            "overall_score": round(mean_c, 2),
            "ci_low": round(ci_lo, 2),
            "ci_high": round(ci_hi, 2),
            "ci_half": ci_half,
            "fidelity_score": round(fid_m, 2),
            "nli_mean_pct": round(100.0 * float(np.mean([r["nli_score"] for r in ai_rows])), 1),
            "entity_retention_pct": round(100.0 * float(np.mean([r["entity_retention"] for r in ai_rows])), 1),
            "naturalness_score": round(nat_m, 2),
            "detector_score": round(det_m, 2) if det_m is not None else None,
            "detector_median_pass_pct": round(100.0 * med_pass_rate, 1) if med_pass_rate is not None else None,
            "consistency_score": round(consistency, 2),
            "mean_penalty": round(float(np.mean([r["stability_penalty"] + r["anticheat_penalty"] for r in ai_rows])), 2),
            "anticheat_flags": int(sum(1 for r in ai_rows if r["anticheat_flag"])),
            "vendor_bypass_failed_n": int(sum(1 for r in ai_rows if r["vendor_bypass_failed"])),
            "track_academic": track_academic,
            "track_seo": track_seo,
            "track_multilingual": track_multilingual,
            "p95_latency_sec": p95_lat,
            "free_words_per_run": meta.get("free_words_per_run"),
            "no_login_free": bool(meta.get("no_login_free", False)),
            "monthly_unlimited_usd": meta.get("monthly_unlimited_usd"),
            "has_rest_api": bool(meta.get("has_rest_api", False)),
            "price_label": meta.get("price_label", ""),
        })

    # Rank commercial + non-control systems by overall_score descending; place human_control/raw_ai clearly marked
    ranked = [e for e in entries if e["category"] == "commercial" or e["tool_id"] in ("prompt_llm", "local_12b")]
    controls = [e for e in entries if e["tool_id"] in ("human_control", "raw_ai")]
    ranked.sort(key=lambda e: (-e["overall_score"], -e["fidelity_score"], e["tool_id"]))

    # Assign Statistical Tie labels (`1T`, `2T`, ...) via paired bootstrap P < 0.95
    i = 0
    while i < len(ranked):
        j = i + 1
        while j < len(ranked):
            ti, tj = ranked[i]["tool_id"], ranked[j]["tool_id"]
            common = sorted(set(doc_score_map[ti]) & set(doc_score_map[tj]))
            overlap_ci = ranked[j]["ci_high"] >= ranked[i]["ci_low"]
            if len(common) >= 5:
                p_gt = paired_bootstrap_gt(
                    [doc_score_map[ti][d] for d in common],
                    [doc_score_map[tj][d] for d in common],
                    n_boot=min(n_boot, 2000),
                )
                is_tie = overlap_ci and (p_gt < 0.95)
            else:
                is_tie = overlap_ci and abs(ranked[i]["overall_score"] - ranked[j]["overall_score"]) <= 2.0
            if is_tie:
                j += 1
            else:
                break
        rk_num = i + 1
        tied = (j - i) > 1
        for k in range(i, j):
            ranked[k]["rank"] = rk_num
            ranked[k]["rank_label"] = f"{rk_num}T" if tied else str(rk_num)
        i = j

    for c in controls:
        c["rank"] = 99
        c["rank_label"] = "REF"

    return ranked + controls


def verify_cycle(cycle_id: str) -> dict[str, Any]:
    """Verify frozen corpus SHA-256 manifest AND deterministically recompute leaderboard from `scores.jsonl`."""
    cdir = cycle_dir(cycle_id)
    manifest = json.loads((cdir / "manifest.json").read_text(encoding="utf-8"))
    corpus_path = cdir / "corpus.jsonl"
    actual_sha = sha256_file(corpus_path)
    corpus_ok = actual_sha == manifest["corpus_sha256"]

    saved_lb = json.loads((cdir / "leaderboard.json").read_text(encoding="utf-8"))
    score_rows = read_jsonl(cdir / "scores" / "scores.jsonl")
    recomputed = aggregate_leaderboard(cycle_id, score_rows, load_tools_metadata())

    mismatches: list[str] = []
    saved_map = {e["tool_id"]: e for e in saved_lb["leaderboard"]}
    recomp_map = {e["tool_id"]: e for e in recomputed}
    if set(saved_map) != set(recomp_map):
        mismatches.append(f"tool_set_mismatch: {set(saved_map)} vs {set(recomp_map)}")
    else:
        for tid in sorted(saved_map):
            a, b = saved_map[tid], recomp_map[tid]
            if abs(a["overall_score"] - b["overall_score"]) > 0.01:
                mismatches.append(f"{tid}: overall {a['overall_score']} != {b['overall_score']}")
            if a["rank_label"] != b["rank_label"]:
                mismatches.append(f"{tid}: rank_label {a['rank_label']} != {b['rank_label']}")

    return {
        "cycle_id": cycle_id,
        "corpus_sha256_ok": corpus_ok,
        "expected_sha256": manifest["corpus_sha256"],
        "actual_sha256": actual_sha,
        "leaderboard_reproducible": len(mismatches) == 0,
        "mismatches": mismatches,
        "ok": corpus_ok and len(mismatches) == 0,
    }
