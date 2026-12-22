"""Sail runner: a Spark Connect client connecting to the block's server
(bench/runners/sail_server.py); one scenario in a fresh process.

The query is that of engines/sail-genomics (`sail_genomics.build_query`): `mapInArrow` over the
probe input, every task computing its part with the native module on the shared kernels
(genomics-interval-kernels), the index built once per query in the server process. The indexed
side of overlap is the client's choice (`--overlap-side`, the variants `sail` and `sail_right`).

Result modes (`--result-mode`, as the other runners):
- `count`, `checksum` (result mode A): the result stays in the tasks; every task returns one row
  `{rows, checksum}`, the runner adds the rows up and the checksums modulo 2^64 (a u64 carried bit
  for bit as Spark's `long`); in `count` the checksum is not computed (null);
- `full`: every row of the result received and held, the checksum computed after the clock
  (`extra.checksum_s`);
- with `--stream` (the variant `sail_stream_py`): every row of the result is received while the
  tasks compute and dropped table by table - counted (`count`) or checksummed on arrival
  (`checksum`) - as ballista_flight_runner receives Ballista's stream; `extra.result_mode` is
  `stream-count` or `stream-checksum`, `extra.receiver` is `python`, `extra.transport` is
  `spark_connect` (Sail's driver and Spark Connect);
- with `--flight` (the variant `sail_flight_py`): the tasks send every row over Arrow Flight to a
  receiver in this process (bench/runners/flight_receiver.py, the receiver of ballista_flight_py;
  the transport of genomics-interval-kernels) while they compute, and Sail returns one summary row
  per task (`{rows, checksum = 0}`, `result="stream"` of sail_genomics); the rows are counted or
  checksummed on arrival and dropped; the received rows must equal the rows the tasks report.
  `extra.transport` is `flight`, `extra.streams` the streams received, `extra.tasks` the summary
  rows.

Time: from building the query to the last table received (with `--flight`: to the end of the
query - a task ends only after the receiver has consumed its stream - and no stream left open);
the program then holds only the count (or checksum) of the delivered rows; excluding session startup and
warm-up, and the loading of the native module (`prepare`, before the clock). The first RPC of a session is always `warm_up` (before the clock) — that is when Sail
starts the session's driver and workers. The tables come from `client.to_table_as_iterator`
(`sail_genomics.stream_tables`), the stream `toLocalIterator` uses, without converting to rows.
`phases.first_batch_s`: time to the first table; with `--stream` also `phases.last_batch_s`,
`extra.tables` and `extra.median_table_rows`; with `--flight` `phases.first_batch_s` and
`phases.last_batch_s` are the first and the last batch the receiver got. Peak memory: the client process; the server's peak
is measured by the orchestrator."""

from __future__ import annotations

import secrets
import statistics
import sys
import time
from pathlib import Path

from bench.checksum import Checksum, format_checksum
from bench.metrics import peak_rss, reset_peak_rss
from bench.parquet_out import timed_sync
from bench.runners.common import (
    add_result_mode, main_guard, parse_scenario, report_line, require_paths, scenario_parser,
)

PROG = "sail_runner"
OVERLAP_SIDES = ("smaller", "right")


def warm_up(spark) -> None:
    """The session's first query, before the clock: Sail starts the session's driver and workers
    at the first RPC (probe of 2026-10-02)."""
    spark.range(1).count()


def prepare() -> dict:
    """Before the clock: load the native module of sail-genomics (a large shared library with a
    tokio runtime and DataFusion) in this process, as the other runners load their engine before
    timing; the client uses it to choose the indexed side and the result schema. Returns its
    build information (recorded with the run)."""
    from sail_genomics import _native

    return _native.build_info()


def mode_a_summary(tables) -> tuple[int, int, int]:
    """Result mode A: (rows, checksum as u64, tasks) from the tasks' rows `{rows, checksum}`
    (`sail_genomics.mode_a_totals`: the checksums are u64 values carried as i64)."""
    import pyarrow as pa

    from sail_genomics import mode_a_totals

    table = pa.concat_tables(tables) if tables else None
    if table is None or table.num_rows == 0:
        return 0, 0, 0
    rows, checksum = mode_a_totals(table)
    return rows, checksum, table.num_rows


