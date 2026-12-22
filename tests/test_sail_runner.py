"""Sail as a separate server process (local-cluster, P workers) and a client runner on the
shared kernels: the result agrees with polars-bio in result mode A, in mode full and streamed,
and the protocol is the same as in bench_client."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from bench import checksum as cs, logscan
from bench.ops import OPS, UNARY_OPS
from bench.procutil import free_port, wait_for_port
from bench.runners.sail_server import sail_env
from tests.parquet_fixture import write_parts

REPO = Path(__file__).resolve().parent.parent
PROTOCOL_KEYS = {"rows", "checksum", "t_total_s", "phases", "extra", "peak_rss_bytes"}


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    port = free_port()
    log = tmp_path_factory.mktemp("sail_server") / "server.log"
    with log.open("w") as f:
        proc = subprocess.Popen(
            [sys.executable, "-m", "bench.runners.sail_server", "--port", str(port)],
            cwd=REPO, env={**os.environ, **sail_env(2)}, stdout=f, stderr=subprocess.STDOUT,
        )
    try:
        wait_for_port(port, proc, name="sail_server", log=log)
        yield SimpleNamespace(url=f"sc://127.0.0.1:{port}", log=log)
    finally:
        proc.terminate()
        proc.wait(timeout=30)


def run_runner(args: list[str], timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "bench.runners.sail_runner", *args],
        cwd=REPO, capture_output=True, text=True, timeout=timeout,
    )


def scenario_args(op, a, b) -> list[str]:
    args = ["--op", op, "--left", str(a)]
    return args if op in UNARY_OPS else [*args, "--right", str(b)]


def report(r: subprocess.CompletedProcess) -> dict:
    assert r.returncode == 0, f"exit code {r.returncode}\nstderr:\n{r.stderr[-3000:]}"
    lines = r.stdout.strip().splitlines()
    assert len(lines) == 1, f"stdout must be one JSON line, got:\n{r.stdout}"
    return json.loads(lines[0])


def test_sail_env_for_parallelism_3():
    assert sail_env(3) == {
        "SAIL_MODE": "local-cluster",
        "SAIL_CLUSTER__WORKER_INITIAL_COUNT": "3",
        "SAIL_CLUSTER__WORKER_TASK_SLOTS": "1",
        "SAIL_CLUSTER__WORKER_MAX_IDLE_TIME_SECS": "86400",
        "SAIL_EXECUTION__DEFAULT_PARALLELISM": "3",
        "SAIL_EXECUTION__BATCH_SIZE": "65536",
    }


def expected_report(op, expected) -> tuple[int, str]:
    return sum(expected.values()), cs.format_checksum(cs.checksum_rows(op, expected.elements()))


@pytest.mark.parametrize("op", OPS)
def test_mode_a_matches_polars_bio(op, server, parquet_dirs, parquet_expected):
    """Result mode A: the tasks' rows added up, the checksums read back as u64 and added."""
    got = report(run_runner([*scenario_args(op, *parquet_dirs), "--remote", server.url, "--result-mode", "checksum"]))
    assert set(got) == PROTOCOL_KEYS
    assert (got["rows"], got["checksum"]) == expected_report(op, parquet_expected[op])
    assert got["extra"]["tasks"] >= 1 and got["extra"]["overlap_side"] == "smaller"
    assert got["extra"]["kernels_source"].startswith("git:")
    assert 0 < got["phases"]["first_batch_s"] <= got["t_total_s"]
    assert got["peak_rss_bytes"] > 10 * 2**20


@pytest.mark.parametrize("op", OPS)
def test_count_mode_reports_rows_without_checksum(op, server, parquet_dirs, parquet_expected):
    got = report(run_runner([*scenario_args(op, *parquet_dirs), "--remote", server.url, "--result-mode", "count"]))
    assert got["rows"] == sum(parquet_expected[op].values()) and got["checksum"] is None


@pytest.mark.parametrize("op", OPS)
def test_full_mode_matches_polars_bio(op, server, parquet_dirs, parquet_expected):
    got = report(run_runner([*scenario_args(op, *parquet_dirs), "--remote", server.url]))
    assert (got["rows"], got["checksum"]) == expected_report(op, parquet_expected[op])
    assert got["extra"]["checksum_s"] > 0


