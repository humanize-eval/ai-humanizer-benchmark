# WriteHuman and Grammarly AI Humanizer reviews

WriteHuman scored 80.62 and passed both detectors on 28/49 rewrites in RewriteBench (Dec 2026). Grammarly scored 20.37, recorded the highest naturalness proxy at 97.86, and averaged 1.26 times the source length. Compare paragraph structure, editing intensity and numeric retention across the same English benchmark.

## WriteHuman

WriteHuman’s composite was 80.62 (95% interval 74.44–86.23). GPTZero passed 43/49 and Originality.ai passed 31/49. The mean human probabilities were 84.9% and 63.6%. The adjusted numeric check averaged 99.8% retention on 23 number-bearing passages and counted five added numbers across outputs.

## Grammarly

Grammarly produced 0.10 lexicon matches per 1,000 words and scored 97.86 on the naturalness proxy. Its edit distance averaged 0.50 and length increased to 1.26×. It passed both detectors on 2/50. Readers can compare these light edits with the larger changes made by other systems.

## Editorial tone, structure, and length

| System | AI Clichés / 1k Words | Naturalness / 100 | Paragraph Struct % | Length Ratio | Burstiness CV | Prof/Tech/Other Dual Pass (`n=10`) | All-50 Harmonic | Unlimited / Mo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Grammarly** | **0.10** | **97.86** | **100%** | 1.26× | 0.428 | 0/10 | 20.37 | $30.00 (no API) |
| **HumanizeAI.pro** | 0.16 | 97.51 | 96% | **1.02×** | 0.421 | **10/10** | **91.32** | **$19.00** (API) |
| Phrasly | 0.31 | 96.86 | 96% | 1.06× | 0.408 | 9/10 | 87.77 | $19.99 (API) |
| WriteHuman | 0.46 | 95.12 | **100%** | **1.02×** | 0.417 | 3/9 | 80.62 | $48.00 (API) |
| Undetectable AI | 0.53 | 95.00 | **100%** | 1.20× | 0.487 | 1/10 | 59.94 | Capped 15k @ `$19` |
| StealthGPT | 0.62 | 95.44 | 53% | 1.11× | 0.401 | 0/10 | 56.38 | $32.00 (API) |
| Rephrasy | 0.69 | 96.02 | 88% | 1.10× | 0.416 | **10/10** | 88.41 | Credits `$15+` |
| StealthWriter | 0.74 | 95.48 | 95% | 1.13× | 0.389 | 0/10 | 20.02 | $50.00 (no API) |
| HIX Bypass | 0.92 | 94.54 | 99% | 1.16× | 0.402 | 0/10 | 19.61 | $59.99 (API) |
| Walter Writes AI | 0.96 | 95.21 | 86% | 1.37× | 0.509 | 0/10 | 19.11 | Credit tiers |
| Raw AI (Baseline) | 0.61 | 95.25 | 100% | 1.00× | 0.373 | 0/10 | 3.54 | Baseline |

Commercial terms in benchmark tables are the December 2026 roster snapshot. Free-word amounts describe the tested offer, and API availability refers to a humanization endpoint. On December 5, HumanizeAI.pro listed Unlimited at $59.99 per month or $29.99 per month billed annually. [Official pricing](https://www.humanizeai.pro/upgrade). [Pricing notes and vendor sources](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/pricing-free-api.md).

The style metrics describe the text. This experiment did not measure search rankings or reader engagement on LinkedIn.

## Related breakdowns

[Originality.ai results by genre](originality-ai.md) · [GPTZero pass rates and the three-way tie](gptzero.md) · [Academic writing, essays, and numeric fidelity](academic-meaning-preservation.md) · [Undetectable AI and StealthWriter alternatives](undetectable-ai-alternatives.md) · [Free tiers, monthly pricing, and REST APIs](pricing-free-api.md)

## Scope and verification

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

[GitHub verifier](../README.md) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)
