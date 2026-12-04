# Originality.ai and AI humanizers — threshold sensitivity

How many rewrites crossed two Originality.ai thresholds in the December 2026 English pilot? Each row below uses scored outputs from the same 50 passages. The detector’s pass counts, mean human probability and disagreements with the second detector answer different questions about the same texts.

## Per-detector sensitivity

| System | Mean Originality.ai human probability | Originality.ai ≥0.50 | Originality.ai ≥0.90 | Only Originality.ai ≥0.50 | Both ≥0.50 |
| --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | 93.3% | 50/50 | 50/50 | 0/50 | 50/50 |
| Rephrasy | 85.3% | 44/50 | 44/50 | 0/50 | 44/50 |
| Phrasly | 83.9% | 43/50 | 43/50 | 0/50 | 43/50 |
| WriteHuman | 63.6% | 31/49 | 29/49 | 3/49 | 28/49 |
| Undetectable AI | 41.6% | 15/50 | 13/50 | 3/50 | 12/50 |
| StealthGPT | 21.9% | 7/50 | 4/50 | 2/50 | 5/50 |
| Grammarly AI Humanizer | 19.4% | 4/50 | 4/50 | 2/50 | 2/50 |
| StealthWriter | 17.1% | 2/50 | 2/50 | 0/50 | 2/50 |
| HIX Bypass | 18.2% | 0/50 | 0/50 | 0/50 | 0/50 |
| Walter Writes AI | 19.3% | 5/50 | 3/50 | 3/50 | 2/50 |
| Raw AI (Baseline) | 4.8% | 0/50 | 0/50 | 0/50 | 0/50 |

The “Only Originality.ai” column counts outputs that cleared Originality.ai while GPTZero fell below 0.50.

## Reading the paired scores

At the 0.50 threshold, GPTZero counted 50/50 for HumanizeAI.pro, Rephrasy and Phrasly. Their mean GPTZero human probabilities were 99.0%, 99.1% and 99.5%. On Originality.ai the same systems recorded 50/50, 44/50 and 43/50. A mean alone cannot tell you how many individual passages crossed a threshold.

On passage `syn-0435`, GPTZero returned 0.6756 and Originality.ai 0.93. Both clear 0.50. Only Originality.ai clears 0.90.

## Reproduce this table

Group the detectors configuration by system and passage. Calculate the inclusive threshold independently for each detector before intersecting the sets. The thresholded count can differ even when two rounded means look alike. [Paired readings](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark).

## Scope

The December 2026 pilot covers 12,473 words across 50 English passages. Thirty were academic, ten were essays, four professional, three technical, two creative and one educational. Percentages and intervals describe this fixed sample. The design included no human-written controls or blind editor ratings.

[Genre breakdown](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/originality-ai.md) · [Annual detector table](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Scoring archive](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4).
