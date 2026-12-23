"""datafusion-distributed through the benchmark's engine (bench/engines.py): the engine's own processes
and commands on the test dataset, the results checked with the rules of the benchmark - the runner
protocol, the row count and checksum of polars-bio, the files of the write Parquet variant.

A missing binary is an ERROR, not a skip. Build:
cd engines/datafusion-distributed-genomics && CARGO_BUILD_JOBS=1 cargo build --bins
"""

from __future__ import annotations

import subprocess

import pytest

from bench import engines, parquet_out
from bench.checksum import checksum_rows, format_checksum
from bench.config import DFD_VARIANTS, Scenario
from bench.cpus import read_layout
from bench.ops import OPS, UNARY_OPS
from bench.validity import parse_report


@pytest.fixture(scope="module", params=[
    pytest.param(1, marks=pytest.mark.parallelism(1)), pytest.param(2, marks=pytest.mark.parallelism(2)),
])
def started(request, tmp_path_factory):
    """Every variant at P, on running workers: variant -> engine."""
    running = {}
    try:
        for variant in DFD_VARIANTS:
            tmp = tmp_path_factory.mktemp(f"{variant}_p{request.param}")
            engine = engines.make_engine(
                variant, request.param, layout=read_layout(), data_root=tmp, log_dir=tmp / "logs", profile="debug",
            )
            engine.start()
            running[variant] = engine
        yield running
    finally:
        for engine in running.values():
            engine.stop()


def run(engine, op: str, dirs, monkeypatch, result_mode: str, parquet_dir=None) -> dict:
    left, right = dirs
    monkeypatch.setattr(engines, "resolve", lambda data, root: (left, None if op in UNARY_OPS else right))
    scenario = Scenario(op, "1" if op in UNARY_OPS else "1-2")
    command = engine.command(scenario, result_mode, parquet_dir=parquet_dir)
    done = subprocess.run(command.argv, env=command.env, cwd=command.cwd, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    # In mode parquet the runner reports no checksum, as in mode count.
    return parse_report(done.stdout, "count" if parquet_dir else result_mode)


@pytest.mark.parametrize("op", OPS)
def test_dfd_variants_match_the_reference(op, started, parquet_dirs, parquet_expected, monkeypatch, tmp_path):
    want = parquet_expected[op]
    want_checksum = format_checksum(checksum_rows(op, want.elements()))
    engine = started["datafusion_distributed"]
    mark = engine.log_mark()
    checked = run(engine, op, parquet_dirs, monkeypatch, "checksum")
    assert (checked["rows"], checked["checksum"]) == (want.total(), want_checksum)
    assert run(engine, op, parquet_dirs, monkeypatch, "count")["rows"] == want.total()
    # The index is built on a worker, in a process of the engine: its log has the time.
    assert ("index_build_s" in engine.log_metrics(mark)) == (op not in UNARY_OPS)

    for variant in ("datafusion_distributed_broadcast", "datafusion_distributed_broadcast_hosts"):
        broadcast = started[variant]
        mark = broadcast.log_mark()
        checked = run(broadcast, op, parquet_dirs, monkeypatch, "checksum")
        assert (checked["rows"], checked["checksum"]) == (want.total(), want_checksum)
        metrics = broadcast.log_metrics(mark)
        if op in UNARY_OPS:
            assert metrics == {}
            continue
        assert set(metrics) == {"index_build_s", "index_receive_s", "index_network_copies"}
        if variant.endswith("_hosts"):
            # Every worker its own copy; the one that built the index does not send it to itself.
            assert metrics["index_network_copies"] == broadcast.parallelism - 1

    writer = started["datafusion_distributed_parquet"]
    out = tmp_path / "out"
    out.mkdir()
    written = run(writer, op, parquet_dirs, monkeypatch, "count", parquet_dir=out)
    files = parquet_out.inspect(op, out, checksum=True)
    tasks = max(writer.parallelism, engines.DFD_MIN_TASKS)
    assert files["files"] == (1 if op in UNARY_OPS else tasks)
    assert written["rows"] == files["rows"] == want.total()
    assert files["checksum"] == want_checksum
    assert written["extra"]["result_mode"] == "parquet" and written["extra"]["sync_s"] >= 0
    assert all(e.dead() == [] for e in started.values())
