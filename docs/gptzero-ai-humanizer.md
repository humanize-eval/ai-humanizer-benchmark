# GPTZero and AI humanizers — threshold sensitivity

How many rewrites crossed two GPTZero thresholds in the December 2026 English pilot? Each row below uses scored outputs from the same 50 passages. The detector’s pass counts, mean human probability and disagreements with the second detector answer different questions about the same texts.

## Per-detector sensitivity

| System | Mean GPTZero human probability | GPTZero ≥0.50 | GPTZero ≥0.90 | Only GPTZero ≥0.50 | Both ≥0.50 |
| --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | 99.0% | 50/50 | 49/50 | 0/50 | 50/50 |
| Rephrasy | 99.1% | 50/50 | 49/50 | 6/50 | 44/50 |
| Phrasly | 99.5% | 50/50 | 49/50 | 7/50 | 43/50 |
| WriteHuman | 84.9% | 43/49 | 37/49 | 15/49 | 28/49 |
| Undetectable AI | 62.7% | 33/50 | 29/50 | 21/50 | 12/50 |
| StealthGPT | 64.2% | 33/50 | 26/50 | 28/50 | 5/50 |
| Grammarly AI Humanizer | 13.2% | 7/50 | 4/50 | 5/50 | 2/50 |
| StealthWriter | 17.0% | 8/50 | 4/50 | 6/50 | 2/50 |
| HIX Bypass | 11.8% | 7/50 | 2/50 | 7/50 | 0/50 |
| Walter Writes AI | 13.7% | 7/50 | 4/50 | 5/50 | 2/50 |
| Raw AI (Baseline) | 0.0% | 0/50 | 0/50 | 0/50 | 0/50 |

The “Only GPTZero” column counts outputs that cleared GPTZero while Originality.ai fell below 0.50.

## Reading the paired scores

At the 0.50 threshold, GPTZero counted 50/50 for HumanizeAI.pro, Rephrasy and Phrasly. Their mean GPTZero human probabilities were 99.0%, 99.1% and 99.5%. On Originality.ai the same systems recorded 50/50, 44/50 and 43/50. A mean alone cannot tell you how many individual passages crossed a threshold.

On passage `syn-0435`, GPTZero returned 0.6756 and Originality.ai 0.93. Both clear 0.50. Only Originality.ai clears 0.90.

## Reproduce this table

Group the detectors configuration by system and passage. Calculate the inclusive threshold independently for each detector before intersecting the sets. The thresholded count can differ even when two rounded means look alike. [Paired readings](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark).

## Scope

The December 2026 pilot covers 12,473 words across 50 English passages. Thirty were academic, ten were essays, four professional, three technical, two creative and one educational. Percentages and intervals describe this fixed sample. The design included no human-written controls or blind editor ratings.

[Genre breakdown](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/gptzero.md) · [Annual detector table](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Scoring archive](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4).