@pytest.mark.parametrize("result_mode", ["count", "checksum"])
@pytest.mark.parametrize("op", ["overlap", "merge"])
def test_stream_counts_or_checksums_every_table(op, result_mode, server, parquet_dirs, parquet_expected):
    """sail_stream_py: every row streamed to the runner and counted or checksummed on arrival."""
    args = [*scenario_args(op, *parquet_dirs), "--remote", server.url, "--result-mode", result_mode, "--stream"]
    got = report(run_runner(args))
    rows, checksum = expected_report(op, parquet_expected[op])
    assert got["rows"] == rows
    assert got["checksum"] == (checksum if result_mode == "checksum" else None)
    assert got["extra"]["result_mode"] == f"stream-{result_mode}" and got["extra"]["receiver"] == "python"
    assert got["extra"]["tables"] >= 1 and got["extra"]["median_table_rows"] > 0
    assert 0 < got["phases"]["first_batch_s"] <= got["phases"]["last_batch_s"] <= got["t_total_s"]


@pytest.mark.parametrize("result_mode", ["count", "checksum"])
@pytest.mark.parametrize("op", OPS)
def test_flight_delivers_every_row_like_mode_a(op, result_mode, server, parquet_dirs, parquet_expected):
    """sail_flight_py: every row sent by the tasks over Arrow Flight to the runner's receiver,
    counted or checksummed on arrival; the same rows and checksum as result mode A."""
    args = [*scenario_args(op, *parquet_dirs), "--remote", server.url, "--result-mode", result_mode, "--flight"]
    got = report(run_runner(args))
    assert set(got) == PROTOCOL_KEYS
    rows, checksum = expected_report(op, parquet_expected[op])
    assert got["rows"] == rows
    assert got["checksum"] == (checksum if result_mode == "checksum" else None)
    extra = got["extra"]
    assert extra["result_mode"] == f"stream-{result_mode}" and extra["receiver"] == "python"
    assert extra["transport"] == "flight" and extra["streams"] >= 1
    assert 0 < got["phases"]["first_batch_s"] <= got["phases"]["last_batch_s"] <= got["t_total_s"]


def test_flight_and_stream_exclude_each_other(server, parquet_dirs):
    r = run_runner([*scenario_args("overlap", *parquet_dirs), "--remote", server.url, "--result-mode", "count",
                    "--stream", "--flight"])
    assert r.returncode != 0


def test_overlap_side_right_gives_the_same_result(server, parquet_dirs, parquet_expected):
    args = [*scenario_args("overlap", *parquet_dirs), "--remote", server.url, "--result-mode", "checksum"]
    got = report(run_runner([*args, "--overlap-side", "right"]))
    assert (got["rows"], got["checksum"]) == expected_report("overlap", parquet_expected["overlap"])
    assert got["extra"]["overlap_side"] == "right"


def test_sail_runner_mode_a_sums_bits_as_u64():
    """Two task rows whose u64 checksums are >= 2^63 arrive as negative longs; the runner adds
    them as u64 values, modulo 2^64."""
    import pyarrow as pa

    from bench.runners.sail_runner import mode_a_summary

    a, b = 2**63 + 5, 2**64 - 7
    table = pa.table({"rows": pa.array([3, 4], pa.int64()), "checksum": pa.array([a - 2**64, b - 2**64], pa.int64())})
    assert mode_a_summary([table]) == (7, (a + b) % 2**64, 2)
    assert mode_a_summary([]) == (0, 0, 0)


def test_native_module_is_loaded_before_the_clock(monkeypatch, tmp_path):
    """`run` loads the native module (`prepare`) before it connects and starts the clock: its
    load is not part of t_total_s."""
    from bench.runners import sail_runner

    calls = []

    def fake_prepare():
        calls.append("prepare")
        raise RuntimeError("stop before connecting")

    monkeypatch.setattr(sail_runner, "prepare", fake_prepare)
    with pytest.raises(RuntimeError, match="stop before connecting"):
        sail_runner.run("merge", tmp_path, None, ("contig", "pos_start", "pos_end"), "sc://127.0.0.1:1", "count", "smaller", False)
    assert calls == ["prepare"]
    code = "import sys; from bench.runners import sail_runner; sail_runner.prepare(); print('sail_genomics._native' in sys.modules)"
    out = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True, text=True, check=True).stdout
    assert out.strip() == "True"


def test_stream_needs_a_mode_a_counterpart(server, parquet_dirs):
    r = run_runner([*scenario_args("overlap", *parquet_dirs), "--remote", server.url, "--stream"])
    assert r.returncode == 1 and "--stream" in r.stderr


