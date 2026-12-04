"""Verify this draft and recompute its scores from the archived rewrites and detector readings."""
from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from hbench import corpus
from hbench.io_utils import read_jsonl
from hbench.scoring import score_cycle, verify_cycle

ROOT = Path(__file__).resolve().parent
CYCLE = "2026-12-clean50-draft"


def verify() -> None:
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Checksum mismatch for {name}")

    original = ROOT / "cycles" / CYCLE
    expected_scores = read_jsonl(original / "scores" / "scores.jsonl")
    expected_leaderboard = json.loads((original / "leaderboard.json").read_text())["leaderboard"]
    with tempfile.TemporaryDirectory() as working:
        corpus.CYCLES_DIR = Path(working) / "cycles"
        replica = corpus.cycle_dir(CYCLE)
        replica.mkdir(parents=True)
        for name in ("manifest.json", "corpus.jsonl"):
            shutil.copyfile(original / name, replica / name)
        shutil.copytree(original / "raw_outputs", replica / "raw_outputs")
        (replica / "scores").mkdir()
        shutil.copyfile(original / "scores" / "detectors.jsonl", replica / "scores" / "detectors.jsonl")
        rebuilt = score_cycle(CYCLE, fidelity_mode="lite")
        if read_jsonl(replica / "scores" / "scores.jsonl") != expected_scores:
            raise ValueError("The reproduced scores differ from the snapshot.")
        if rebuilt["leaderboard"] != expected_leaderboard or not verify_cycle(CYCLE)["ok"]:
            raise ValueError("The reproduced leaderboard or corpus hash differs from the snapshot.")
    print(f"Verified {rebuilt['n_corpus_docs']} passages, {len(expected_scores)} score rows and {len(expected_leaderboard)} leaderboard entries.")


if __name__ == "__main__":
    verify()