def run(op: str, left: Path, right: Path | None, cols: tuple[str, str, str], remote: str,
        result_mode: str, overlap_side: str, stream: bool, flight: bool = False,
        parquet_dir: Path | None = None) -> str:
    require_paths(left, right)
    if stream and flight:
        raise ValueError("--stream and --flight exclude each other")
    if result_mode == "parquet":
        if stream or flight:
            raise ValueError("--result-mode parquet delivers nothing: no --stream or --flight")
        return run_parquet(op, left, right, cols, remote, overlap_side, parquet_dir)
    if stream and result_mode not in ("count", "checksum"):
        raise ValueError(f"--stream takes the count or checksum of result mode A, not {result_mode!r}")
    if flight:
        return run_flight(op, left, right, cols, remote, result_mode, overlap_side)
    from pyspark.sql import SparkSession

    from sail_genomics import build_query, stream_tables

    query_result = "rows" if stream or result_mode == "full" else result_mode
    build = prepare()
    spark = SparkSession.builder.remote(remote).create()
    try:
        warm_up(spark)
        reset_peak_rss()
        t0 = time.perf_counter()
        df = build_query(spark, op, left, right, cols, result=query_result, overlap_side=overlap_side)
        tables, sizes = [], []
        checksum = Checksum(op) if stream and result_mode == "checksum" else None
        first_batch_s = last_batch_s = None
        for table in stream_tables(df):
            now = time.perf_counter() - t0
            first_batch_s = now if first_batch_s is None else first_batch_s
            last_batch_s = now
            if stream:
                sizes.append(table.num_rows)
                if checksum is not None:
                    checksum.update(table)
            else:
                tables.append(table)
        t_total_s = time.perf_counter() - t0
        peak_rss_bytes = peak_rss()  # before the checksum of mode full: its buffers do not inflate the peak
    finally:
        spark.stop()
    phases = {"first_batch_s": t_total_s if first_batch_s is None else first_batch_s}
    # As the other runners: the checksum time after the clock (0 when it is computed inside it, or
    # not at all) and the runner's mode.
    extra: dict = {
        "overlap_side": overlap_side, "result_mode": result_mode, "checksum_s": 0.0,
        "kernels_source": build["kernels_source"],
    }
    if stream:
        phases["last_batch_s"] = t_total_s if last_batch_s is None else last_batch_s
        extra.update({
            "result_mode": f"stream-{result_mode}", "receiver": "python", "transport": "spark_connect",
            "tables": len(sizes),
            "median_table_rows": statistics.median(sizes) if sizes else 0,
        })
        rows = sum(sizes)
        hex_checksum = checksum.hex() if checksum is not None else None
    elif result_mode == "full":
        t = time.perf_counter()
        full = Checksum(op)
        full.update_all(tables)
        extra["checksum_s"] = time.perf_counter() - t
        rows, hex_checksum = full.rows, full.hex()
    else:
        rows, value, tasks = mode_a_summary(tables)
        extra["tasks"] = tasks
        hex_checksum = format_checksum(value) if result_mode == "checksum" else None
    return report_line(
        rows=rows, checksum=hex_checksum, t_total_s=t_total_s, peak_rss_bytes=peak_rss_bytes,
        phases=phases, extra=extra,
    )


def run_parquet(op: str, left: Path, right: Path | None, cols: tuple[str, str, str], remote: str,
                overlap_side: str, parquet_dir: Path) -> str:
    """`--result-mode parquet`: every task writes its part of the result to its own Parquet file in
    `parquet_dir` (the kernels' `ResultParquetExec`) and returns one summary row; the clock stops
    with the last summary row - every file is closed by then. After the clock: `sync`
    (`extra.sync_s`); checksum null (the orchestrator reads the files back in validating runs)."""
    from pyspark.sql import SparkSession

    from sail_genomics import build_query, stream_tables

    build = prepare()
    spark = SparkSession.builder.remote(remote).create()
    try:
        warm_up(spark)
        reset_peak_rss()
        t0 = time.perf_counter()
        df = build_query(spark, op, left, right, cols, result="parquet", overlap_side=overlap_side,
                         parquet_dir=str(parquet_dir))
        tables = list(stream_tables(df))
        t_total_s = time.perf_counter() - t0
        peak_rss_bytes = peak_rss()
        # Right after the clock, as the other runners: releasing the session would give the kernel
        # time to write the files out first.
        sync_s = timed_sync()
    finally:
        spark.stop()
    rows, _, tasks = mode_a_summary(tables)
    return report_line(
        rows=rows, checksum=None, t_total_s=t_total_s, peak_rss_bytes=peak_rss_bytes,
        phases={"first_batch_s": t_total_s},
        extra={
            "overlap_side": overlap_side, "result_mode": "parquet", "checksum_s": 0.0,
            "kernels_source": build["kernels_source"], "tasks": tasks, "sync_s": sync_s,
        },
    )