def test_sail_server_does_not_import_polars_bio():
    """The server preloads the task functions and the native module; neither the polars-bio
    library nor polars is loaded."""
    code = (
        "import sys; from bench.runners import sail_server; sail_server.preload(); "
        "print('polars_bio' in sys.modules, 'polars' in sys.modules, 'sail_genomics._native' in sys.modules)"
    )
    out = subprocess.run([sys.executable, "-c", code], cwd=REPO, capture_output=True, text=True, check=True).stdout
    assert out.split() == ["False", "False", "True"]


def test_empty_result_reports_zero_rows(server, tmp_path):
    left = write_parts([("chrA", 10, 20), ("chrA", 30, 40)], tmp_path / "a")
    right = write_parts([("chrB", 10, 20), ("chrB", 30, 40)], tmp_path / "b")
    got = report(run_runner(["--op", "overlap", "--left", str(left), "--right", str(right), "--remote", server.url,
                             "--result-mode", "checksum"]))
    assert (got["rows"], got["checksum"]) == (0, "0x0000000000000000")
    assert 0 <= got["phases"]["first_batch_s"] <= got["t_total_s"]


def test_server_keeps_exactly_n_workers(server, parquet_dirs):
    """With 2 slots Sail would add workers beyond the requested number (probe of 2026-10-01); here P = 2.

    Sail creates a driver and a worker pool for EVERY Spark Connect session (on the session's
    first RPC; in the runner the `warm_up` warm-up before the clock) and closes them together with
    the session, so worker numbering starts from 1 in every session. The session opened by this
    test is the one checked: the first session on a fresh server once got one worker more
    (a race at pool startup, 2026-10-02)."""
    report(run_runner([*scenario_args("overlap", *parquet_dirs), "--remote", server.url]))
    log = server.log.read_text()
    session = log[log.rindex("creating session"):]
    assert logscan.sail_workers(session) == 2


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["--op", "merge", "--left", "x"],
        ["--op", "overlap", "--left", "x", "--remote", "sc://127.0.0.1:1"],
        ["--op", "merge", "--left", "x", "--right", "y", "--remote", "sc://127.0.0.1:1"],
        ["--op", "merge", "--left", "x", "--remote", "sc://127.0.0.1:1", "--path", "arrow"],
        ["--op", "overlap", "--left", "x", "--right", "y", "--remote", "sc://127.0.0.1:1", "--overlap-side", "left"],
    ],
)
def test_runner_rejects_bad_arguments(args):
    r = run_runner(args, timeout=60)
    assert r.returncode == 2, f"{args}: exit code {r.returncode}, stderr: {r.stderr}"
    assert r.stdout == ""


def test_missing_data_path_is_reported(server, tmp_path):
    missing = tmp_path / "no_such_dir"
    r = run_runner(["--op", "merge", "--left", str(missing), "--remote", server.url])
    assert r.returncode == 1, r.stderr
    assert str(missing) in r.stderr and r.stdout == ""


@pytest.mark.parametrize("op", OPS)
def test_parquet_mode_writes_the_result(op, server, parquet_dirs, parquet_expected, tmp_path):
    """Result mode parquet: every task writes its part of the result to its own file in the
    directory; the rows are the tasks', the checksum is that of the files read back."""
    from bench import parquet_out

    out = tmp_path / "out"
    out.mkdir()
    got = report(run_runner([*scenario_args(op, *parquet_dirs), "--remote", server.url, "--result-mode", "parquet",
                             "--parquet-dir", str(out)]))
    rows, checksum = expected_report(op, parquet_expected[op])
    assert got["rows"] == rows == parquet_out.footer_stats(out).rows
    assert got["checksum"] is None
    assert parquet_out.file_checksum(op, out) == checksum
    assert got["extra"]["result_mode"] == "parquet" and got["extra"]["sync_s"] >= 0
    assert parquet_out.footer_stats(out).files == got["extra"]["tasks"]


def test_parquet_mode_takes_no_delivery(server, parquet_dirs, tmp_path):
    r = run_runner([*scenario_args("overlap", *parquet_dirs), "--remote", server.url, "--result-mode", "parquet",
                    "--parquet-dir", str(tmp_path), "--flight"])
    assert r.returncode == 1 and "delivers nothing" in r.stderr
