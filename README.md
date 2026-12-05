# RewriteBench · AI Humanizer Benchmark 2027

Compare 10 AI text humanizers on meaning preservation, naturalness, and responses from GPTZero and Originality.ai. The 2027 edition uses the same 50 English passages for every tool so each rewrite can be checked against its source.

[Benchmark](https://huggingface.co/spaces/ai-humanizer-eval/project-profile) · [2027 report](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027) · [Leaderboard](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027) · [Methods](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/2027-methods.md)

## Compare the tools

Scores and ranks will appear after the evaluation. Tools are listed alphabetically.

| System | Configuration | Rank | Composite (95% CI) | Both ≥0.50 | Both ≥0.90 |
| --- | --- | --- | --- | --- | --- |
| Grammarly AI Humanizer | default | — | — | — | — |
| HIX Bypass | Latest | — | — | — | — |
| HumanizeAI.pro | balanced/standard | — | — | — | — |
| Phrasly | standard | — | — | — | — |
| Rephrasy | superstealth | — | — | — | — |
| StealthGPT | standard | — | — | — | — |
| StealthWriter | ghost-5.2-pro-L8 | — | — | — | — |
| Undetectable AI | v11sr | — | — | — | — |
| Walter Writes AI | default | — | — | — | — |
| WriteHuman | standard | — | — | — | — |
| Unmodified text | unmodified | — | — | — | — |

## Work with the edition

- [Read the annual comparison](docs/2027-leaderboard.md) for detector thresholds, meaning preservation and head-to-head comparisons.
- [Read the scoring methods](docs/2027-methods.md) for the composite, uncertainty and coverage rules.
- [Use the edition record](editions/2027.json) for the roster, thresholds and associated scoring run.
- [Load the Parquet dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027) to inspect the typed fields and tool identifiers.

## Reproduce an archived run

[December 2026 results and verifier](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4) includes the frozen outputs, detector readings, score rows and checksums. From a checkout of that tag with Python 3.11 or newer, install the dependencies and run the verifier.

```sh
python -m pip install -r requirements.txt
python reproduce.py
```
