"""Result files of a fake write Parquet run (tests/bench/fake_runner.py) and their checksum."""

from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from bench.checksum import Checksum
from bench.ops import OUTPUT_COLUMNS


def result_table(op: str, rows: int, offset: int = 0) -> pa.Table:
    """`rows` rows of `op`'s normalized schema: chromosome `chr1`, numbers offset, offset + 1, ..."""
    columns = {}
    for name in OUTPUT_COLUMNS[op]:
        if name.startswith("chrom"):
            columns[name] = pa.array(["chr1"] * rows, pa.string())
        else:
            columns[name] = pa.array(range(offset, offset + rows), pa.int64())
    return pa.table(columns)


def write_files(directory: Path, op: str, rows: int, files: int, prefix: str = "part-fake") -> None:
    """The rows split over `files` files (the last ones may be empty)."""
    per_file = -(-rows // files) if files else 0
    for k in range(files):
        start = min(k * per_file, rows)
        stop = min(start + per_file, rows)
        pq.write_table(result_table(op, stop - start, start), directory / f"{prefix}-{k}.parquet")


def checksum(op: str, rows: int) -> str:
    c = Checksum(op)
    c.update(result_table(op, rows))
    return c.hex()
