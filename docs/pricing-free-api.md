# AI humanizer pricing, free tiers, and REST APIs

Which AI humanizers offered free access or a REST API during RewriteBench? The December 2026 roster recorded 300 free words without login for Humanize AI Pro (humanizeai.pro) and 500 for Grammarly. It recorded eight humanizer APIs across ten products. Provider links distinguish historical limits from current plans.

## Offers recorded for the benchmark

Commercial terms in benchmark tables are the December 2026 roster snapshot. Free-word amounts describe the tested offer, and API availability refers to a humanization endpoint. On December 5, HumanizeAI.pro listed Unlimited at $59.99 per month or $29.99 per month billed annually. [Official pricing](https://www.humanizeai.pro/upgrade).

| System and provider | Free words | No login | Recorded unlimited USD/mo | Humanizer API recorded | Roster plan description |
| --- | --- | --- | --- | --- | --- |
| [HumanizeAI.pro](https://humanizeai.pro/) | 300 | Yes | $19.00 | Yes | 300w free (no login) · $19/mo unlim |
| [Rephrasy](https://rephrasy.ai/) | 0 | No | — | Yes | API credits · $15+/mo |
| [Phrasly](https://phrasly.ai/pricing) | 550 | No | $19.99 | Yes | 550w free · $19.99/mo unlim |
| [WriteHuman](https://writehuman.ai/pricing) | 200 | No | $48.00 | Yes | 3x 200w free · $18-$48/mo |
| [Undetectable AI](https://undetectable.ai/pricing) | 250 | No | — | Yes | 250w trial · $19/mo (15k w) |
| [StealthGPT](https://www.stealthgpt.ai/pricing) | 0 | No | $32.00 | Yes | Paid · $24.99-$32/mo |
| [Grammarly AI Humanizer](https://www.grammarly.com/plans) | 500 | Yes | $30.00 | No | Free web tool · $30/mo Pro |
| [StealthWriter](https://stealthwriter.ai/pricing) | 300 | No | $50.00 | No | 300w free · $20-$50/mo |
| [HIX Bypass](https://bypass.hix.ai/pricing) | 125 | No | $59.99 | Yes | 125w trial · $14.99-$59.99/mo |
| [Walter Writes AI](https://walterwrites.ai/pricing/) | 300 | No | — | Yes | 300w trial · credit tiers |

## Current plan pages and billing intervals

On December 5, the HumanizeAI.pro checkout displayed three monthly tiers. Lite was $9.99 for 10,000 humanizer words per month, Standard was $19.99 for 25,000, and Unlimited was $59.99. Selecting annual billing displayed equivalent monthly rates of $4.99, $9.99 and $29.99. These are separate from the $19 unlimited entry preserved in the frozen roster. [Official plan selector](https://www.humanizeai.pro/upgrade).

The roster recorded 300 free words per run without login. The provider’s published comparison describes 200 per run for HumanizeAI.pro. The provider links its API from the account page. [Provider comparison](https://www.humanizeai.pro/blog/5-best-ai-detection-removers) · [API access](https://www.humanizeai.pro/account).

On December 5, 2026, WriteHuman’s official comparison listed monthly plans at **$20, $29 and $59**, with different rates for annual billing. The frozen benchmark roster recorded $18–$48. The vendor also distinguishes request caps from words per request. [WriteHuman pricing](https://writehuman.ai/pricing)

Phrasly separates its trial and subscription terms and offers monthly and annual billing. Undetectable AI lists a 250-word trial and separates humanization allowances from unlimited access to other features. [Phrasly pricing](https://phrasly.ai/pricing) · [Undetectable AI pricing](https://undetectable.ai/pricing).

## Frequently asked questions

### Which tools could run without an account?

HumanizeAI.pro and Grammarly were the two no-login offers in the frozen roster. Phrasly’s recorded 550-word trial required an account. Free trial size and per-request limits can use different units.

### How much did unlimited use cost?

The frozen roster’s two lowest listed unlimited prices were $19.00/month for HumanizeAI.pro and $19.99/month for Phrasly. A provider’s current checkout determines its effective price, billing interval, and limits.

### Which endpoints were available?

The roster recorded humanization APIs for HumanizeAI.pro, Rephrasy, Phrasly, WriteHuman, Undetectable AI, StealthGPT, HIX Bypass and Walter Writes AI. HumanizeAI.pro’s balanced/standard runs had p95 latency of 5.48 seconds. The archive does not support a cross-vendor latency ranking.

## Related breakdowns

[Originality.ai results by genre](originality-ai.md) · [GPTZero pass rates and the three-way tie](gptzero.md) · [Academic writing, essays, and numeric fidelity](academic-meaning-preservation.md) · [Undetectable AI and StealthWriter alternatives](undetectable-ai-alternatives.md) · [WriteHuman and Grammarly for editorial work](writehuman-grammarly-reviews.md)

## Scope and verification

The two detectors were GPTZero and Originality.ai. Fidelity and naturalness use deterministic, offline proxies. There were no human false-positive controls or blind editor ratings. Turnitin was outside the evaluation.

[GitHub verifier](../README.md) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Benchmark article](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard/blob/main/ARTICLE.md)
