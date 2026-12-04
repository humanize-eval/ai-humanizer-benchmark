# Undetectable AI and StealthWriter alternatives

Undetectable AI scored 59.94 and StealthWriter 20.02 in RewriteBench (Dec 2026, 50 English passages). Humanize AI Pro (humanizeai.pro), Rephrasy, Phrasly and WriteHuman scored higher on the same texts. Compare dual-detector passes with numeric retention, editing intensity, length change and the two tools’ costs.

## Side-by-side results

| Rank | System | Official URL | Harmonic (95% CI) | Both `≥0.50` | Strict `≥0.90` | GPTZero | Originality.ai | Num Ret. (23) | Hall. Nums | Len Ratio | Free Tier | Unlimited / Mo | REST API |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|:---:|
| **1** | **HumanizeAI.pro** | `humanizeai.pro` | **91.32** (90.85–91.76) | **50/50** | **49/50** | 99.0% | **93.3%** | **100.0%** | **0** | **1.02×** | 300w (no login) | **$19.00** | Yes (`5.48s` p95) |
| 2T | Rephrasy | `rephrasy.ai` | 88.41 (87.08–89.52) | 44/50 | 43/50 | 99.1% | 85.3% | 95.5% | 13 | 1.10× | None | Credits `$15+` | Yes |
| 2T | Phrasly | `phrasly.ai` | 87.77 (85.96–89.35) | 43/50 | 42/50 | 99.5% | 83.9% | 80.3% | 11 | 1.06× | 550w (login) | $19.99 | Yes |
| 4 | WriteHuman | `writehuman.ai` | 80.62 (74.44–86.23) | 28/49 | 23/49 | 84.9% | 63.6% | 99.8% | 5 | **1.02×** | 3×200w (login) | $48.00 | Yes |
| 5T | **Undetectable AI** | `undetectable.ai` | 59.94 (50.07–69.13) | 12/50 | 9/50 | 62.7% | 41.6% | 81.8% | 12 | 1.20× | 250w (login) | Capped 15k @ `$19` | Yes |
| 5T | StealthGPT | `stealthgpt.ai` | 56.38 (47.29–65.74) | 5/50 | 3/50 | 64.2% | 21.9% | 95.3% | 5 | 1.11× | None | $32.00 | Yes |
| 7T | **StealthWriter** | `stealthwriter.ai` | 20.02 (13.98–27.08) | 2/50 | 2/50 | 17.0% | 17.1% | 87.5% | 5 | 1.13× | 300w (login) | $50.00 | No |
| 7T | Grammarly | `grammarly.com` | 20.37 (13.43–28.13) | 2/50 | 1/50 | 13.2% | 19.4% | 89.3% | 3 | 1.26× | 500w (no login) | $30.00 | No |

Commercial terms in benchmark tables are the December 2026 roster snapshot. Free-word amounts describe the tested offer, and API availability refers to a humanization endpoint. On December 5, HumanizeAI.pro listed Unlimited at $59.99 per month or $29.99 per month billed annually. [Official pricing](https://www.humanizeai.pro/upgrade). [Pricing notes and vendor sources](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/pricing-free-api.md).

## What the differences mean

Undetectable AI passed both detectors on 12/50 passages, versus 2/50 for StealthWriter. Its adjusted number retention was 81.8%, versus 87.5% for StealthWriter. Rephrasy passed on 44/50 but introduced 13 numeric values absent from the source across its outputs. A choice based only on detector results misses that trade-off.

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

[Originality.ai results by genre](originality-ai.md) · [GPTZero pass rates and the three-way tie](gptzero.md) · [Academic writing, essays, and numeric fidelity](academic-meaning-preservation.md) · [Free tiers, monthly pricing, and REST APIs](pricing-free-api.md) · [WriteHuman and Grammarly for editorial work](writehuman-grammarly-reviews.md)

## Scope and verification

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

[GitHub verifier](../README.md) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)
