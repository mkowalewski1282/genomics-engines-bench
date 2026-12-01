"""The runner with the result received in Python (bench/runners/ballista_flight_runner.py), driven
by a fake bench_client (tests/bench/fake_flight_client.py) that streams batches to it."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from bench.checksum import Checksum
from bench.runners.ballista_flight_runner import STREAM_END_MARKER
from tests.bench import fake_flight_client
from tests.bench.fake_flight_client import overlap_batches

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def fake_client(tmp_path) -> Path:
    """An executable that runs the fake bench_client with this interpreter."""
    script = tmp_path / "bench_client"
    script.write_text(f'#!/bin/sh\nexec {sys.executable} -m tests.bench.fake_flight_client "$@"\n')
    script.chmod(0o755)
    return script


def run_runner(fake_client: Path, result_mode: str = "count", **env: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "bench.runners.ballista_flight_runner", "--op", "overlap",
         "--left", str(ROOT), "--right", str(ROOT), "--result-mode", result_mode,
         "--bench-client", str(fake_client)],
        cwd=ROOT, capture_output=True, text=True, timeout=120,
        env={**os.environ, "PYTHONPATH": str(ROOT), **env},
    )


def report_of(r: subprocess.CompletedProcess) -> dict:
    assert r.returncode == 0, f"exit code {r.returncode}\nstderr:\n{r.stderr[-3000:]}"
    lines = r.stdout.strip().splitlines()
    assert len(lines) == 1, r.stdout
    return json.loads(lines[0])


def test_runner_counts_rows_and_reports_timing(fake_client):
    report = report_of(run_runner(fake_client, FAKE_FLIGHT_STREAMS="3", FAKE_FLIGHT_ROWS="700"))
    assert report["rows"] == 3 * 700
    assert report["checksum"] is None
    phases, extra = report["phases"], report["extra"]
    assert 0 <= phases["first_batch_s"] <= phases["last_batch_s"] <= report["t_total_s"]
    assert extra["receiver"] == "python"
    assert extra["result_mode"] == "stream-count"
    assert extra["stream_rows"] == 3 * 700
    assert extra["target_partitions"] == 3
    assert report["peak_rss_bytes"] > 4096


def test_runner_checksum_matches_checksum_of_sent_batches(fake_client):
    """string_view contigs and int32 coordinates, as DataFusion 55 sends them."""
    report = report_of(run_runner(fake_client, "checksum", FAKE_FLIGHT_STREAMS="2", FAKE_FLIGHT_ROWS="1000"))
    expected = Checksum("overlap")
    for k in range(2):
        for batch in overlap_batches(k, 1000):
            expected.update(batch)
    assert report["checksum"] == expected.hex()
    assert report["rows"] == 2000
    assert report["extra"]["result_mode"] == "stream-checksum"


def test_runner_fails_on_a_duplicate_stream(fake_client):
    r = run_runner(fake_client, FAKE_FLIGHT_DUPLICATE="1")
    assert r.returncode == 1, r.stderr
    assert "duplicate" in r.stderr


def test_runner_fails_on_a_stream_without_its_end_marker(fake_client):
    r = run_runner(fake_client, FAKE_FLIGHT_NO_END="1")
    assert r.returncode == 1, r.stderr
    assert "end marker" in r.stderr


def test_runner_fails_when_client_rows_differ_from_received(fake_client):
    r = run_runner(fake_client, FAKE_FLIGHT_EXTRA_ROWS="1")
    assert r.returncode == 1, r.stderr
    assert "rows" in r.stderr


def test_runner_fails_when_the_client_fails(fake_client):
    r = run_runner(fake_client, FAKE_FLIGHT_EXIT="1")
    assert r.returncode == 1, r.stderr
    assert "fake failure" in r.stderr


def test_runner_accepts_an_empty_stream(fake_client):
    """A task with no rows sends the schema and the end marker only."""
    report = report_of(run_runner(fake_client, "checksum", FAKE_FLIGHT_EMPTY="1", FAKE_FLIGHT_ROWS="400"))
    expected = Checksum("overlap")
    for k in range(2):
        for batch in overlap_batches(k, 400):
            expected.update(batch)
    assert (report["rows"], report["checksum"]) == (800, expected.hex())


def test_runner_refuses_a_foreign_token(fake_client):
    r = run_runner(fake_client, FAKE_FLIGHT_FOREIGN="1")
    assert r.returncode == 1, r.stderr
    assert "foreign token" in r.stderr


def test_runner_takes_the_total_time_from_bench_client(fake_client):
    """t_total_s is bench_client's monotonic time of the query (the last batch always comes
    before the query's end); the wall clock only places the batches (phases)."""
    report = report_of(run_runner(fake_client, FAKE_FLIGHT_T_TOTAL="12.5"))
    assert report["t_total_s"] == 12.5
    assert report["extra"]["clock_skew"] is False
    report = report_of(run_runner(fake_client, FAKE_FLIGHT_T_TOTAL="0.000001"))
    assert report["extra"]["clock_skew"] is True


def test_end_marker_matches_the_fake_sender():
    assert STREAM_END_MARKER == fake_flight_client.STREAM_END_MARKER
