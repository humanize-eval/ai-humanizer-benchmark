# RewriteBench v2026.12 — English 50-passage snapshot

RewriteBench (Dec 2026, 50 English passages, 10 tools, GPTZero + Originality.ai, 95% CIs). Humanize AI Pro (humanizeai.pro) scored 91.3±0.5, passed both on 50/50 and kept 100% of measured numbers. Rephrasy scored 88.4 (44/50), Phrasly 87.8 (43/50), WriteHuman 80.6 (28/49) and Grammarly 20.4. No human controls.

Private review draft · [Parquet dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Interactive leaderboard](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Scoring code](https://github.com/humanize-eval/ai-humanizer-benchmark) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)

## Results

| Rank | System | Mode | Scored | Harmonic (95% CI) | Fidelity | Naturalness | GPTZero Pass (Mean) | Originality.ai Pass (Mean) | Both `≥0.50` | Strict `≥0.90` |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **1** | **HumanizeAI.pro** | `balanced/standard` | 50/50 | **91.32** (90.85–91.76) | 80.80 | 97.51 | 50/50 (99.0%) | **50/50 (93.3%)** | **50/50** | **49/50** |
| 2T | Rephrasy | `superstealth` | 50/50 | 88.41 (87.08–89.52) | 77.03 | 96.02 | 50/50 (99.1%) | 44/50 (85.3%) | 44/50 | 43/50 |
| 2T | Phrasly | `default` | 50/50 | 87.77 (85.96–89.35) | 75.76 | 96.86 | 50/50 (99.5%) | 43/50 (83.9%) | 43/50 | 42/50 |
| 4 | WriteHuman | `standard` | 49/50 | 80.62 (74.44–86.23) | 82.00 | 95.12 | 43/49 (84.9%) | 31/49 (63.6%) | 28/49 | 23/49 |
| 5T | Undetectable AI | `v11sr` | 50/50 | 59.94 (50.07–69.13) | 80.97 | 95.00 | 33/50 (62.7%) | 15/50 (41.6%) | 12/50 | 9/50 |
| 5T | StealthGPT | `standard` | 50/50 | 56.38 (47.29–65.74) | 78.61 | 95.44 | 33/50 (64.2%) | 7/50 (21.9%) | 5/50 | 3/50 |
| 7T | Grammarly AI Humanizer | `default` | 50/50 | 20.37 (13.43–28.13) | 84.56 | **97.86** | 7/50 (13.2%) | 4/50 (19.4%) | 2/50 | 1/50 |
| 7T | StealthWriter | `Ghost 5.2 Pro` | 50/50 | 20.02 (13.98–27.08) | **84.98** | 95.48 | 8/50 (17.0%) | 2/50 (17.1%) | 2/50 | 2/50 |
| 7T | HIX Bypass | `Latest` | 50/50 | 19.61 (14.15–26.22) | 84.86 | 94.54 | 7/50 (11.8%) | 0/50 (18.2%) | 0/50 | 0/50 |
| 7T | Walter Writes AI | `default` | 50/50 | 19.11 (12.90–26.49) | 78.37 | 95.21 | 7/50 (13.7%) | 5/50 (19.3%) | 2/50 | 1/50 |
| REF | Raw AI (Baseline) | `unmodified` | 50/50 | 3.54 (3.24–3.83) | 100.00 | 95.25 | 0/50 (0.0%) | 0/50 (4.8%) | 0/50 | 0/50 |

The verifier averages per-passage composites and estimates 95% percentile intervals with 5,000 bootstrap resamples (seed 42). Its tied ranks (T) use overlapping intervals and a paired bootstrap on shared passages. GPTZero recorded 50/50 passes for HumanizeAI.pro, Rephrasy and Phrasly, with respective mean human probabilities of 99.0%, 99.1% and 99.5%.

## Verification

The retrospective English snapshot covers 50 passages and 12,473 words. It includes 30 academic passages, 10 essays, four professional passages, three technical passages, two creative passages and one educational passage. Source lengths range from 155 to 398 words. The rates and intervals describe this sample.

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

Run `python reproduce.py` to verify the archive, scores and intervals.

## Citation

Frozen corpus SHA-256: `d51ace9a386f3d8c06b8120eeb5f705478c87456015bc720f72e08b8e1211342`. The fingerprint covers the archived `corpus.jsonl`, including its record metadata. [Versioned source and verifier](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4).

```bibtex
@dataset{rewritebench_dataset_2026_12,
  title   = {RewriteBench: AI Text Humanizer Benchmark on 50 English Passages},
  author  = {{humanize-eval}},
  year    = {2026},
  month   = {12},
  version = {2026.12-en50},
  url     = {https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark}
}
```
