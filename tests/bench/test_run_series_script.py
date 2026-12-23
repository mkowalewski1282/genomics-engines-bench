"""run_series.sh with a stand-in for `uv`: which series it starts, with which arguments, and what it
does when one of them fails. No engine runs."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]

# Records its arguments, one call per line. As the orchestrator it creates the directory of the
# series and exits with $SMOKE_EXIT or $SERIES_EXIT; "none" stands for a preflight that refused to start.
FAKE_UV = """#!/usr/bin/env bash
printf '%s|' "$@" >> "$UV_LOG"; echo >> "$UV_LOG"
[ "$4" = bench.orchestrator ] || exit 0
name=$(basename "$5" .yaml)
case "$name" in *_smoke) status=$SMOKE_EXIT ;; *) status=$SERIES_EXIT ;; esac
[ "$status" = none ] && exit 2
mkdir -p "bench/results/$name/20270101-000000"
exit "$status"
"""


@pytest.fixture
def run(tmp_path):
    shutil.copy(REPO / "run_series.sh", tmp_path / "run_series.sh")
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    (fake_bin / "uv").write_text(FAKE_UV)
    (fake_bin / "uv").chmod(0o755)
    log = tmp_path / "uv.log"

    def call(*args: str, smoke: str = "0", series: str = "0"):
        log.write_text("")
        done = subprocess.run(
            ["bash", str(tmp_path / "run_series.sh"), *args], input="\n", capture_output=True, text=True,
            timeout=30, env={**os.environ, "PATH": f"{fake_bin}:{os.environ['PATH']}", "UV_LOG": str(log),
                             "SMOKE_EXIT": smoke, "SERIES_EXIT": series},
        )
        prefix = ["run", "python", "-m"]
        calls = [line.rstrip("|").split("|") for line in log.read_text().splitlines()]
        assert all(c[:3] == prefix for c in calls)
        return done, [c[3:] for c in calls]

    call.root = tmp_path
    return call


SMOKE = ["bench.orchestrator", "bench/conf/engines_compare_smoke.yaml"]


@pytest.mark.parametrize("args,name", [
    ([], "engines_preview"), (["preview"], "engines_preview"), (["full"], "engines_compare"),
])
def test_smoke_then_the_comparison_then_its_report(run, args, name):
    done, calls = run(*args)
    assert done.returncode == 0, done.stderr
    directory = f"bench/results/{name}/20270101-000000"
    assert calls == [SMOKE, ["bench.orchestrator", f"bench/conf/{name}.yaml"], ["bench.report", directory]]
    assert (REPO / "bench" / "conf" / f"{name}.yaml").is_file()
    machine = (run.root / directory / "machine.txt").read_text()
    assert "Model name" in machine and "Mem:" in machine
    assert os.uname().nodename not in machine.split()


def test_further_arguments_go_to_both_series(run):
    swap = ["--swap-reset", "sudo -n reset"]
    for args, name in ((swap, "engines_preview"), (["full", *swap], "engines_compare")):
        _, calls = run(*args)
        assert calls[:2] == [[*SMOKE, *swap], ["bench.orchestrator", f"bench/conf/{name}.yaml", *swap]]


@pytest.mark.parametrize("args", [["ful"], ["--results-dir", "/tmp/x"], ["full", "--results-dir=/tmp/x"]])
def test_arguments_it_cannot_follow_start_nothing(run, args):
    done, calls = run(*args)
    assert done.returncode == 2 and calls == [] and done.stderr.strip()


def test_a_failed_smoke_series_stops_it(run):
    done, calls = run(smoke="1")
    assert done.returncode == 1 and calls == [SMOKE]


def test_a_series_with_invalid_runs_still_gets_its_report(run):
    done, calls = run(series="1")
    assert done.returncode == 1 and calls[-1][0] == "bench.report"


def test_a_series_that_did_not_start_is_not_reported(run):
    run()  # the directory of an earlier series
    done, calls = run(series="none")
    assert done.returncode == 2 and [c[0] for c in calls] == ["bench.orchestrator"] * 2
