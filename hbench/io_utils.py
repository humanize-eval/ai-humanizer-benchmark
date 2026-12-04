"""Shared I/O, hashing, environment loading, and Parquet export utilities."""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent.parent
CYCLES_DIR = ROOT / "cycles"
LEXICONS_DIR = ROOT / "lexicons"
TOOLS_META_PATH = ROOT / "tools_metadata.json"
CACHE_DIR = ROOT / "data_cache"


def load_env(path: Path | None = None) -> None:
    """Load key=value pairs from `.env` (does not overwrite already-set env vars)."""
    candidates = [path] if path else [ROOT / ".env", ROOT.parent / ".env"]
    for p in candidates:
        if p and p.exists():
            for raw in p.read_text(encoding="utf-8").splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ and v:
                    os.environ[k] = v


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            n += 1
    return n


def append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def load_tools_metadata() -> dict[str, dict[str, Any]]:
    data = json.loads(TOOLS_META_PATH.read_text(encoding="utf-8"))
    return {t["tool_id"]: t for t in data["tools"]}


def word_count(text: str) -> int:
    return len((text or "").split())


def write_parquet(path: Path, rows: list[dict[str, Any]]) -> bool:
    """Write a flat list of dicts to Apache Parquet if `pyarrow` is installed.

    Returns True if Parquet was written, False if skipped due to missing `pyarrow`.
    """
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        pq.write_table(pa.table({}), path)
        return True
    # Ensure consistent column set across all rows for HF Dataset Viewer stability
    cols = list(dict.fromkeys(k for r in rows for k in r.keys()))
    normalized = [{c: r.get(c) for c in cols} for r in rows]
    table = pa.Table.from_pylist(normalized)
    pq.write_table(table, path, compression="snappy")
    return True
