# How RewriteBench scores the 2027 AI Humanizer Benchmark

The measured run uses scorer 1.0 in `lite` mode. The scoring timestamp is `2026-12-04T20:42:27Z`. The 2027 edition links directly to these measured records.

## Passages, coverage and interpretation

The files contain 10 humanizers, 50 source passages and 499 scored rewrites. The 50 unmodified passages bring the total to **549 scored observations** and **1,098 usable detector readings**. The corpus contains 12,473 English words across academic (30), essay (10), professional (4), technical (3), creative (2), educational (1). The observed rates and intervals describe the selected passages. A detector reading is a response to a specific text. The run included no human-written control passages, so it cannot estimate a false-positive rate on human writing. [Scoring methods](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/2027-methods.md) · [Run record](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027/blob/main/edition-2027.json)

## How the composite and tied ranks work

The verifier computes the harmonic mean of fidelity, naturalness, and detector response for each passage, subtracts its recorded stability and integrity penalties, and averages the passage scores for each tool. A low value on any pillar can pull the composite down. Combining the three displayed tool averages produces a different calculation.

The 95% intervals come from 5,000 passage resamples. For systems with at least five shared passages, the published tie rule also checks overlap and paired resampling. A small gap between displayed means can therefore coexist with a shared rank. [Scorer and tie rule](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/hbench/scoring.py)

## What changes at the stricter detector threshold?

Passage `syn-0435` received 0.6756 from GPTZero and 0.9300 from Originality.ai for HumanizeAI.pro. Both readings clear 0.50. At least one falls below 0.90, so the rewrite contributes one standard pass and zero strict passes. Looking at a detector average alone would conceal that difference. [GPTZero reading](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/scores/detectors.jsonl#L245) · [Originality.ai reading](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/v2026.12-clean50-draft.4/cycles/2026-12-clean50-draft/scores/detectors.jsonl#L246)

## What changes if detector scores carry no weight?

Recalculating each passage with only fidelity and naturalness puts **Grammarly AI Humanizer first at 90.35**, followed by StealthWriter at 89.76. HumanizeAI.pro scores 88.31 under that rule. This calculation uses the two-pillar harmonic mean and the same recorded penalties. It answers an editing question. The official leaderboard uses all three pillars.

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
