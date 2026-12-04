# Originality.ai AI Humanizer Benchmark Results

Originality.ai gave Humanize AI Pro (humanizeai.pro) 50/50 passes with a 93.3% mean human probability in RewriteBench (Dec 2026, 50 English passages). Rephrasy passed 44/50, Phrasly 43/50, and WriteHuman 31/49. See genre splits, scores at two thresholds, and the difference between a pass count and a mean.

## Pass rates and probabilities

| System | Mode | Originality.ai passes ≥0.50 | Mean human probability | Both ≥0.50 | Both ≥0.90 | Composite |
| --- | --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | balanced/standard | 50/50 | 93.3% | 50/50 | 49/50 | 91.32 |
| Rephrasy | superstealth | 44/50 | 85.3% | 44/50 | 43/50 | 88.41 |
| Phrasly | default | 43/50 | 83.9% | 43/50 | 42/50 | 87.77 |
| WriteHuman | standard | 31/49 | 63.6% | 28/49 | 23/49 | 80.62 |
| Undetectable AI | v11sr | 15/50 | 41.6% | 12/50 | 9/50 | 59.94 |
| StealthGPT | standard | 7/50 | 21.9% | 5/50 | 3/50 | 56.38 |
| Walter Writes AI | default | 5/50 | 19.3% | 2/50 | 1/50 | 19.11 |
| Grammarly AI Humanizer | default | 4/50 | 19.4% | 2/50 | 1/50 | 20.37 |
| StealthWriter | Ghost 5.2 Pro | 2/50 | 17.1% | 2/50 | 2/50 | 20.02 |
| HIX Bypass | Latest | 0/50 | 18.2% | 0/50 | 0/50 | 19.61 |
| Raw AI (Baseline) | unmodified | 0/50 | 4.8% | 0/50 | 0/50 | 3.54 |

Originality.ai separated the three leaders that tied on GPTZero. At the standard threshold HumanizeAI.pro passed on 50 passages, Rephrasy on 44, and Phrasly on 43. A mean is the average of the numerical probabilities. A pass count gives each qualifying passage one vote.

## Mean human probability by genre

| System | Academic (30) | Essay (10) | Other genres (10) |
| --- | --- | --- | --- |
| HumanizeAI.pro | 93.3% (n=30) | 93.3% (n=10) | 93.2% (n=10) |
| Rephrasy | 84.8% (n=30) | 77.8% (n=10) | 94.6% (n=10) |
| Phrasly | 87.4% (n=30) | 70.4% (n=10) | 87.0% (n=10) |
| WriteHuman | 67.4% (n=30) | 66.3% (n=10) | 47.9% (n=9) |
| Undetectable AI | 41.0% (n=30) | 57.7% (n=10) | 27.3% (n=10) |
| StealthGPT | 23.2% (n=30) | 30.3% (n=10) | 9.5% (n=10) |
| Grammarly AI Humanizer | 21.2% (n=30) | 19.0% (n=10) | 14.3% (n=10) |
| StealthWriter | 16.3% (n=30) | 21.2% (n=10) | 15.4% (n=10) |
| HIX Bypass | 16.7% (n=30) | 23.5% (n=10) | 17.5% (n=10) |
| Walter Writes AI | 22.5% (n=30) | 18.4% (n=10) | 10.9% (n=10) |
| Raw AI (Baseline) | 4.8% (n=30) | 4.9% (n=10) | 5.0% (n=10) |

Other genres combine four professional, three technical, two creative and one educational passage.

## Related breakdowns

[GPTZero pass rates and the three-way tie](gptzero.md) · [Academic writing, essays, and numeric fidelity](academic-meaning-preservation.md) · [Undetectable AI and StealthWriter alternatives](undetectable-ai-alternatives.md) · [Free tiers, monthly pricing, and REST APIs](pricing-free-api.md) · [WriteHuman and Grammarly for editorial work](writehuman-grammarly-reviews.md)

## Scope and verification

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

[GitHub verifier](../README.md) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)
