"""The result files of the write Parquet variants (result mode parquet).

- The writer settings of the polars-bio runner: those of genomics-interval-kernels
  (`result_parquet::result_writer_properties`, which Ballista and Sail write with): snappy and
  row groups of 1,048,576 rows; the rest are DataFusion's defaults in both (dictionary encoding,
  pages of 1 MiB and 20,000 rows, format 1.0, page statistics, the Arrow schema in the metadata).
- What the footers of a run's files say: rows, files, bytes and the physical schema (read after
  the clock; only the footers, not the data).
- The checksum of the rows read back from the files (bench/checksum.py), batch by batch.
- The time of `sync`, which the runners take right after the clock: the time to the disk.
- `inspect`: the orchestrator's check of a run's files, in a process of its own
  (`python -m bench.parquet_out OP DIR [--checksum]`), so that the memory of reading hundreds of
  millions of rows back does not stay in the orchestrator, beside the engines, for the rest of the
  series.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from bench.checksum import Checksum
from bench.ops import KEY_COLUMNS

PARQUET_COMPRESSION = "snappy"
PARQUET_ROW_GROUP_ROWS = 1_048_576
#: Rows per batch when the files are read back for the checksum: the memory stays bounded.
READ_BATCH_ROWS = 65_536
REPO = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class FooterStats:
    """The files of a run: their rows, number and bytes, and the physical schema of the first file
    (`name:PHYSICAL/logical/required|optional,...`; empty without files) - to be the same in every
    variant of a scenario."""

    rows: int
    files: int
    bytes: int
    schema: str


def parquet_files(directory: Path) -> list[Path]:
    return sorted(Path(directory).glob("*.parquet"))


def _column_type(column) -> str:
    """`name:PHYSICAL/logical/required|optional` of a Parquet column (optional: a nullable column,
    which carries definition levels)."""
    nullable = "optional" if column.max_definition_level > 0 else "required"
    return f"{column.name}:{column.physical_type}/{column.logical_type}/{nullable}"


def footer_stats(directory: Path) -> FooterStats:
    files = parquet_files(directory)
    rows = size = 0
    schema = ""
    for i, path in enumerate(files):
        metadata = pq.read_metadata(path)
        rows += metadata.num_rows
        size += path.stat().st_size
        if i == 0:
            columns = metadata.schema
            schema = ",".join(_column_type(columns.column(k)) for k in range(len(columns)))
    return FooterStats(rows=rows, files=len(files), bytes=size, schema=schema)


def _plain_strings(batch: pa.RecordBatch) -> pa.RecordBatch:
    """View and large strings as `string`: the checksum takes the text, not its layout (Ballista's
    files keep the Arrow schema of its `Utf8View` columns)."""
    if not any(pa.types.is_string_view(t) or pa.types.is_large_string(t) for t in batch.schema.types):
        return batch
    columns = [
        c.cast(pa.string()) if pa.types.is_string_view(c.type) or pa.types.is_large_string(c.type) else c
        for c in batch.columns
    ]
    return pa.RecordBatch.from_arrays(columns, names=batch.schema.names)


def file_checksum(op: str, directory: Path) -> str:
    """The checksum (bench/checksum.py) of every row of the files, read back in batches."""
    checksum = Checksum(op)
    columns = list(KEY_COLUMNS[op])
    for path in parquet_files(directory):
        for batch in pq.ParquetFile(path).iter_batches(batch_size=READ_BATCH_ROWS, columns=columns):
            checksum.update(_plain_strings(batch))
    return checksum.hex()


def timed_sync() -> float:
    """`sync` (every dirty page of the system to the disk) and its time in seconds."""
    t = time.perf_counter()
    os.sync()
    return time.perf_counter() - t


def inspect(op: str, directory: Path, *, checksum: bool) -> dict:
    """The files of a run, read in another process: `{rows, files, bytes, schema, checksum}`
    (`checksum` None unless asked for). ValueError with the reason when a file cannot be read."""
    command = [sys.executable, "-m", "bench.parquet_out", op, str(directory), *(["--checksum"] if checksum else [])]
    result = subprocess.run(command, capture_output=True, text=True, cwd=REPO)
    if result.returncode < 0:
        # Not the files: the reader itself (e.g. the OOM killer next to an engine's processes).
        raise ValueError(f"the reader was killed by signal {-result.returncode}")
    if result.returncode != 0:
        lines = [line for line in result.stderr.splitlines() if line.strip()]
        raise ValueError(lines[-1] if lines else f"exit code {result.returncode}")
    return json.loads(result.stdout)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="bench.parquet_out", description=inspect.__doc__)
    parser.add_argument("op")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--checksum", action="store_true")
    args = parser.parse_args(argv)
    try:
        info = dataclasses.asdict(footer_stats(args.directory))
        info["checksum"] = file_checksum(args.op, args.directory) if args.checksum else None
    except Exception as e:  # noqa: BLE001 - e.g. a file without its footer: reported, the run is invalid
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 1
    print(json.dumps(info))
    return 0


if __name__ == "__main__":
    sys.exit(main())
