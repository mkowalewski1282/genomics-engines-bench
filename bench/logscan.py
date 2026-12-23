"""Counters taken from the engine process logs for the duration of one run.

The orchestrator records the log sizes before a run (`mark`) and after the run reads only the
appended text (`text_since`): the number of Sail session workers and, in the engines whose workers
log it, the time an index was built in and the time a broadcast index was received in."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

#: Session worker start in the Sail 0.7.2 server log (tests/test_sail_runner.py).
WORKER_READY = re.compile(r"worker (\d+) server is ready")
#: Line logged by the task that built the index of a query (genomics-interval-kernels,
#: indexed_probe.rs, index_build.rs).
INDEX_BUILT = re.compile(r"index_build_ms=(\d+) index_rows=\d+ index_bytes=\d+")
#: Index mode broadcast: line of the task that received the index and wrote it to the file of its host
#: (index_build.rs), from the first chunk to the checked file.
INDEX_RECEIVED = re.compile(r"index_receive_ms=(\d+) index_bytes=\d+")


def mark(paths: Iterable[Path]) -> dict[Path, int]:
    """Current file sizes (a missing file → 0)."""
    return {Path(p): (Path(p).stat().st_size if Path(p).exists() else 0) for p in paths}


def text_since(mark: dict[Path, int]) -> str:
    """Text appended to the files since `mark`; a file shorter than the recorded offset (replaced
    or truncated) is read from the start."""
    parts = []
    for path, offset in mark.items():
        if not path.exists():
            continue
        if path.stat().st_size < offset:
            offset = 0
        with path.open("rb") as f:
            f.seek(offset)
            parts.append(f.read().decode("utf-8", errors="replace"))
    return "".join(parts)


def sail_workers(text: str) -> int:
    return len(set(WORKER_READY.findall(text)))


def index_build_s(text: str) -> float | None:
    """Index build time of the run in seconds: the longest of the builds (mode shared: one,
    mode local: one per executor); None when no executor built an index."""
    builds = [int(ms) for ms in INDEX_BUILT.findall(text)]
    return max(builds) / 1000 if builds else None


def index_receive_s(text: str) -> float | None:
    """Time in which the broadcast index of the run was received, in seconds; None without one."""
    received = [int(ms) for ms in INDEX_RECEIVED.findall(text)]
    return max(received) / 1000 if received else None
