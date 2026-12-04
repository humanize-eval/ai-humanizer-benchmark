# Next-cycle sampling and verification protocol

This is a design for the next benchmark cycle. The December 2026 English snapshot has its own fixed corpus and results.

## Freeze before any tool or detector runs

Draw 300 passages blind to outcomes and collect 50 authentic human-written controls. Set the source rights, eligibility, language, genre quotas, exclusions, detector versions, model modes and retry rules before drawing. Keep English results separately comparable. Define independent Spanish, Portuguese, German and French strata and report their actual denominators.

Create the manifest, publish a time-stamped SHA-256 commitment to its exact bytes and a random nonce, and retain the nonce until the protocol’s reveal date. Record the Git revision, sampling algorithm and seed. Freeze the controls and analysis plan in the same commitment.

## Run and report

Include QuillBot and the original roster. Pin versions and thresholds for the two commercial detectors and the open-source Binoculars and Fast-DetectGPT detectors. Randomize run order and record every planned observation, error and retry. Keep the unmodified AI baseline and authentic human references distinct.

Report human false positives with intervals, raw per-detector scores, dual and strict passes, numeric/citation retention, missing-output denominators and paired uncertainty by language. Publish the manifest and nonce, verify the original commitment, and run the offline scorer before archiving a permanent release.