def run_flight(op: str, left: Path, right: Path | None, cols: tuple[str, str, str], remote: str,
               result_mode: str, overlap_side: str) -> str:
    """`--flight`: the tasks send the result over Arrow Flight to a receiver in this process."""
    if result_mode not in ("count", "checksum"):
        raise ValueError(f"--flight takes the count or checksum of result mode A, not {result_mode!r}")
    from pyspark.sql import SparkSession

    from bench.runners.flight_receiver import FINISH_TIMEOUT_S, FlightReceiver
    from sail_genomics import build_query, stream_tables

    build = prepare()
    token = secrets.randbits(64)
    receiver = FlightReceiver(op, result_mode, token)
    spark = SparkSession.builder.remote(remote).create()
    try:
        warm_up(spark)
        reset_peak_rss()
        t0, t0_unix = time.perf_counter(), time.time()
        df = build_query(spark, op, left, right, cols, result="stream", stream=(receiver.url, token),
                         overlap_side=overlap_side)
        summary = list(stream_tables(df))
        if not receiver.wait_idle(FINISH_TIMEOUT_S):
            raise RuntimeError(f"streams still open {FINISH_TIMEOUT_S:.0f} s after the query ended")
        t_total_s = time.perf_counter() - t0
        peak_rss_bytes = peak_rss()
        if receiver.errors:
            raise RuntimeError("; ".join(receiver.errors))
        reported, _, tasks = mode_a_summary(summary)
        if receiver.rows != reported:
            raise RuntimeError(
                f"received {receiver.rows} rows, the tasks reported {reported} "
                "(a stream is missing, or a retried task sent its rows twice)"
            )
        streams = receiver.streams
        first, last = receiver.first_batch, receiver.last_batch
    finally:
        spark.stop()
        receiver.shutdown()
    since = lambda t: t_total_s if t is None else min(t - t0_unix, t_total_s)  # noqa: E731
    return report_line(
        rows=receiver.rows,
        checksum=None if receiver.checksum is None else receiver.checksum.hex(),
        t_total_s=t_total_s, peak_rss_bytes=peak_rss_bytes,
        phases={"first_batch_s": since(first), "last_batch_s": since(last)},
        extra={
            "overlap_side": overlap_side, "result_mode": f"stream-{result_mode}", "checksum_s": 0.0,
            "kernels_source": build["kernels_source"], "receiver": "python", "transport": "flight",
            "streams": streams, "tasks": tasks,
        },
    )


def main(argv: list[str] | None = None) -> int:
    parser = scenario_parser(PROG, "One scenario in Sail (external server); result: one JSON line.")
    parser.add_argument("--remote", required=True, help="server address, e.g. sc://127.0.0.1:50051")
    add_result_mode(parser)
    parser.add_argument(
        "--overlap-side", choices=OVERLAP_SIDES, default="smaller",
        help="indexed side of overlap: smaller (default) or right (always df2)",
    )
    delivery = parser.add_mutually_exclusive_group()
    delivery.add_argument(
        "--stream", action="store_true",
        help="receive every row through Spark Connect while the tasks compute (with --result-mode count or checksum)",
    )
    delivery.add_argument(
        "--flight", action="store_true",
        help="the tasks send every row over Arrow Flight to this runner (with --result-mode count or checksum)",
    )
    args = parse_scenario(parser, argv)
    return main_guard(PROG, lambda: run(
        args.op, args.left, args.right, args.cols, args.remote, args.result_mode, args.overlap_side, args.stream,
        args.flight, args.parquet_dir,
    ))


if __name__ == "__main__":
    sys.exit(main())
