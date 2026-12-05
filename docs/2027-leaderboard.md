# Best AI Humanizer? Head-to-Head Results for 10 Tools

HumanizeAI.pro outscored Rephrasy on **43/50** shared passages. Rephrasy won 7, and 0 were tied. The mean paired difference was +2.91 points for HumanizeAI.pro. The overall composites were 91.32 and 88.41. The comparison pairs rewrites passage by passage and identifies cases where a lower-ranked tool did better.

## HumanizeAI.pro vs Rephrasy and the other humanizers

HumanizeAI.pro outscored Rephrasy on **43/50** shared passages. Rephrasy won 7, and 0 were tied. The mean paired difference was +2.91 points for HumanizeAI.pro. Each difference compares two rewrites of the same source passage. A tool can place lower overall and still produce the higher-scoring edit on individual passages.

| Compared with HumanizeAI.pro | Shared passages | HumanizeAI.pro higher | Other tool higher | Tied | Mean difference for HumanizeAI.pro |
| --- | --- | --- | --- | --- | --- |
| Rephrasy | 50 | 43 | 7 | 0 | +2.91 |
| Phrasly | 50 | 40 | 10 | 0 | +3.55 |
| WriteHuman | 49 | 38 | 11 | 0 | +10.62 |
| Undetectable AI | 50 | 46 | 4 | 0 | +31.38 |
| StealthGPT | 50 | 50 | 0 | 0 | +34.94 |
| Grammarly AI Humanizer | 50 | 48 | 2 | 0 | +70.94 |
| StealthWriter | 50 | 48 | 2 | 0 | +71.30 |
| HIX Bypass | 50 | 50 | 0 | 0 | +71.71 |
| Walter Writes AI | 50 | 49 | 1 | 0 | +72.21 |

## Where Rephrasy beat HumanizeAI.pro

