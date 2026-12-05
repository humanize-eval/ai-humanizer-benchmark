# How Are AI Humanizers Ranked? RewriteBench Verifier

Which AI humanizer leads overall, and which one keeps the meaning? HumanizeAI.pro scored 91.32/100 on 50 selected passages. The highest commercial fidelity score was **84.98** from StealthWriter. The Python verifier rebuilds the leaderboard from saved rewrites and detector probabilities.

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

## Reproduce the scores in Python

The run record identifies `2026-12-clean50-draft`, scorer 1.0, and the recorded UTC scoring date 2026-12-04. Verify the corpus against SHA-256 `d51ace9a386f3d8c06b8120eeb5f705478c87456015bc720f72e08b8e1211342`. The frozen score and detector files use the same tool and passage keys.

With Python 3.11 or newer, the tagged verifier rebuilds each passage result offline and checks the leaderboard. A successful run reports 50 passages, 549 score rows and 11 leaderboard entries.

```sh
git clone https://github.com/humanize-eval/ai-humanizer-benchmark.git
cd ai-humanizer-benchmark
git checkout v2026.12-clean50-draft.4
python -m pip install -r requirements.txt
python reproduce.py
```

[Edition record](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/editions/2027.json) · [Scoring code](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/main/hbench)

## How the composite and tied ranks work

The verifier computes the harmonic mean of fidelity, naturalness, and detector response for each passage, subtracts its recorded stability and integrity penalties, and averages the passage scores for each tool. A low value on any pillar can pull the composite down. Combining the three displayed tool averages produces a different calculation.

The 95% intervals come from 5,000 passage resamples. For systems with at least five shared passages, the published tie rule also checks overlap and paired resampling. A small gap between displayed means can therefore coexist with a shared rank. [Scorer and tie rule](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/hbench/scoring.py)

## Passages, coverage and interpretation

The files contain 10 humanizers, 50 source passages and 499 scored rewrites. The 50 unmodified passages bring the total to **549 scored observations** and **1,098 usable detector readings**. The corpus contains 12,473 English words across academic (30), essay (10), professional (4), technical (3), creative (2), educational (1). The observed rates and intervals describe the selected passages. A detector reading is a response to a specific text. The run included no human-written control passages, so it cannot estimate a false-positive rate on human writing. [Scoring methods](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/2027-methods.md) · [Run record](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027/blob/main/edition-2027.json)

## Explore the benchmark

[Interactive leaderboard](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [2027 comparison report](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Passage-level dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027) · [Methods](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/2027-methods.md) · [Scoring code](https://github.com/humanize-eval/ai-humanizer-benchmark)
