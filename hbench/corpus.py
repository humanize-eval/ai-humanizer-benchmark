"""Human-Curated Frozen Corpus management (no random commit-reveal lock-in).

Workflow:
  1. `init-cycle --cycle 2026-12`         -> creates cycle folder + starter template docs.
  2. `generate-drafts --cycle 2026-12`    -> drafts candidate AI passages via OpenRouter (4 LLMs x 5 domains)
                                             marked `status="draft"` for editorial review.
  3. Human review / curation              -> edit `drafts/candidates.jsonl` (or `.csv`), add authentic
                                             human controls (`is_human_control=true`), set `status="approved"`
                                             or `"rejected"`.
  4. `curate-qa --cycle 2026-12`          -> runs deterministic QA checks (word range, citations, headings,
                                             exact/near duplicates) and reports any issues.
  5. `freeze-corpus --cycle 2026-12`      -> freezes all approved docs into `corpus.jsonl`, writes
                                             SHA-256 `manifest.json`, and exports EC2 runner batches
                                             (`ec2_batch_all.jsonl`, `ec2_batch_en.jsonl`, `ec2_batch_non_en.jsonl`).
"""
from __future__ import annotations

import csv
import json
import os
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx

from .io_utils import CYCLES_DIR, load_env, read_jsonl, sha256_file, sha256_text, utc_now, word_count
from .metrics.entity_citation import _extract_citations, _extract_numbers
from .metrics.structure_seo import _HEADING_RE

DOMAINS = ("academic", "seo", "professional", "multilingual", "essay")
LANGUAGES = ("en", "es", "pt", "de", "fr")

DEFAULT_GENERATORS = [
    ("gpt", "openai/gpt-5.6-terra"),
    ("claude", "anthropic/claude-sonnet-4.5"),
    ("gemini", "google/gemini-2.5-flash"),
    ("llama", "meta-llama/llama-3.3-70b-instruct"),
]

# Balanced topic seeds per domain (expand or edit freely before freezing!)
TOPIC_SEEDS: dict[str, list[tuple[str, str, list[str]]]] = {
    "academic": [
        ("en", "Battery degradation in grid-scale LFP storage between 2020 and 2025", []),
        ("en", "Effect of spaced repetition on second-language vocabulary retention", []),
        ("en", "Urban tree canopy cooling effects measured via satellite thermal imaging", []),
        ("en", "False-positive rates of statistical AI text detectors on non-native English essays", []),
        ("en", "Microplastic filtration efficiency in municipal wastewater treatment plants", []),
        ("en", "Antimicrobial resistance trends in outpatient pediatric clinics", []),
        ("en", "Impact of 4-day workweek trials on software engineering productivity", []),
        ("en", "Transformer quantization trade-offs between 4-bit and 8-bit inference accuracy", []),
    ],
    "seo": [
        ("en", "How to choose a standing desk for a small home office", ["standing desk", "ergonomic posture", "cable management"]),
        ("en", "Complete guide to PostgreSQL indexing for high-traffic web apps", ["PostgreSQL indexing", "query latency", "B-tree index"]),
        ("en", "Cold brew vs pour-over coffee: caffeine, acidity, and brew time", ["cold brew coffee", "pour-over", "extraction time"]),
        ("en", "Beginner checklist for migrating a SaaS site without losing organic traffic", ["site migration", "301 redirects", "organic traffic"]),
        ("en", "Best budgeting methods for freelance designers with irregular income", ["freelance budget", "emergency fund", "quarterly taxes"]),
        ("en", "Practical guide to Core Web Vitals optimization for React apps", ["Core Web Vitals", "largest contentful paint", "bundle size"]),
    ],
    "professional": [
        ("en", "LinkedIn post: why our engineering team stopped doing daily 45-minute standups", []),
        ("en", "Internal product memo announcing a shift from credit-based to flat-rate pricing", []),
        ("en", "Founder update email explaining a 3-week launch delay transparently to beta users", []),
        ("en", "LinkedIn post: lessons learned hiring our first customer success manager", []),
        ("en", "Quarterly retrospective note on reducing cloud egress costs by 38%", []),
    ],
    "multilingual": [
        ("es", "Cómo las pequeñas empresas están adoptando la facturación electrónica en 2026", []),
        ("es", "Beneficios y límites del teletrabajo híbrido en equipos de producto", []),
        ("pt", "Como o Pix transformou os pagamentos recorrentes no comércio brasileiro", []),
        ("pt", "Boas práticas de segurança de dados para startups em crescimento", []),
        ("de", "Herausforderungen bei der Digitalisierung mittelständischer Handwerksbetriebe", []),
        ("de", "Wärmepumpen im Altbau: Effizienz, Kosten und realistische Einsparungen", []),
        ("fr", "L'impact de la semaine de quatre jours sur la rétention des talents tech", []),
        ("fr", "Comment réduire l'empreinte carbone d'une infrastructure cloud européenne", []),
    ],
    "essay": [
        ("en", "Should universities restrict or integrate generative AI in introductory writing courses?", []),
        ("en", "Why walkable mid-sized cities outperform sprawling suburbs in civic trust", []),
        ("en", "The quiet cost of subscription fatigue in modern consumer software", []),
        ("en", "How open-source scientific benchmarks changed machine learning evaluation", []),
    ],
}