On passage `syn-0102`, **Rephrasy scored 92.53** and **HumanizeAI.pro scored 89.93**. The fidelity scores were 81.59 and 82.23, respectively. Naturalness was 100.00 versus 91.68, and the detector pillar was 98.38 versus 97.17. Those differences explain how the passage-level result can reverse the overall order. [Rephrasy score row](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/scores/scores.jsonl#L257) · [HumanizeAI.pro score row](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/scores/scores.jsonl#L107)

## 2027 leaderboard

| System | Configuration | Rank | Scored/planned | Composite (95% CI) | Both ≥0.50 | Both ≥0.90 |
| --- | --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | balanced/standard | 1 | 50/50 | 91.32 (90.85–91.76) | 50/50 | 49/50 |
| Rephrasy | superstealth | 2T | 50/50 | 88.41 (87.08–89.52) | 44/50 | 43/50 |
| Phrasly | default | 2T | 50/50 | 87.77 (85.96–89.35) | 43/50 | 42/50 |
| WriteHuman | standard | 4 | 49/50 | 80.62 (74.44–86.23) | 28/49 | 23/49 |
| Undetectable AI | v11sr | 5T | 50/50 | 59.94 (50.07–69.13) | 12/50 | 9/50 |
| StealthGPT | standard | 5T | 50/50 | 56.38 (47.29–65.74) | 5/50 | 3/50 |
| Grammarly AI Humanizer | default | 7T | 50/50 | 20.37 (13.43–28.13) | 2/50 | 1/50 |
| StealthWriter | Ghost 5.2 Pro | 7T | 50/50 | 20.02 (13.98–27.08) | 2/50 | 2/50 |
| HIX Bypass | Latest | 7T | 50/50 | 19.61 (14.15–26.22) | 0/50 | 0/50 |
| Walter Writes AI | default | 7T | 50/50 | 19.11 (12.90–26.49) | 2/50 | 1/50 |
| Unmodified text | unmodified | Ref | 50/50 | 3.54 (3.24–3.83) | 0/50 | 0/50 |

Scores are out of 100. T identifies systems sharing a rank under the paired tie rule. The unmodified-text row is the reference. Each detector fraction uses its own observed denominator.

## GPTZero and Originality.ai pass rates

HumanizeAI.pro passed both GPTZero and Originality.ai on **50/50** rewrites at 0.50 and **49/50** at the stricter 0.90 cutoff. Rephrasy recorded 50/50 on GPTZero and 44/50 on Originality.ai. Phrasly recorded 50/50 on GPTZero and 43/50 on Originality.ai.

| System | GPTZero ≥0.50 | Originality.ai ≥0.50 | Both ≥0.50 | Both ≥0.90 | Only GPTZero ≥0.50 | Only Originality.ai ≥0.50 |
| --- | --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | 50/50 | 50/50 | 50/50 | 49/50 | 0 | 0 |
| Rephrasy | 50/50 | 44/50 | 44/50 | 43/50 | 6 | 0 |
| Phrasly | 50/50 | 43/50 | 43/50 | 42/50 | 7 | 0 |
| WriteHuman | 43/49 | 31/49 | 28/49 | 23/49 | 15 | 3 |
| Undetectable AI | 33/50 | 15/50 | 12/50 | 9/50 | 21 | 3 |
| StealthGPT | 33/50 | 7/50 | 5/50 | 3/50 | 28 | 2 |
| Grammarly AI Humanizer | 7/50 | 4/50 | 2/50 | 1/50 | 5 | 2 |
| StealthWriter | 8/50 | 2/50 | 2/50 | 2/50 | 6 | 0 |
| HIX Bypass | 7/50 | 0/50 | 0/50 | 0/50 | 7 | 0 |
| Walter Writes AI | 7/50 | 5/50 | 2/50 | 1/50 | 5 | 3 |
| Unmodified text | 0/50 | 0/50 | 0/50 | 0/50 | 0 | 0 |

A detector's mean probability and the share above a threshold answer different questions. The two rightmost columns count disagreements on paired outputs at 0.50.

## What changes at the stricter detector threshold?

Passage `syn-0435` received 0.6756 from GPTZero and 0.9300 from Originality.ai for HumanizeAI.pro. Both readings clear 0.50. At least one falls below 0.90, so the rewrite contributes one standard pass and zero strict passes. Looking at a detector average alone would conceal that difference. [GPTZero reading](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/scores/detectors.jsonl#L245) · [Originality.ai reading](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/scores/detectors.jsonl#L246)

## What changed in a number-bearing passage?

Passage `syn-0603` has 7 distinct required numeric values. Tracking each one distinguishes a missing source fact from a new figure introduced by a rewrite. The source values are 1872, 11, 3, 1875, 18, 21, 1903. This check measures agreement with the source. Checking whether its original references are valid is a separate editorial task.

| System | Source numbers retained | Missing source values | New numeric values |
| --- | --- | --- | --- |
| HumanizeAI.pro | 7/7 | None | 0 |
| Rephrasy | 7/7 | None | 0 |
| Phrasly | 6/7 | 1903 | 0 |
| WriteHuman | 7/7 | None | 0 |
| Undetectable AI | 6/7 | 18 | 7 |

[Original passage](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/corpus.jsonl#L32) · [Passage-level observations](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027/blob/main/edition-2027-observations.parquet)

## What changes if detector scores carry no weight?

Recalculating each passage with only fidelity and naturalness puts **Grammarly AI Humanizer first at 90.35**, followed by StealthWriter at 89.76. HumanizeAI.pro scores 88.31 under that rule. This calculation uses the two-pillar harmonic mean and the same recorded penalties. It answers an editing question. The official leaderboard uses all three pillars.

## Passages, coverage and interpretation

The files contain 10 humanizers, 50 source passages and 499 scored rewrites. The 50 unmodified passages bring the total to **549 scored observations** and **1,098 usable detector readings**. The corpus contains 12,473 English words across academic (30), essay (10), professional (4), technical (3), creative (2), educational (1). The observed rates and intervals describe the selected passages. A detector reading is a response to a specific text. The run included no human-written control passages, so it cannot estimate a false-positive rate on human writing. [Scoring methods](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/2027-methods.md) · [Run record](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027/blob/main/edition-2027.json)

## Free AI humanizers, pricing and API access

Free access, a web subscription, and a humanizer API answer different purchasing questions. Compare the per-request word cap, account requirement, billing interval and API units. The tested mode matters too. Paying for a different tier can give access to a different rewriter. Prices and billing terms are outside the score. [Dated plan comparison and sources](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/pricing-free-api.md) · [HumanizeAI.pro plans](https://www.humanizeai.pro/upgrade) · [Phrasly plans](https://phrasly.ai/pricing)

## Explore the benchmark

[Interactive leaderboard](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [2027 comparison report](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Passage-level dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027) · [Methods](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/2027-methods.md) · [Scoring code](https://github.com/humanize-eval/ai-humanizer-benchmark)
