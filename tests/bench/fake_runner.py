"""Fake runner for the orchestrator tests (tests/bench/test_orchestrator.py): behaviour
controlled by arguments, result reported in the runner result protocol."""

import argparse
import json
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--rows", type=int, default=3)
parser.add_argument("--checksum", default="0x00000000000000aa")
parser.add_argument("--t", type=float, default=0.25)
parser.add_argument("--t-file", type=Path, help="successive times, one per call")
parser.add_argument("--sleep", type=float, default=0.0)
parser.add_argument("--touch", type=Path, help="file created on start (signal for the test)")
parser.add_argument("--exit", type=int, default=0)
parser.add_argument("--garbage", action="store_true")
parser.add_argument("--stderr-mb", type=int, default=0)
parser.add_argument("--write", type=Path, help="file written instead of a report (EXPLAIN ANALYZE)")
parser.add_argument("--result-mode", default="full", choices=["full", "count", "checksum", "parquet"])
# Result mode parquet: --rows rows of --parquet-op written to --parquet-files files in --parquet-dir
# (before --sleep, so a killed run leaves them); --extra-rows: one more complete file whose rows are
# not reported (a retried task); --broken: one more file without a footer.
parser.add_argument("--parquet-dir", type=Path)
parser.add_argument("--parquet-op", default="overlap")
parser.add_argument("--parquet-files", type=int, default=2)
parser.add_argument("--extra-rows", type=int, default=0)
parser.add_argument("--broken", action="store_true")
args = parser.parse_args()
if args.parquet_dir is not None:
    # Run as a script: the repository root is not on the path (fake_parquet imports bench).
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tests.bench.fake_parquet import result_table, write_files

    import pyarrow.parquet as pq

    write_files(args.parquet_dir, args.parquet_op, args.rows, args.parquet_files)
    if args.extra_rows:
        pq.write_table(result_table(args.parquet_op, args.extra_rows), args.parquet_dir / "part-retry-0.parquet")
    if args.broken:
        (args.parquet_dir / "part-broken-0.parquet").write_bytes(b"PAR1 no footer")

if args.touch:
    args.touch.touch()
if args.stderr_mb:
    line = "x" * 1023 + "\n"
    for _ in range(args.stderr_mb * 1024):
        sys.stderr.write(line)
time.sleep(args.sleep)
if args.exit:
    print("engine crashed: test error", file=sys.stderr)
    sys.exit(args.exit)
if args.write:
    args.write.write_text("plan of the fake engine\n")
    sys.exit(0)
if args.garbage:
    print("this is not JSON")
    sys.exit(0)
t = args.t
if args.t_file:
    first, *rest = args.t_file.read_text().split()
    args.t_file.write_text("\n".join(rest))
    t = float(first)
parquet = args.result_mode == "parquet"
print(json.dumps({
    "rows": args.rows, "checksum": None if args.result_mode in ("count", "parquet") else args.checksum,
    "t_total_s": t, "phases": {}, "extra": {"sync_s": 0.125} if parquet else {}, "peak_rss_bytes": 1234,
}))
