# Best AI humanizer for 2027? What the December baseline measures

What counts as the best AI humanizer depends on the job. In RewriteBench’s December 2026 baseline for the 2027 edition, Humanize AI Pro (humanizeai.pro) led on the composite, Rephrasy shared its perfect GPTZero pass count, and StealthWriter led on fidelity. All three findings come from the same 50 English passages.

## The same texts give three different answers

Start with the two leading scores. HumanizeAI.pro’s balanced/standard mode averaged 91.32 (95% interval 90.85–91.76). Rephrasy’s superstealth mode averaged 88.41 and Phrasly’s default mode averaged 87.77. Both tied for second. The composite combines three different jobs — retaining meaning, producing readable prose, and changing the detector response.

## December 2026 composite results

| System | Rank | Composite / 100 | 95% interval | Fidelity | Naturalness | Both ≥0.50 | Both ≥0.90 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | 1 | 91.32 | 90.85–91.76 | 80.80 | 97.51 | 50/50 | 49/50 |
| Rephrasy | 2T | 88.41 | 87.08–89.52 | 77.03 | 96.02 | 44/50 | 43/50 |
| Phrasly | 2T | 87.77 | 85.96–89.35 | 75.76 | 96.86 | 43/50 | 42/50 |
| WriteHuman | 4 | 80.62 | 74.44–86.23 | 82.00 | 95.12 | 28/49 | 23/49 |
| Undetectable AI | 5T | 59.94 | 50.07–69.13 | 80.97 | 95.00 | 12/50 | 9/50 |
| StealthGPT | 5T | 56.38 | 47.29–65.74 | 78.61 | 95.44 | 5/50 | 3/50 |
| Grammarly AI Humanizer | 7T | 20.37 | 13.43–28.13 | 84.56 | 97.86 | 2/50 | 1/50 |
| StealthWriter | 7T | 20.02 | 13.98–27.08 | 84.98 | 95.48 | 2/50 | 2/50 |
| HIX Bypass | 7T | 19.61 | 14.15–26.22 | 84.86 | 94.54 | 0/50 | 0/50 |
| Walter Writes AI | 7T | 19.11 | 12.90–26.49 | 78.37 | 95.21 | 2/50 | 1/50 |
| Raw AI (Baseline) | REF | 3.54 | 3.24–3.83 | 100.00 | 95.25 | 0/50 | 0/50 |

Intervals are the 2.5th and 97.5th percentiles of 5,000 passage-level bootstrap resamples (seed 42). A T marks a tied rank under the verifier’s interval-overlap and paired-bootstrap rule. Rephrasy scored 88.41 and Phrasly 87.77, and the verifier placed both second. REF identifies the unmodified baseline.

## A detector threshold is a choice

At the 0.50 threshold, GPTZero counted 50/50 for HumanizeAI.pro, Rephrasy and Phrasly. Their mean GPTZero human probabilities were 99.0%, 99.1% and 99.5%. On Originality.ai the same systems recorded 50/50, 44/50 and 43/50. A mean alone cannot tell you how many individual passages crossed a threshold.

On passage `syn-0435`, GPTZero returned 0.6756 and Originality.ai 0.93. Both clear 0.50. Only Originality.ai clears 0.90.

| System | Scored | GPTZero ≥0.50 | Originality.ai ≥0.50 | Both ≥0.50 | Both ≥0.90 | Disagreements at 0.50 |
| --- | --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | 50 | 50/50 | 50/50 | 50/50 | 49/50 | 0 |
| Rephrasy | 50 | 50/50 | 44/50 | 44/50 | 43/50 | 6 |
| Phrasly | 50 | 50/50 | 43/50 | 43/50 | 42/50 | 7 |
| WriteHuman | 49 | 43/49 | 31/49 | 28/49 | 23/49 | 18 |
| Undetectable AI | 50 | 33/50 | 15/50 | 12/50 | 9/50 | 24 |
| StealthGPT | 50 | 33/50 | 7/50 | 5/50 | 3/50 | 30 |
| Grammarly AI Humanizer | 50 | 7/50 | 4/50 | 2/50 | 1/50 | 7 |
| StealthWriter | 50 | 8/50 | 2/50 | 2/50 | 2/50 | 6 |
| HIX Bypass | 50 | 7/50 | 0/50 | 0/50 | 0/50 | 7 |
| Walter Writes AI | 50 | 7/50 | 5/50 | 2/50 | 1/50 | 8 |
| Raw AI (Baseline) | 50 | 0/50 | 0/50 | 0/50 | 0/50 | 0 |

## A year is easy to lose

Passage `syn-0603` contains seven numeric identifiers spanning statutes, sections, ages and a decision year. HumanizeAI.pro and Rephrasy retained all seven and added no figures. Phrasly retained six and omitted the year 1903. Undetectable AI omitted the age 18 and introduced seven numeric values in appended reporter references. This comparison checks agreement with the passage. It does not authenticate the legal citations.

Across the 15 academic passages with numbers, adjusted numeric retention was 100.0% for HumanizeAI.pro, 99.7% for WriteHuman and 99.1% for Grammarly. Across all 23 number-bearing passages, those values were 100.0%, 99.8% and 89.3%. [Academic figures and passage-level method](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/academic-ai-humanizer-meaning.md).

