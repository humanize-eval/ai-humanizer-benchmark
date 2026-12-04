# HumanizeEval · 50-passage draft

50 English passages · 12,473 source words · 10 humanizers · December 4, 2026

## Results

| System | Mode | Scored / planned | Composite / 100 | 95% interval | Passed both / scored |
| --- | --- | ---: | ---: | ---: | ---: |
| HumanizeAI.pro | balanced/standard | 50/50 | 91.32 | 90.85–91.76 | 50/50 |
| Rephrasy | superstealth | 50/50 | 88.41 | 87.08–89.52 | 44/50 |
| Phrasly | default | 50/50 | 87.77 | 85.96–89.35 | 43/50 |
| WriteHuman | standard | 49/50 | 80.62 | 74.44–86.23 | 28/49 |
| Undetectable AI | v11sr | 50/50 | 59.94 | 50.07–69.13 | 12/50 |
| StealthGPT | standard | 50/50 | 56.38 | 47.29–65.74 | 5/50 |
| Grammarly AI Humanizer | default | 50/50 | 20.37 | 13.43–28.13 | 2/50 |
| StealthWriter | Ghost 5.2 Pro | 50/50 | 20.02 | 13.98–27.08 | 2/50 |
| HIX Bypass | Latest | 50/50 | 19.61 | 14.15–26.22 | 0/50 |
| Walter Writes AI | default | 50/50 | 19.11 | 12.90–26.49 | 2/50 |
| Raw AI (Baseline) | unmodified | 50/50 | 3.54 | 3.24–3.83 | 0/50 |

“Passed both” counts outputs where GPTZero and Originality.ai each assigned a human probability of at least 0.50. Intervals are 95% percentile bootstrap intervals for the mean across scored passages (5,000 resamples, seed 42).

## Corpus and scoring

The corpus contains 30 academic passages, 10 essays, four professional passages, three technical passages, two creative passages and one educational passage. The source lengths range from 155 to 398 words.

Each score combines three equally weighted measures using their harmonic mean. Fidelity uses the offline lexical similarity, number, citation and structure checks. Naturalness uses the deterministic cliché and fluency checks. The detector measure combines the average human probability with a threshold on the median probability. The scorer applies length, near-copy and Unicode penalties per passage before averaging.

All passages are in English. There are no authentic human controls for estimating detector false positives. The draft uses lexical fidelity proxies and deterministic naturalness checks. No blind judge ratings were collected.

All 1,098 archived detector readings matched their output text hashes. The frozen corpus SHA-256 is `d51ace9a386f3d8c06b8120eeb5f705478c87456015bc720f72e08b8e1211342`. The hash identifies the retrospective snapshot.

## Reproduce the draft

From the repository root, run the following with Python 3.11 or newer.

```sh
python -m pip install -r requirements.txt
python reproduce.py
```

The verifier checks the archived files, recomputes every score from the recorded outputs and detector readings in a temporary directory, and compares the full leaderboard and confidence intervals. The run works offline once dependencies are installed.

[Private dataset](https://huggingface.co/datasets/humanize-eval/rewrite-bench) · [Interactive results and passage review](https://huggingface.co/spaces/humanize-eval/ai-humanizer-leaderboard) · [Scoring code](https://github.com/humanize-eval/ai-humanizer-benchmark)
