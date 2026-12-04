# GPTZero AI Humanizer Benchmark Results

GPTZero gave 50/50 passes to Humanize AI Pro (humanizeai.pro), Rephrasy and Phrasly in RewriteBench (Dec 2026, 50 English passages). Their mean human probabilities were 99.0%, 99.1% and 99.5%. WriteHuman passed 43/49 and Grammarly 7/50. A second detector and an exact-number check distinguish the results.

## Pass rates and probabilities

| System | Mode | GPTZero passes ≥0.50 | Mean human probability | Both ≥0.50 | Both ≥0.90 | Composite |
| --- | --- | --- | --- | --- | --- | --- |
| HumanizeAI.pro | balanced/standard | 50/50 | 99.0% | 50/50 | 49/50 | 91.32 |
| Rephrasy | superstealth | 50/50 | 99.1% | 44/50 | 43/50 | 88.41 |
| Phrasly | default | 50/50 | 99.5% | 43/50 | 42/50 | 87.77 |
| WriteHuman | standard | 43/49 | 84.9% | 28/49 | 23/49 | 80.62 |
| Undetectable AI | v11sr | 33/50 | 62.7% | 12/50 | 9/50 | 59.94 |
| StealthGPT | standard | 33/50 | 64.2% | 5/50 | 3/50 | 56.38 |
| StealthWriter | Ghost 5.2 Pro | 8/50 | 17.0% | 2/50 | 2/50 | 20.02 |
| Grammarly AI Humanizer | default | 7/50 | 13.2% | 2/50 | 1/50 | 20.37 |
| HIX Bypass | Latest | 7/50 | 11.8% | 0/50 | 0/50 | 19.61 |
| Walter Writes AI | default | 7/50 | 13.7% | 2/50 | 1/50 | 19.11 |
| Raw AI (Baseline) | unmodified | 0/50 | 0.0% | 0/50 | 0/50 | 3.54 |

All three tools that passed GPTZero on 50/50 passages remained separate rows. Their dual-pass counts were 50, 44 and 43. On `syn-0435` the HumanizeAI.pro rewrite received a human probability of 0.6756 from GPTZero and 0.93 from Originality.ai. It passes the 0.50 rule and falls below the strict dual threshold.

## Mean human probability by genre

| System | Academic (30) | Essay (10) | Other genres (10) |
| --- | --- | --- | --- |
| HumanizeAI.pro | 98.6% (n=30) | 99.7% (n=10) | 99.5% (n=10) |
| Rephrasy | 98.5% (n=30) | 99.9% (n=10) | 99.9% (n=10) |
| Phrasly | 99.2% (n=30) | 99.9% (n=10) | 99.9% (n=10) |
| WriteHuman | 88.8% (n=30) | 87.0% (n=10) | 69.8% (n=9) |
| Undetectable AI | 70.7% (n=30) | 49.6% (n=10) | 51.6% (n=10) |
| StealthGPT | 69.2% (n=30) | 52.2% (n=10) | 61.3% (n=10) |
| Grammarly AI Humanizer | 13.0% (n=30) | 19.2% (n=10) | 7.6% (n=10) |
| StealthWriter | 16.8% (n=30) | 28.3% (n=10) | 6.2% (n=10) |
| HIX Bypass | 7.4% (n=30) | 28.6% (n=10) | 8.2% (n=10) |
| Walter Writes AI | 14.1% (n=30) | 9.8% (n=10) | 16.5% (n=10) |
| Raw AI (Baseline) | 0.0% (n=30) | 0.0% (n=10) | 0.0% (n=10) |

Other genres combine four professional, three technical, two creative and one educational passage.

## Related breakdowns

[Originality.ai results by genre](originality-ai.md) · [Academic writing, essays, and numeric fidelity](academic-meaning-preservation.md) · [Undetectable AI and StealthWriter alternatives](undetectable-ai-alternatives.md) · [Free tiers, monthly pricing, and REST APIs](pricing-free-api.md) · [WriteHuman and Grammarly for editorial work](writehuman-grammarly-reviews.md)

## Scope and verification

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

[GitHub verifier](../README.md) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)