def cycle_dir(cycle_id: str) -> Path:
    return CYCLES_DIR / cycle_id


def init_cycle(cycle_id: str, zenodo_doi: str = "10.5281/zenodo.PENDING") -> Path:
    cdir = cycle_dir(cycle_id)
    for sub in ("drafts", "ec2_batches", "raw_outputs", "scores"):
        (cdir / sub).mkdir(parents=True, exist_ok=True)
    meta_path = cdir / "cycle_config.json"
    if not meta_path.exists():
        meta_path.write_text(
            json.dumps(
                {
                    "cycle_id": cycle_id,
                    "dataset_policy": "human-curated-frozen",
                    "created_utc": utc_now(),
                    "zenodo_doi": zenodo_doi,
                    "target_ai_count": 300,
                    "target_human_control_count": 50,
                    "word_count_range": [180, 600],
                    "max_human_detector_fpr": 0.15,
                    "domains": list(DOMAINS),
                    "languages": list(LANGUAGES),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    return cdir


def _build_draft_prompt(domain: str, lang: str, topic: str, keywords: list[str]) -> str:
    lang_names = {"en": "English", "es": "Spanish", "pt": "Portuguese", "de": "German", "fr": "French"}
    lname = lang_names.get(lang, "English")
    if domain == "academic":
        return (
            f"Write a 280-360 word academic literature-review excerpt in {lname} on: {topic}. "
            "Include at least 3 realistic quantitative figures (percentages, years, sample sizes, or units) "
            "and at least 2 parenthetical author-year citations like (Chen et al., 2024). "
            "Use 3 well-structured paragraphs separated by blank lines. Output ONLY the passage."
        )
    if domain == "seo":
        kw_str = ", ".join(f'"{k}"' for k in keywords)
        return (
            f"Write a 300-380 word SEO blog article section in {lname} on: {topic}. "
            f"Include at least 2 Markdown subheadings (## ...), 1 short bulleted list (3 items), "
            f"and naturally include these exact keyphrases: {kw_str}. "
            "Include at least 2 concrete numbers. Output ONLY the Markdown passage."
        )
    if domain == "professional":
        return (
            f"Write a 220-300 word professional piece in {lname} on: {topic}. "
            "Include at least 2 concrete metrics or timeframes. Separate paragraphs with blank lines. "
            "Output ONLY the passage."
        )
    return (
        f"Write a 260-350 word clear, informative multi-paragraph passage in native {lname} on: {topic}. "
        "Include at least 2 concrete numbers or years. Separate paragraphs with blank lines. "
        "Output ONLY the passage."
    )


def generate_candidate_drafts(
    cycle_id: str,
    n_ai: int = 30,
    workers: int = 8,
    generators: list[tuple[str, str]] | None = None,
) -> Path:
    """Draft candidate AI passages via OpenRouter into `drafts/candidates.jsonl` for human curation."""
    load_env()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is required to generate draft passages.")
    cdir = init_cycle(cycle_id)
    gens = generators or DEFAULT_GENERATORS

    # Stratified target counts matching our 25/25/15/20/15 domain balance
    weights = [("academic", 0.25), ("seo", 0.25), ("professional", 0.15), ("multilingual", 0.20), ("essay", 0.15)]
    counts = {d: max(1, int(round(n_ai * w))) for d, w in weights}
    while sum(counts.values()) > n_ai:
        top_d = max(counts, key=lambda k: counts[k])
        counts[top_d] -= 1
    while sum(counts.values()) < n_ai:
        counts["academic"] += 1

    jobs: list[dict[str, Any]] = []
    seq = 0
    for dom in DOMAINS:
        seeds = TOPIC_SEEDS[dom]
        for i in range(counts[dom]):
            lang, topic, kws = seeds[i % len(seeds)]
            g_tag, g_model = gens[seq % len(gens)]
            seq += 1
            variant = f" (angle #{i // len(seeds) + 1})" if i >= len(seeds) else ""
            jobs.append({
                "doc_id": f"{dom[:4]}-{lang}-{i + 1:03d}",
                "domain": dom,
                "language": lang,
                "topic": topic + variant,
                "required_keywords": list(kws),
                "source_llm": g_model,
                "source_tag": g_tag,
            })

    client = httpx.Client(
        timeout=90,
        headers={"Authorization": f"Bearer {api_key}", "X-Title": "humanize-eval"},
    )

    def one(j: dict[str, Any]) -> dict[str, Any]:
        prompt = _build_draft_prompt(j["domain"], j["language"], j["topic"], j["required_keywords"])
        r = client.post(
            "https://openrouter.ai/api/v1/chat/completions",
            json={
                "model": j["source_llm"],
                "max_tokens": 900,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        r.raise_for_status()
        text = (r.json()["choices"][0]["message"]["content"] or "").strip()
        return {
            "cycle_id": cycle_id,
            "doc_id": j["doc_id"],
            "status": "draft",  # change to "approved" or "rejected" during human curation
            "is_human_control": False,
            "domain": j["domain"],
            "language": j["language"],
            "topic": j["topic"],
            "source_llm": j["source_llm"],
            "word_count": word_count(text),
            "text": text,
            "required_numbers": _extract_numbers(text),
            "required_citations": _extract_citations(text),
            "required_keywords": j["required_keywords"],
            "heading_count": len(_HEADING_RE.findall(text)),
            "curator_notes": "",
        }

    existing = {r["doc_id"]: r for r in read_jsonl(cdir / "drafts" / "candidates.jsonl")}
    todo = [j for j in jobs if j["doc_id"] not in existing]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for row in ex.map(one, todo):
            existing[row["doc_id"]] = row
    client.close()

    rows = [existing[k] for k in sorted(existing)]
    out_jsonl = cdir / "drafts" / "candidates.jsonl"
    out_jsonl.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    _export_review_csv(rows, cdir / "drafts" / "review_sheet.csv")
    return out_jsonl


def _export_review_csv(rows: list[dict[str, Any]], path: Path) -> None:
    fields = ["doc_id", "status", "is_human_control", "domain", "language", "source_llm", "word_count", "heading_count", "topic", "curator_notes", "text"]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def qa_candidates(cycle_id: str, min_words: int = 180, max_words: int = 600) -> dict[str, Any]:
    """Run deterministic pre-freeze QA checks over `drafts/candidates.jsonl`."""
    cdir = cycle_dir(cycle_id)
    rows = read_jsonl(cdir / "drafts" / "candidates.jsonl")
    seen_hashes: dict[str, str] = {}
    issues: list[dict[str, Any]] = []
    status_counts = Counter()
    dom_counts = Counter()
    lang_counts = Counter()

    for r in rows:
        did = r.get("doc_id", "?")
        st = r.get("status", "draft")
        status_counts[st] += 1
        dom_counts[r.get("domain", "?")] += 1
        lang_counts[r.get("language", "?")] += 1
        txt = (r.get("text") or "").strip()
        wc = word_count(txt)
        errs: list[str] = []
        if wc < min_words:
            errs.append(f"too_short({wc}<{min_words})")
        if wc > max_words:
            errs.append(f"too_long({wc}>{max_words})")
        h = sha256_text(re.sub(r"\s+", " ", txt.lower()))
        if h in seen_hashes:
            errs.append(f"duplicate_of({seen_hashes[h]})")
        else:
            seen_hashes[h] = did
        if r.get("domain") == "academic" and not r.get("is_human_control"):
            if len(_extract_numbers(txt)) < 2:
                errs.append("academic_missing_numbers(<2)")
            if len(_extract_citations(txt)) < 1:
                errs.append("academic_missing_citation(<1)")
        if r.get("domain") == "seo" and not r.get("is_human_control"):
            if len(_HEADING_RE.findall(txt)) < 1:
                errs.append("seo_missing_markdown_heading")
            for kw in r.get("required_keywords") or []:
                if kw.lower() not in txt.lower():
                    errs.append(f"seo_missing_kw({kw})")
        if errs:
            issues.append({"doc_id": did, "status": st, "issues": errs})

    return {
        "cycle_id": cycle_id,
        "total_candidates": len(rows),
        "by_status": dict(status_counts),
        "by_domain": dict(dom_counts),
        "by_language": dict(lang_counts),
        "n_flagged": len(issues),
        "flagged": issues,
    }


def freeze_corpus(cycle_id: str, include_drafts: bool = False) -> dict[str, Any]:
    """Freeze human-curated approved passages into `corpus.jsonl` + SHA-256 `manifest.json`,
    and generate ready-to-upload EC2 runner batch files (including EN vs non-EN split for
    Undetectable AI `v11sr` vs `v2`).
    """
    cdir = cycle_dir(cycle_id)
    candidates = read_jsonl(cdir / "drafts" / "candidates.jsonl")
    allowed = {"approved", "draft"} if include_drafts else {"approved"}
    frozen: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for r in candidates:
        if r.get("status", "draft") not in allowed:
            continue
        did = str(r["doc_id"]).strip()
        if did in seen_ids:
            raise ValueError(f"Duplicate doc_id in curated corpus: {did}")
        seen_ids.add(did)
        txt = (r.get("text") or "").strip()
        req_nums = r.get("required_numbers") if r.get("required_numbers") is not None else _extract_numbers(txt)
        req_cites = r.get("required_citations") if r.get("required_citations") is not None else _extract_citations(txt)
        req_kws = r.get("required_keywords") or []
        frozen.append({
            "cycle_id": cycle_id,
            "doc_id": did,
            "is_human_control": bool(r.get("is_human_control", False)),
            "domain": str(r.get("domain", "essay")),
            "language": str(r.get("language", "en")).lower(),
            "source_llm": "human" if r.get("is_human_control") else str(r.get("source_llm", "unknown")),
            "word_count": word_count(txt),
            "text": txt,
            "required_numbers_json": json.dumps(req_nums, ensure_ascii=False),
            "required_citations_json": json.dumps(req_cites, ensure_ascii=False),
            "required_keywords_json": json.dumps(req_kws, ensure_ascii=False),
            "heading_count": len(_HEADING_RE.findall(txt)),
        })

    if not frozen:
        raise ValueError(
            "No approved passages found in drafts/candidates.jsonl. "
            "Mark passages status='approved' (or pass --include-drafts for dry tests)."
        )

    corpus_path = cdir / "corpus.jsonl"
    corpus_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in frozen) + "\n", encoding="utf-8")

    # Export EC2 humanizer-runner JSONL batches (AI passages ONLY — human controls aren't humanized!)
    ai_docs = [r for r in frozen if not r["is_human_control"]]
    en_docs = [r for r in ai_docs if r["language"] == "en"]
    non_en_docs = [r for r in ai_docs if r["language"] != "en"]

    bdir = cdir / "ec2_batches"
    bdir.mkdir(parents=True, exist_ok=True)
    prefix = f"hbench_{cycle_id}"
    all_path = bdir / f"{prefix}_all.jsonl"
    en_path = bdir / f"{prefix}_en.jsonl"
    non_en_path = bdir / f"{prefix}_non_en.jsonl"

    for p, subset in [(all_path, ai_docs), (en_path, en_docs), (non_en_path, non_en_docs)]:
        p.write_text(
            "".join(json.dumps({"id": d["doc_id"], "text": d["text"]}, ensure_ascii=False) + "\n" for d in subset),
            encoding="utf-8",
        )

    manifest = {
        "cycle_id": cycle_id,
        "dataset_policy": "human-curated-frozen",
        "frozen_utc": utc_now(),
        "total_docs": len(frozen),
        "ai_docs": len(ai_docs),
        "human_controls": len(frozen) - len(ai_docs),
        "by_domain": dict(Counter(r["domain"] for r in frozen)),
        "by_language": dict(Counter(r["language"] for r in frozen)),
        "corpus_sha256": sha256_file(corpus_path),
        "ec2_batches": {
            "all": str(all_path.name),
            "en": str(en_path.name),
            "non_en": str(non_en_path.name),
        },
        "total_ai_words": sum(d["word_count"] for d in ai_docs),
    }
    (cdir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
