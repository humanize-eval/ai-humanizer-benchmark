# Academic AI humanizers and meaning preservation

A rewrite can keep its sentence structure and still lose a year, an age or a section number. RewriteBench’s December 2026 English sample includes 30 academic passages, of which 15 contain source numbers. These checks let a reader inspect a concrete change alongside the aggregate fidelity score.

## The denominator changes the result

| System | Adjusted retention on 15 academic passages | Adjusted retention on all 23 number-bearing passages |
| --- | --- | --- |
| HumanizeAI.pro | 100.0% | 100.0% |
| WriteHuman | 99.7% | 99.8% |
| Grammarly | 99.1% | 89.3% |
| Rephrasy | 99.7% | 95.5% |
| Phrasly | 85.4% | 80.3% |

## A citation in context

Passage `syn-0603` contains seven numeric identifiers spanning statutes, sections, ages and a decision year. HumanizeAI.pro and Rephrasy retained all seven and added no figures. Phrasly retained six and omitted the year 1903. Undetectable AI omitted the age 18 and introduced seven numeric values in appended reporter references. This comparison checks agreement with the passage. It does not authenticate the legal citations.

## Inspect the seven identifiers

The archive records 1872, 11, 3, 1875, 18, 21 and 1903 in the source. Look up `syn-0603`, compare each output with the source, and distinguish a missing original value from a figure introduced by the rewrite. [Passage explorer](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [All academic systems and essay results](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/docs/academic-meaning-preservation.md).

## What qualifies as fidelity

The December 2026 pilot covers 12,473 words across 50 English passages. Thirty were academic, ten were essays, four professional, three technical, two creative and one educational. Percentages and intervals describe this fixed sample. The design included no human-written controls or blind editor ratings. The score also uses text- and entity-level features. A qualified reader must assess whether an argument or legal proposition retained its meaning.

## Data and methods

[Source data](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark) · [Interactive leaderboard](https://huggingface.co/spaces/ai-humanizer-eval/ai-humanizer-leaderboard) · [Versioned verifier](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/v2026.12-clean50-draft.4) · [Annual report](https://huggingface.co/spaces/best-ai-humanizer-2027-benchmark/ai-humanizer-benchmark-2027/blob/main/best-ai-humanizer-2027.md).