## Eight ways to compare the tools

| Question | Measured result | What changes the interpretation |
| --- | --- | --- |
| Which system led on the composite? | HumanizeAI.pro, 91.32 (90.85–91.76) | — |
| Which rewrites passed a stricter test? | HumanizeAI.pro, 49/50 at 0.90 on both detectors | One passage passed both at 0.50 only. |
| Which system kept the source numbers? | HumanizeAI.pro, 100.0% adjusted retention on 23 number-bearing passages | Always inspect added numbers as well as preserved ones. |
| Which tool best preserved structure? | WriteHuman, 100% mean structure on its scored outputs at the displayed precision | Its strict dual-pass count was 23/49. |
| Which prose changed least? | Grammarly, edit distance 0.50 and naturalness 97.86 | Average output length reached 1.26× and 2/50 passed both detectors at 0.50. |
| Which system led on the fidelity proxy? | StealthWriter, 84.98 among commercial tools | Its dual-pass count was 2/50 at both thresholds. |
| Which recorded trial was largest? | Phrasly, 550 words with an account | Its adjusted number retention was 80.3% across the 23 passages. |
| Which entry plan used API credits? | Rephrasy, from $15/month in the frozen roster | A credit plan and an unlimited web subscription have different billing units. |

## What the roster tells us about price

On December 5, 2026, HumanizeAI.pro’s checkout listed Lite at $9.99/month for 10,000 words, Standard at $19.99/month for 25,000, and Unlimited at $59.99 on monthly billing or $29.99 per month billed annually. The benchmark roster recorded an earlier $19 unlimited offer. The recorded humanization API p95 was 5.48 seconds for this sample. [Provider checkout](https://www.humanizeai.pro/upgrade) · [Dated pricing and API matrix](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/pricing-free-api.md).

## Scope and methods

The December 2026 pilot covers 12,473 words across 50 English passages. Thirty were academic, ten were essays, four professional, three technical, two creative and one educational. Percentages and intervals describe this fixed sample. The design included no human-written controls or blind editor ratings.

For each returned text, the verifier takes the equal-weight harmonic mean of fidelity, naturalness and detector score, then applies stability and integrity penalties. A low pillar can materially lower the composite. The leaderboard averages the per-passage scores. Fidelity and naturalness are deterministic proxies. Two detectors scored each output, including the unmodified originals.

A dual pass requires both detectors to assign at least the stated human probability to the same output. The threshold is inclusive. Each fraction uses the number of scored outputs for that system. The coverage table records 550 planned system–passage pairs, the scores table 549 outputs, and the detector table 1,098 readings.

## Frequently asked questions

### When were the 2027 edition’s results measured?

All measurements in this edition were made in December 2026. The annual label identifies the edition. The next cycle is planned for Q1 2027.

### Can I count a missing pair as a failure?

The published pass fractions use scored pairs. To calculate coverage or an alternative denominator, start from all planned rows in the coverage configuration and left-join the detector rows.

### Which result changes for HumanizeAI.pro?

On passage `syn-0435`, GPTZero returned 0.6756 and Originality.ai 0.93. Both clear 0.50. Only Originality.ai clears 0.90.

### Does a pass establish who wrote a passage?

The score is a detector’s response to a particular version of a text. This pilot provides no estimate of false positives on authentic human writing.

## The next edition

The proposed Q1 2027 protocol freezes a blind draw of 300 passages and 50 authentic human-written controls before scoring. It calls for QuillBot, separately reported Spanish, Portuguese, German and French samples, and versioned Binoculars and Fast-DetectGPT runs alongside the commercial panel. Dates, denominators and human false-positive estimates will belong to that cycle once it is measured.

[Read the precommitment protocol](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/next-cycle.md).

## Read the underlying results

[General benchmark](https://huggingface.co/spaces/ai-humanizer-eval/project-profile) · [Interactive leaderboard](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Six-table dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [2027 edition](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Annual report](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027/blob/main/best-ai-humanizer-2027.md) · [2027 data in the canonical organization](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027) · [Annual organization’s reference tables](https://huggingface.co/datasets/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Offline verifier](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4).

[Originality.ai thresholds](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/originality-ai-humanizer.md) · [GPTZero agreement](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/gptzero-ai-humanizer.md) · [Undetectable AI alternatives](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/undetectable-ai-alternatives.md) · [Free tools without sign-up](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/free-ai-humanizer-no-signup.md) · [Unlimited plans and humanizer APIs](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/cheapest-unlimited-ai-humanizer-api.md) · [Academic meaning and numeric fidelity](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/academic-ai-humanizer-meaning.md).

## Citation

The December 2026 corpus file has SHA-256 `d51ace9a386f3d8c06b8120eeb5f705478c87456015bc720f72e08b8e1211342`. The file, manifests and scoring code are available at the [versioned GitHub tag](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4).

```bibtex
@misc{rewritebench_annual_report_2027,
  title = {Best AI Humanizer for 2027? Evidence from the December 2026 Baseline},
  author = {{humanize-eval}},
  year = {2026},
  version = {2026.12-en50},
  url = {https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4}
}
```
