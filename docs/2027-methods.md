# How RewriteBench scores the 2027 AI humanizer benchmark

The comparison covers 10 humanizers and an unmodified-text reference on 50 English passages. Each tool receives the same inputs. The edition record identifies each system and its intended configuration.

## Composite score

For each passage, the verifier combines fidelity, naturalness, and detector response with an equal-weight harmonic mean. It applies the recorded stability and integrity penalties before averaging over scored passages. Fidelity and naturalness are automated measures. Passage-level checks provide the context for changes in meaning, citations and numbers.

## Detector thresholds and coverage

GPTZero and Originality.ai return separate probabilities for a rewrite. A pass at 0.50 requires both values to reach 0.50 on that same text. A strict pass uses 0.90 on both. An output with probabilities 0.95 and 0.72 clears only the first threshold.

Each pass fraction uses the number of rewrites with two usable detector readings. Coverage records the number of planned and scored passages separately. Missing readings stay missing. A detector probability measures the response of a particular detector to a particular text.

## Uncertainty and comparisons

The scorer resamples passages 5,000 times to estimate a 95% percentile interval for each tool’s mean composite. For a head-to-head comparison, use the passages both tools returned and calculate the difference on each pair. Keep the number of shared passages beside the result. The rank labels preserve ties assigned by the scorer.

## Reproducing a result

Use the cycle identifier, scoring timestamp, corpus checksum, tool mode and detector records that accompany a scored run. Join observations by tool and passage, and retain the detector name when pivoting readings. Read the unchanged source next to a rewrite before interpreting an unusually high or low fidelity score.

[Edition record](https://github.com/humanize-eval/ai-humanizer-benchmark/blob/main/editions/2027.json) · [Scoring code](https://github.com/humanize-eval/ai-humanizer-benchmark/tree/main/hbench) · [2027 dataset](https://huggingface.co/datasets/ai-humanizer-eval/ai-humanizer-benchmark-2027)
