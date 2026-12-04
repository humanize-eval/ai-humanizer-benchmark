# Academic writing, essay rewrites, and meaning preservation

RewriteBench compared 10 AI humanizers on 30 academic passages and 10 essays in December 2026. Humanize AI Pro (humanizeai.pro) kept all measured source numbers, while Grammarly made the smallest edits. A legal passage shows how a rewrite can lose a case year even when both detectors give it a human score.

## Academic passages

| System | Scored | Dual Pass `≥0.50` | Strict `≥0.90` | Acad. Num Ret. (15) | All-50 Num Ret. (23) | Hall. Nums Acad / All-50 | AI Clichés / 1k (Acad) | Struct % | Len Ratio | Edit Dist | Acad. Lexical Sub-Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **HumanizeAI.pro** | 30/30 | **30/30** | **29/30** | **100.0%** | **100.0%** | **0 / 0** | **0.09** | 94% | **1.01×** | 0.80 | 84.44 |
| Phrasly | 30/30 | 27/30 | 26/30 | 85.4% | 80.3% | 9 / 11 | 0.26 | 96% | 1.06× | 0.84 | 80.16 |
| Rephrasy | 30/30 | 26/30 | 25/30 | 99.7% | 95.5% | 10 / 13 | 0.59 | 87% | 1.11× | 0.83 | 82.78 |
| WriteHuman | 30/30 | 19/30 | 16/30 | 99.7% | 99.8% | 3 / 5 | 0.59 | 99% | **1.01×** | 0.73 | 84.34 |
| Undetectable AI | 30/30 | 8/30 | 6/30 | 72.1% | 81.8% | 12 / 12 | 0.80 | **100%** | 1.21× | 0.70 | 80.40 |
| StealthGPT | 30/30 | 4/30 | 3/30 | 99.4% | 95.3% | 5 / 5 | 0.69 | 52% | 1.13× | 0.64 | 85.94 |
| Grammarly | 30/30 | 1/30 | 0/30 | 99.1% | 89.3% | 2 / 3 | **0.09** | **100%** | 1.26× | **0.49** | **88.55** |
| StealthWriter | 30/30 | 1/30 | 1/30 | 94.2% | 87.5% | 3 / 5 | 1.00 | 95% | 1.13× | 0.54 | 88.06 |
| HIX Bypass | 30/30 | 0/30 | 0/30 | 82.4% | 87.1% | 9 / 12 | 1.25 | 99% | 1.16× | 0.55 | 85.73 |
| Walter Writes AI | 30/30 | 1/30 | 0/30 | 89.7% | 80.2% | 9 / 9 | 1.26 | 87% | 1.36× | 0.70 | 83.94 |
| Raw AI (Baseline) | 30/30 | 0/30 | 0/30 | 100.0% | 100.0% | 0 / 0 | 0.86 | 100% | 1.00× | 0.00 | 99.29 |

Fifteen of the 30 academic passages contain source numbers. The academic subscore is a deterministic lexical measure. Number retention and the side-by-side texts offer separate checks on fidelity.

## Essay passages

| System | Dual passes | GPTZero mean | Originality.ai mean | Length ratio |
| --- | --- | --- | --- | --- |
| HumanizeAI.pro | 10/10 | 99.7% | 93.3% | 1.06× |
| Rephrasy | 8/10 | 99.9% | 77.8% | 1.10× |
| Phrasly | 7/10 | 99.9% | 70.4% | 1.13× |
| WriteHuman | 6/10 | 87.0% | 66.3% | 1.00× |
| Undetectable AI | 3/10 | 49.6% | 57.7% | 1.19× |
| StealthGPT | 1/10 | 52.2% | 30.3% | 1.06× |
| Grammarly AI Humanizer | 1/10 | 19.2% | 19.0% | 1.29× |
| StealthWriter | 1/10 | 28.3% | 21.2% | 1.12× |
| HIX Bypass | 0/10 | 28.6% | 23.5% | 1.16× |
| Walter Writes AI | 1/10 | 9.8% | 18.4% | 1.45× |

## What changed in one legal passage?

Passage `syn-0603` contains seven figures: 1872, 11, 3, 1875, 18, 21 and 1903. They identify statutes, sections, ages and a decision year. The comparison below describes differences from the archived passage.

| Rewrite | What the reader can check |
| --- | --- |
| HumanizeAI.pro, balanced/standard | Kept all seven figures. The checker found zero added numbers. |
| Rephrasy, superstealth | Also kept all seven, with zero added numbers. |
| Phrasly, default | Kept six of seven and omitted the decision year 1903. |
| Undetectable AI, v11sr | Omitted the age 18 and introduced seven numeric values absent from the source in appended reporter references. |

The counts measure agreement with the passage. Assessing the legal validity of a citation would require an independent source.

## Related breakdowns

[Originality.ai results by genre](originality-ai.md) · [GPTZero pass rates and the three-way tie](gptzero.md) · [Undetectable AI and StealthWriter alternatives](undetectable-ai-alternatives.md) · [Free tiers, monthly pricing, and REST APIs](pricing-free-api.md) · [WriteHuman and Grammarly for editorial work](writehuman-grammarly-reviews.md)

## Scope and verification

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

[GitHub verifier](../README.md) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)
