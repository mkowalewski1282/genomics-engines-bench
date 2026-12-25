"""Series orchestrator (P semantics) on fake engines and runner: block logic, validity,
timeout, memory guard, swap, drift, interruptions and skipping P larger than the CPU layout,
without starting engines."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import polars as pl
import pytest
import yaml

from bench import engines, metrics, preflight
from bench import orchestrator as orch
from bench.config import parse
from bench.cpus import CpuLayout, control_cpus, cpus_for, read_layout
from bench.data.datasets import DATASETS
from bench.engines import CONTROL_THREADS, CONTROL_VARIANT, REFERENCE_VARIANT, Command
from bench.procutil import EngineError
from tests.bench.fake_sysfs import make

REPO = Path(__file__).resolve().parents[2]
FAKE_RUNNER = Path(__file__).resolve().parent / "fake_runner.py"
#: Laptop layout (6 cores, core k = CPUs {2k, 2k+1}), the same one read_layout reads
#: from the fake sysfs (test_laptop_constant_matches_the_fake_sysfs).
LAPTOP = CpuLayout(
    system=(0, 1),
    order=(2, 4, 6, 8, 10, 3, 5, 7, 9, 11),
    siblings=tuple(frozenset({2 * k, 2 * k + 1}) for k in range(1, 6)),
)


def fake_cpus(layout: CpuLayout, variant: str, p: int) -> tuple[int, ...]:
    """Engine CPUs as in engines.make_engine."""
    if variant == CONTROL_VARIANT:
        return control_cpus(layout)
    return cpus_for(layout, 1 if variant == REFERENCE_VARIANT else p)


class FakeEngine:
    """Engine without processes: the runner is fake_runner.py with arguments depending on the
    variant and scenario; start, stop and restart go to a shared journal."""

    def __init__(self, variant, parallelism, args_for, log, cpus, modes):
        self.variant, self.n, self.args_for, self.log = variant, parallelism, args_for, log
        self.cpus, self.modes = cpus, modes
        # As the real engines: Sail always delivers the whole result.
        self.supports_result_modes = variant != "sail"
        self.pids: dict[str, int] = {}
        self.logged: dict = {}
        self.explain_args: list[str] | None = None
        self.dead_once: Path | None = None
        self.graces: list = []
        self.stop_graces: list = []
        self.parquet_dirs: list = []

    def env_record(self):
        return {"ENGINE": f"{self.variant}-{self.n}"}

    def start(self):
        self.log.append(("start", self.variant, self.n))

    def stop(self, grace_s=None):
        self.log.append(("stop", self.variant, self.n))
        self.stop_graces.append(grace_s)

    def restart(self, grace_s=None):
        self.log.append(("restart", self.variant, self.n))
        self.graces.append(grace_s)

    def dead(self):
        """Dead engine process, once, when the runner creates the `dead_once` file (signal from the test)."""
        if self.dead_once is not None and self.dead_once.exists():
            self.dead_once.unlink()
            return ["executor_1"]
        return []

    #: As the real engines: only the write Parquet variants take a directory (the test sets it).
    writes_parquet = False

    def command(self, scenario, result_mode="full", parquet_dir=None):
        self.modes.append((self.variant, scenario.id, result_mode))
        args = self.args_for(self.variant, self.n, scenario)
        if parquet_dir is not None:
            assert self.writes_parquet, "a directory for an engine that does not write Parquet"
            self.parquet_dirs.append(parquet_dir)
            args = [*args, "--result-mode", "parquet", "--parquet-dir", str(parquet_dir), "--parquet-op", scenario.op]
        elif result_mode != "full":
            args = [*args, "--result-mode", result_mode]
        return Command([sys.executable, str(FAKE_RUNNER), *args], dict(os.environ), REPO)

    def explain_command(self, scenario, target, result_mode="full"):
        if self.variant != "ballista":
            return None
        args = self.explain_args or ["--write", str(target)]
        return Command([sys.executable, str(FAKE_RUNNER), *args], dict(os.environ), REPO)

    def log_mark(self):
        return {}

    def log_metrics(self, mark):
        return dict(self.logged)

    def server_pids(self):
        return dict(self.pids)

    def shuffle_dirs(self):
        return []


def make_factory(args_for=lambda variant, n, scenario: [], customize=None, layout=LAPTOP):
    log: list[tuple] = []
    modes: list[tuple] = []

    def factory(variant, parallelism):
        engine = FakeEngine(
            variant, parallelism, args_for, log, fake_cpus(layout, variant, parallelism), modes
        )
        if customize:
            customize(engine)
        return engine

    factory.log = log
    factory.modes = modes
    return factory


def probe(**overrides) -> orch.Probe:
    functions = dict(
        mem_available=lambda: 4 << 30,
        pswpout=lambda: 0,
        pswpin=lambda: 0,
        peak_rss=lambda pid: 2048,
        rss=lambda pid: 1000,
        reset_peak_rss=lambda pid: None,
        dir_size=lambda path: 0,
        pss=lambda pid: {"pss": 500, "pss_anon": 300, "pss_file": 150, "pss_shmem": 50},
        group_pids=lambda pgrp: [pgrp],
        swap_used=lambda: 0,
    )
    functions.update(overrides)
    return orch.Probe(**functions)


def config(**overrides):
    raw = {
        "series": "test",
        "scenarios": [{"op": "overlap", "pair": "1-2"}, {"op": "merge", "dataset": 1}],
        "variants": ["polars_bio", "ballista"],
        "parallelism": [1],
        "repeats": 2,
        "warmup": 1,
        "timeout_s": 30,
        "seed": 7,
        "control_tolerance": 0.5,
        "control": {"op": "overlap", "pair": "1-2"},
        "control_repeats": 1,
        # The whole result in every run, unless a test is about result mode A.
        "result_mode": "full",
    }
    raw.update(overrides)
    return parse(raw)


def run(tmp_path, cfg=None, **kwargs):
    kwargs.setdefault("factory", make_factory())
    kwargs.setdefault("probe", probe())
    kwargs.setdefault("out", lambda line: None)
    kwargs.setdefault("layout", LAPTOP)
    return orch.run_series(cfg or config(), data_root=tmp_path, results_dir=tmp_path / "results", **kwargs)


def test_series_records_engine_environment(tmp_path):
    summary = run(tmp_path)
    assert json.loads((summary.directory / "env.json").read_text()) == {
        "control": {"ENGINE": "polars_bio_control-2"},
        "polars_bio P=1": {"ENGINE": "polars_bio-1"},
        "ballista P=1": {"ENGINE": "ballista-1"},
    }


def rows(summary) -> pl.DataFrame:
    return pl.read_parquet(summary.parquet)


def block(df: pl.DataFrame, variant: str) -> pl.DataFrame:
    """Runs of a variant block, excluding the reference and control runs."""
    return df.filter(
        (pl.col("variant") == variant) & ~pl.col("is_control") & ~pl.col("is_reference")
    )


def test_series_runs_reference_then_blocks_with_control_warmup_and_rounds(tmp_path):
    factory = make_factory()
    summary = run(tmp_path, factory=factory)
    df = rows(summary)
    reference = df.filter(pl.col("is_reference"))
    assert reference["scenario_id"].to_list() == ["overlap/1-2", "merge/1"]
    assert set(reference["variant"]) == {"polars_bio_ref"}
    for variant in ("polars_bio", "ballista"):
        b = block(df, variant)
        assert b.filter(pl.col("is_warmup"))["rep"].to_list() == [0, 0]
        assert sorted(b.filter(~pl.col("is_warmup"))["rep"].to_list()) == [1, 1, 2, 2]
    control = df.filter(pl.col("is_control"))
    assert control["rep"].to_list() == [1, 1, 1, 1]
    assert control["control_position"].to_list() == ["start", "end", "start", "end"]
    assert df.filter(~pl.col("is_control"))["control_position"].is_null().all()
    assert set(control["scenario_id"]) == {"overlap/1-2"} and set(control["variant"]) == {"polars_bio_control"}
    assert df.height == 2 + 2 * (2 + 2 + 4)
    assert df["valid"].all() and summary.ok and (summary.rows, summary.invalid) == (df.height, 0)
    assert set(df["attempt"]) == {1}
    assert json.loads(df["peak_rss"][0]) == {"runner": 1234}
    assert factory.log == [
        ("start", "polars_bio_ref", 1), ("stop", "polars_bio_ref", 1),
        ("start", "polars_bio", 1), ("stop", "polars_bio", 1),
        ("start", "polars_bio", 1), ("stop", "polars_bio", 1),
        ("start", "ballista", 1), ("stop", "ballista", 1),
        ("start", "ballista", 1), ("stop", "ballista", 1),
    ]
    assert not (summary.directory / "tmp").exists()


def test_wrong_result_invalidates_only_that_scenario(tmp_path):
    def args_for(variant, n, scenario):
        return ["--checksum", "0x00000000000000bb"] if (variant, scenario.op) == ("ballista", "merge") else []

    summary = run(tmp_path, factory=make_factory(args_for))
    bad = rows(summary).filter(~pl.col("valid"))
    assert set(zip(bad["variant"], bad["op"])) == {("ballista", "merge")}
    assert bad.height == 3  # warm-up and two rounds
    assert set(bad["invalid_reason"]) == {
        "checksum 0x00000000000000bb ≠ reference 0x00000000000000aa"
    }
    assert not summary.ok and summary.invalid == 3


def test_engine_error_is_recorded_with_its_message(tmp_path):
    def args_for(variant, n, scenario):
        return ["--exit", "1"] if (variant, scenario.op) == ("ballista", "overlap") else []

    bad = rows(run(tmp_path, factory=make_factory(args_for))).filter(~pl.col("valid"))
    assert set(bad["scenario_id"]) == {"overlap/1-2"} and set(bad["variant"]) == {"ballista"}
    assert set(bad["invalid_reason"]) == {"exit code 1: engine crashed: test error"}


def test_garbage_on_stdout_invalidates_run(tmp_path):
    def args_for(variant, n, scenario):
        return ["--garbage"] if variant == "ballista" else []

    bad = rows(run(tmp_path, factory=make_factory(args_for))).filter(~pl.col("valid"))
    assert bad.height == 6
    assert all(r.startswith("runner stdout: invalid JSON") for r in bad["invalid_reason"])


def test_timeout_kills_runner_and_skips_scenario_for_rest_of_block(tmp_path):
    def args_for(variant, n, scenario):
        return ["--sleep", "60"] if (variant, scenario.op) == ("ballista", "merge") else []

    factory = make_factory(args_for)
    summary = run(tmp_path, cfg=config(timeout_s=1), factory=factory)
    merge = block(rows(summary), "ballista").filter(pl.col("op") == "merge").sort("rep")
    assert merge["invalid_reason"].to_list() == ["timeout", "skipped: timeout", "skipped: timeout"]
    assert merge["wall_s"][0] < 10 and merge["wall_s"][1:].is_null().all()
    # The killed scenario's engine is stopped hard; the next scenario starts a fresh one.
    assert not any(e[0] == "restart" for e in factory.log)


def test_memory_watchdog_kills_runner(tmp_path):
    marker = tmp_path / "memory_running_out"

    def mem_available():
        if marker.exists():
            marker.unlink()
            return 100 * 2**20
        return 4 << 30

    def args_for(variant, n, scenario):
        if (variant, scenario.op) == ("ballista", "merge"):
            return ["--touch", str(marker), "--sleep", "60"]
        return []

    summary = run(tmp_path, factory=make_factory(args_for), probe=probe(mem_available=mem_available))
    merge = block(rows(summary), "ballista").filter(pl.col("op") == "merge").sort("rep")
    reason = "memory guard: MemAvailable 100 MiB < 300 MiB"
    assert merge["invalid_reason"].to_list() == [reason, f"skipped: {reason}", f"skipped: {reason}"]


def test_swap_during_run_invalidates_it(tmp_path):
    marker = tmp_path / "swap"

    def args_for(variant, n, scenario):
        return ["--touch", str(marker)] if (variant, scenario.op) == ("ballista", "overlap") else []

    summary = run(
        tmp_path, factory=make_factory(args_for),
        probe=probe(pswpout=lambda: 10 if marker.exists() else 0),
    )
    bad = rows(summary).filter(~pl.col("valid"))
    assert bad.height == 1
    assert bad["invalid_reason"][0] == "swap: pswpout +10" and bad["pswpout_delta"][0] == 10


def test_swap_in_invalidates_run(tmp_path):
    """The series starts with empty swap (checked before the series), so every swap-in during a
    run comes from the measurement and the run is invalid."""
    marker = tmp_path / "swapin"

    def args_for(variant, n, scenario):
        return ["--touch", str(marker)] if (variant, scenario.op) == ("ballista", "overlap") else []

    summary = run(
        tmp_path, factory=make_factory(args_for),
        probe=probe(pswpin=lambda: 7 if marker.exists() else 0),
    )
    bad = rows(summary).filter(~pl.col("valid"))
    assert bad.height == 1
    assert bad["invalid_reason"][0] == "swap: pswpin +7" and bad["pswpin_delta"][0] == 7


def _control_times(tmp_path, times: list[float]):
    path = tmp_path / "control_times.txt"
    path.write_text("\n".join(map(str, times)))

    def args_for(variant, n, scenario):
        return ["--t-file", str(path)] if variant == CONTROL_VARIANT else []

    return make_factory(args_for)


def test_control_runs_happen_while_the_block_engine_is_stopped(tmp_path):
    """The control runs measure the machine, not the state of the engine: the block's engine
    starts after the start control runs and stops before the end control runs (an engine keeps
    the memory of earlier queries, which slowed the end control runs down)."""

    def customize(engine):
        original = engine.command

        def command(scenario, result_mode="full"):
            engine.log.append(("run", engine.variant, engine.n))
            return original(scenario, result_mode)

        engine.command = command

    factory = make_factory(customize=customize)
    run(tmp_path, cfg=config(variants=["ballista"]), factory=factory)
    labels = {
        ("run", CONTROL_VARIANT, CONTROL_THREADS): "control",
        ("start", "ballista", 1): "start",
        ("run", "ballista", 1): "run",
        ("stop", "ballista", 1): "stop",
    }
    events = [labels[e] for e in factory.log if e in labels]
    collapsed = [e for i, e in enumerate(events) if i == 0 or e != events[i - 1]]
    assert collapsed == ["control", "start", "run", "stop", "start", "run", "stop", "control"]


def test_control_drift_repeats_block_once(tmp_path):
    factory = _control_times(tmp_path, [1.0, 2.0, 1.0, 1.0])
    summary = run(tmp_path, cfg=config(variants=["ballista"], control_tolerance=0.1), factory=factory)
    df = rows(summary).filter(~pl.col("is_reference"))
    first, second = df.filter(pl.col("attempt") == 1), df.filter(pl.col("attempt") == 2)
    assert first.height == second.height == 8
    assert set(first["invalid_reason"]) == {"control drift 100%"} and not first["valid"].any()
    assert second["valid"].all()
    assert summary.invalid == 8 and not summary.ok


def test_drift_twice_leaves_block_invalid_without_third_attempt(tmp_path):
    factory = _control_times(tmp_path, [1.0, 2.0, 1.0, 2.0])
    summary = run(tmp_path, cfg=config(variants=["ballista"], control_tolerance=0.1), factory=factory)
    df = rows(summary).filter(~pl.col("is_reference"))
    assert set(df["attempt"]) == {1, 2} and not df["valid"].any()


def test_control_medians_ignore_single_outliers(tmp_path):
    factory = _control_times(tmp_path, [1.0, 5.0, 1.1, 1.05, 1.0, 9.0])
    cfg = config(variants=["ballista"], control_repeats=3, control_tolerance=0.1)
    summary = run(tmp_path, cfg=cfg, factory=factory)
    df = rows(summary).filter(~pl.col("is_reference"))
    assert set(df["attempt"]) == {1} and df["valid"].all()
    control = df.filter(pl.col("is_control"))
    assert control["rep"].to_list() == [1, 2, 3, 1, 2, 3]
    assert control["control_position"].to_list() == ["start"] * 3 + ["end"] * 3


def test_control_drift_of_medians_repeats_block(tmp_path):
    factory = _control_times(tmp_path, [1.0, 1.0, 1.0, 1.3, 1.3, 1.0] + [1.0] * 6)
    cfg = config(variants=["ballista"], control_repeats=3, control_tolerance=0.1)
    df = rows(run(tmp_path, cfg=cfg, factory=factory)).filter(~pl.col("is_reference"))
    first = df.filter(pl.col("attempt") == 1)
    assert set(first["invalid_reason"]) == {"control drift 30%"}
    assert df.filter(pl.col("attempt") == 2)["valid"].all()


def test_invalid_control_runs_invalidate_the_block(tmp_path):
    """All control runs invalid (wrong checksum): the block gets the reason
    "control run invalid" instead of an exception from the median of an empty list, also after a retry."""
    def args_for(variant, n, scenario):
        return ["--checksum", "0x00000000000000bb"] if variant == CONTROL_VARIANT else []

    cfg = config(variants=["ballista"], control_repeats=2)
    df = rows(run(tmp_path, cfg=cfg, factory=make_factory(args_for))).filter(~pl.col("is_reference"))
    measured = df.filter(~pl.col("is_control"))
    assert set(measured["attempt"]) == {1, 2}
    assert set(measured["invalid_reason"]) == {"control run invalid"}


def test_reference_failure_aborts_series_but_keeps_written_rows(tmp_path):
    def args_for(variant, n, scenario):
        return ["--exit", "3"] if (variant, scenario.op) == ("polars_bio_ref", "merge") else []

    with pytest.raises(orch.SeriesError, match="merge/1"):
        run(tmp_path, factory=make_factory(args_for))
    df = pl.read_parquet(next((tmp_path / "results").rglob("runs.parquet")))
    assert df["scenario_id"].to_list() == ["overlap/1-2", "merge/1"] and df["is_reference"].all()


def test_engine_start_failure_is_reported_and_other_blocks_run(tmp_path):
    def customize(engine):
        if engine.variant == "ballista":
            def start():
                raise EngineError("executor did not start")
            engine.start = start

    summary = run(tmp_path, factory=make_factory(customize=customize))
    assert summary.failures == ["ballista P=1: executor did not start"] and not summary.ok
    df = rows(summary)
    assert "ballista" not in set(df["variant"]) and block(df, "polars_bio").height == 6


def test_interrupt_keeps_finished_rows_and_stops_engine(tmp_path):
    def customize(engine):
        if engine.variant == "ballista":
            def command(scenario, result_mode="full"):
                raise KeyboardInterrupt
            engine.command = command

    factory = make_factory(customize=customize)
    with pytest.raises(KeyboardInterrupt):
        run(tmp_path, factory=factory)
    df = pl.read_parquet(next((tmp_path / "results").rglob("runs.parquet")))
    assert block(df, "polars_bio")["valid"].all()
    assert df["invalid_reason"][-1] == "series interrupted"  # control of the interrupted Ballista block
    assert factory.log[-1] == ("stop", "ballista", 1)


#: A series in a separate process (like `python -m bench.orchestrator`) whose Ballista runner
#: "hangs": the test sends a signal mid-run.
SIGNAL_SERIES = """
import sys
from pathlib import Path
from bench import orchestrator as orch
from tests.bench.test_orchestrator import LAPTOP, config, make_factory, probe

tmp = Path(sys.argv[1])

def args_for(variant, n, scenario):
    return ["--touch", str(tmp / "runner_started"), "--sleep", "60"] if variant == "ballista" else []

factory = make_factory(args_for)
orch.handle_termination_signals()
try:
    orch.run_series(config(), data_root=tmp, results_dir=tmp / "results", factory=factory,
                    probe=probe(), out=lambda line: None, layout=LAPTOP)
finally:
    (tmp / "journal.txt").write_text(repr(factory.log))
"""


def _cmdline_contains(proc_dir: Path, text: str) -> bool:
    try:
        return text in (proc_dir / "cmdline").read_bytes().decode(errors="replace")
    except OSError:
        return False


def test_interrupt_during_a_run_kills_the_running_runner(tmp_path):
    """Ctrl-C (KeyboardInterrupt) during a run: the runner's process group is killed, so no
    runner is left on the block's CPUs."""
    started = tmp_path / "runner_started"

    def args_for(variant, n, scenario):
        return ["--touch", str(started), "--sleep", "60"] if variant == "ballista" else []

    def mem_available():
        if started.exists():
            raise KeyboardInterrupt
        return 4 << 30

    with pytest.raises(KeyboardInterrupt):
        run(tmp_path, factory=make_factory(args_for), probe=probe(mem_available=mem_available))
    deadline = time.monotonic() + 10
    while [p for p in Path("/proc").glob("[0-9]*") if _cmdline_contains(p, str(started))]:
        assert time.monotonic() < deadline, "runner still alive after the interrupt"
        time.sleep(0.1)


@pytest.mark.parametrize("sig", [signal.SIGTERM, signal.SIGHUP])
def test_termination_signal_keeps_rows_and_stops_runner_and_engine(tmp_path, sig):
    """Closing the terminal (SIGHUP) or `kill` (SIGTERM) during a run acts like Ctrl-C: the rows
    of the interrupted block and runs.parquet are kept, and the runner (a separate session, so
    it gets no signal itself) and the engine are stopped. By default both signals end the
    process without cleanup."""
    proc = subprocess.Popen(
        [sys.executable, "-c", SIGNAL_SERIES, str(tmp_path)], cwd=REPO,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    started = tmp_path / "runner_started"
    deadline = time.monotonic() + 60
    while not started.exists():
        assert proc.poll() is None, proc.communicate()[1][-2000:]
        assert time.monotonic() < deadline, "Ballista runner did not start"
        time.sleep(0.1)
    proc.send_signal(sig)
    proc.communicate(timeout=30)
    df = pl.read_parquet(next((tmp_path / "results").rglob("runs.parquet")))
    assert df["invalid_reason"][-1] == "series interrupted"  # control of the interrupted Ballista block
    assert "('stop', 'ballista', 1)" in (tmp_path / "journal.txt").read_text()
    assert not [p for p in Path("/proc").glob("[0-9]*") if _cmdline_contains(p, str(started))]


def test_runner_flooding_stderr_does_not_block(tmp_path):
    def args_for(variant, n, scenario):
        return ["--stderr-mb", "20"] if variant == "ballista" else []

    assert run(tmp_path, factory=make_factory(args_for)).ok


def test_dead_server_process_invalidates_run_and_restarts_engine(tmp_path):
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()

    def customize(engine):
        if engine.variant == "ballista":
            engine.pids = {"executor_1": dead.pid}

    factory = make_factory(customize=customize)
    summary = run(
        tmp_path, factory=factory,
        probe=probe(peak_rss=metrics.peak_rss, reset_peak_rss=metrics.reset_peak_rss),
    )
    reasons = block(rows(summary), "ballista")["invalid_reason"].to_list()
    died = "process executor_1 exited during the run"
    assert reasons.count(died) == 2  # first run of every scenario
    assert all(r in (died, f"skipped: {died}") for r in reasons)
    assert not any(e[0] == "restart" for e in factory.log)
    assert factory.log.count(("start", "ballista", 1)) == factory.log.count(("stop", "ballista", 1)) == 2


def _fixture_data(root: Path) -> Path:
    for idx in (1, 2):
        d = root / "databio-8p" / DATASETS[idx]
        d.mkdir(parents=True)
        (d / "part-00000.parquet").write_bytes(b"")
    return root


def test_main_fails_fast_without_ballista_binaries(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(preflight, "check_cpus", lambda *args, **kwargs: [])
    monkeypatch.setattr(metrics, "swap_used", lambda: 0)
    root = _fixture_data(tmp_path / "data")
    cfg = tmp_path / "series.yaml"
    cfg.write_text(yaml.safe_dump({
        "series": "b", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "variants": ["ballista"], "parallelism": [1], "seed": 1,
        "control": {"op": "overlap", "pair": "1-2"},
    }))
    monkeypatch.setattr(engines, "BALLISTA_DIR", tmp_path / "missing")
    code = orch.main([str(cfg), "--data-root", str(root), "--results-dir", str(tmp_path / "results")])
    assert code == 2
    assert "missing binary" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()


def test_main_reports_config_error_with_code_2(tmp_path, capsys):
    cfg = tmp_path / "bad.yaml"
    cfg.write_text("series: x\n")
    assert orch.main([str(cfg), "--results-dir", str(tmp_path / "results")]) == 2
    assert "missing required keys" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()


def test_main_refuses_to_start_with_used_swap(tmp_path, monkeypatch, capsys):
    """Non-empty swap at start: every run could be swapping in foreign pages, so the series does
    not start (exit code 2) before the results directory is created."""
    monkeypatch.setattr(preflight, "check_cpus", lambda *args, **kwargs: [])
    root = _fixture_data(tmp_path / "data")
    cfg = tmp_path / "series.yaml"
    cfg.write_text(yaml.safe_dump({
        "series": "s", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "control": {"op": "overlap", "pair": "1-2"},
        "variants": ["polars_bio"], "parallelism": [1], "seed": 1,
    }))
    monkeypatch.setattr(metrics, "swap_used", lambda: 300 * 2**20)
    code = orch.main([str(cfg), "--data-root", str(root), "--results-dir", str(tmp_path / "results")])
    assert code == 2
    assert "swap is not empty (300 MiB used)" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()


def test_engine_log_metrics_reach_results(tmp_path):
    """Counters from the engine log: broadcast_bytes goes to a column, the rest (e.g. sail_workers) to extra."""
    def customize(engine):
        if engine.variant == "ballista":
            engine.logged = {"broadcast_bytes": 10, "sail_workers": 2}

    df = rows(run(tmp_path, factory=make_factory(customize=customize)))
    ballista = block(df, "ballista")
    assert set(ballista["broadcast_bytes"]) == {10}
    assert all(json.loads(e)["sail_workers"] == 2 for e in ballista["extra"])
    assert block(df, "polars_bio")["broadcast_bytes"].is_null().all()


def test_explain_pass_writes_plans_of_ballista_blocks(tmp_path):
    summary = run(tmp_path, cfg=config(explain=True))
    explain = summary.directory / "explain"
    assert sorted(p.relative_to(explain).as_posix() for p in explain.rglob("*.txt")) == [
        "ballista-p1/merge_1.txt", "ballista-p1/overlap_1-2.txt",
    ]
    assert rows(summary).height == 2 + 2 * (2 + 2 + 4)  # explain runs do not go into the results
    assert summary.ok


def test_failed_explain_is_reported_as_series_failure(tmp_path):
    def customize(engine):
        engine.explain_args = ["--exit", "1"]

    summary = run(tmp_path, cfg=config(explain=True), factory=make_factory(customize=customize))
    assert sorted(summary.failures) == [
        "ballista P=1: EXPLAIN ANALYZE merge/1: engine crashed: test error",
        "ballista P=1: EXPLAIN ANALYZE overlap/1-2: engine crashed: test error",
    ]
    assert not summary.ok


def test_engine_death_during_explain_stops_runner_at_once(tmp_path):
    """An engine process dying during an EXPLAIN ANALYZE run aborts the runner at once rather
    than after the timeout; every EXPLAIN scenario gets its own failure (the runner recreates
    the marker each time, so `dead_once` reports a death for each), measurement results unchanged."""
    marker = tmp_path / "executor_died"

    def customize(engine):
        if engine.variant == "ballista":
            engine.explain_args = ["--touch", str(marker), "--sleep", "60"]
            engine.dead_once = marker

    t0 = time.monotonic()
    summary = run(tmp_path, cfg=config(explain=True, timeout_s=120),
                  factory=make_factory(customize=customize))
    assert time.monotonic() - t0 < 60
    died = "process executor_1 exited during the run"
    assert sorted(summary.failures) == [
        f"ballista P=1: EXPLAIN ANALYZE merge/1: {died}",
        f"ballista P=1: EXPLAIN ANALYZE overlap/1-2: {died}",
    ]
    assert rows(summary).height == 2 + 2 * (2 + 2 + 4)
    assert block(rows(summary), "ballista")["valid"].all()


def test_explain_pass_skips_scenarios_skipped_in_measured_runs(tmp_path):
    """A scenario skipped in the measurements (timeout) is not run under EXPLAIN ANALYZE and does
    not add a series failure; the second scenario gets its plan."""
    def args_for(variant, n, scenario):
        return ["--sleep", "60"] if (variant, scenario.op) == ("ballista", "overlap") else []

    summary = run(tmp_path, cfg=config(explain=True, timeout_s=1), factory=make_factory(args_for))
    explain = summary.directory / "explain"
    assert sorted(p.relative_to(explain).as_posix() for p in explain.rglob("*.txt")) == [
        "ballista-p1/merge_1.txt",
    ]
    assert summary.failures == []


def test_killed_explain_run_stops_the_engine_hard(tmp_path):
    """A killed EXPLAIN ANALYZE run (here: executor death) ends its scenario with a hard stop of
    the engine, so that no orphaned task outlives it; the next scenario starts a fresh engine."""
    marker = tmp_path / "executor_died"
    engines_by_variant = {}

    def customize(engine):
        engines_by_variant[engine.variant] = engine
        if engine.variant == "ballista":
            engine.explain_args = ["--touch", str(marker), "--sleep", "60"]
            engine.dead_once = marker

    run(tmp_path, cfg=config(explain=True, timeout_s=120), factory=make_factory(customize=customize))
    assert engines_by_variant["ballista"].stop_graces == [orch.HARD_STOP_GRACE_S] * 2
    assert engines_by_variant["ballista"].graces == []


def test_no_explain_pass_by_default(tmp_path):
    assert not (run(tmp_path).directory / "explain").exists()


def test_engine_versions_record_algorithm_crate_and_binary_hashes(tmp_path, monkeypatch):
    import hashlib

    root = tmp_path / "ballista_genomics"
    (root / "target" / "release").mkdir(parents=True)
    (root / "Cargo.lock").write_text(
        'name = "ballista"\nversion = "53.0.0"\n\nname = "datafusion"\nversion = "53.0.0"\n\n'
        'name = "datafusion-bio-function-ranges"\nversion = "0.22.2"\n'
    )
    (root / "target" / "release" / "ballista_node").write_bytes(b"node")
    monkeypatch.setattr(engines, "BALLISTA_DIR", root)
    monkeypatch.setattr(orch, "BALLISTA_DIR", root)
    versions = orch.engine_versions("release", ballista=True)
    assert versions["datafusion_bio_function_ranges"] == "0.22.2"
    assert versions["ballista_node_sha256"] == hashlib.sha256(b"node").hexdigest()
    assert versions["bench_client_sha256"] == "missing"
    assert "ballista_node_sha256" not in orch.engine_versions("release", ballista=False)


def test_engine_versions_record_the_ballista_build(tmp_path, monkeypatch):
    """The settings and the COITree variant the measured bench_client reports (--version-info)."""
    root = tmp_path / "ballista_genomics"
    binary = root / "target" / "release" / "bench_client"
    binary.parent.mkdir(parents=True)
    binary.write_text("#!/bin/sh\necho '{\"coitrees_variant\": \"avx\", \"coalesce_enabled\": false}'\n")
    binary.chmod(0o755)
    monkeypatch.setattr(engines, "BALLISTA_DIR", root)
    monkeypatch.setattr(orch, "BALLISTA_DIR", root)
    versions = orch.engine_versions("release", ballista=True)
    assert versions["ballista_coitrees_variant"] == "avx"
    assert json.loads(versions["bench_client_version_info"]) == {"coitrees_variant": "avx", "coalesce_enabled": False}


def test_engine_versions_record_the_sail_build():
    """For a series with Sail: the build information of the installed native module and its
    SHA-256 sum."""
    versions = orch.engine_versions("release", ballista=False, sail=True)
    info = json.loads(versions["sail_genomics_build_info"])
    assert info["release"] is True and info["kernels_source"].startswith("git:")
    assert len(versions["sail_genomics_native_sha256"]) == 64
    assert "sail_genomics_build_info" not in orch.engine_versions("release", ballista=False)


def test_engine_versions_record_the_dfd_build(tmp_path, monkeypatch):
    """For a series with datafusion-distributed: the SHA-256 sums of its binaries and what the
    measured client reports about its build."""
    import hashlib

    client = tmp_path / "target" / "release" / "dfd_bench_client"
    client.parent.mkdir(parents=True)
    client.write_text("#!/bin/sh\necho '{\"datafusion_distributed\": \"5.0.0\", \"datafusion\": \"55.2.0\"}'\n")
    client.chmod(0o755)
    (client.parent / "dfd_worker").write_bytes(b"worker")
    monkeypatch.setattr(engines, "DFD_DIR", tmp_path)
    versions = orch.engine_versions("release", ballista=False, dfd=True)
    assert versions["datafusion_distributed"] == "5.0.0 (release)"
    assert json.loads(versions["dfd_bench_client_version_info"])["datafusion"] == "55.2.0"
    assert versions["dfd_worker_sha256"] == hashlib.sha256(b"worker").hexdigest()
    assert versions["dfd_bench_client_sha256"] == hashlib.sha256(client.read_bytes()).hexdigest()
    assert "datafusion_distributed" not in orch.engine_versions("release", ballista=False)


def test_engine_versions_without_a_ballista_checkout(tmp_path, monkeypatch):
    """Uninitialized Ballista submodule (no Cargo.lock): a series without Ballista must start,
    and the Ballista versions are "unknown", not a FileNotFoundError."""
    monkeypatch.setattr(orch, "BALLISTA_DIR", tmp_path / "missing")
    monkeypatch.setattr(engines, "BALLISTA_DIR", tmp_path / "missing")
    versions = orch.engine_versions("release", ballista=False)
    assert versions["ballista"] == "unknown (release)" and versions["datafusion_ballista"] == "unknown"


def test_engine_death_during_run_kills_runner_at_once(tmp_path):
    """Engine process death during a run: the runner is aborted at once (not after the timeout),
    the scenario is skipped until the end of the block, and its engine is hard-stopped (the next
    scenario starts a fresh one)."""
    marker = tmp_path / "executor_died"
    engines_by_variant = {}

    def args_for(variant, n, scenario):
        if (variant, scenario.op) == ("ballista", "overlap"):
            return ["--touch", str(marker), "--sleep", "60"]
        return []

    def customize(engine):
        engines_by_variant[engine.variant] = engine
        if engine.variant == "ballista":
            engine.dead_once = marker

    summary = run(tmp_path, cfg=config(timeout_s=120), factory=make_factory(args_for, customize))
    overlap = block(rows(summary), "ballista").filter(pl.col("op") == "overlap").sort("rep")
    died = "process executor_1 exited during the run"
    assert overlap["invalid_reason"].to_list() == [died, f"skipped: {died}", f"skipped: {died}"]
    assert overlap["wall_s"][0] < 30
    assert engines_by_variant["ballista"].graces == []
    assert sorted(engines_by_variant["ballista"].stop_graces, key=str) == [orch.HARD_STOP_GRACE_S, None]
    assert block(rows(summary), "ballista").filter(pl.col("op") == "merge")["valid"].all()


def test_every_run_is_announced_before_it_starts(tmp_path):
    lines: list[str] = []
    summary = run(tmp_path, out=lines.append)
    starts = [line for line in lines if line.endswith(" start")]
    assert len(starts) == rows(summary).height
    assert lines[1].startswith("polars_bio_ref") and lines[1].endswith(" start")
    assert lines[2].startswith("polars_bio_ref") and lines[2].endswith("OK")


def test_stderr_of_failed_runs_is_kept(tmp_path):
    def args_for(variant, n, scenario):
        return ["--exit", "1"] if (variant, scenario.op) == ("ballista", "overlap") else []

    summary = run(tmp_path, factory=make_factory(args_for))
    kept = sorted((summary.directory / "logs" / "failed").iterdir())
    assert len(kept) == 3  # warm-up and two rounds
    assert kept[0].name.endswith("-ballista-p1-overlap_1-2.stderr.txt")
    assert "engine crashed: test error" in kept[0].read_text()


def test_base_rss_of_long_lived_processes_is_recorded(tmp_path):
    def customize(engine):
        if engine.variant == "ballista":
            engine.pids = {"executor_1": 4242}

    df = rows(run(tmp_path, factory=make_factory(customize=customize)))
    assert set(block(df, "ballista")["base_rss"]) == {json.dumps({"executor_1": 1000})}
    assert block(df, "polars_bio")["base_rss"].is_null().all()


def test_base_rss_of_zombie_process_does_not_abort_the_run(tmp_path):
    def customize(engine):
        if engine.variant == "ballista":
            engine.pids = {"executor_1": 4242}

    def rss(pid):
        raise KeyError("VmRSS")

    summary = run(tmp_path, factory=make_factory(customize=customize), probe=probe(rss=rss))
    df = rows(summary)
    assert block(df, "ballista")["base_rss"].is_null().all()
    assert block(df, "ballista")["peak_rss"].is_not_null().all()


def _wrong_ballista_merge(variant, n, scenario):
    return ["--checksum", "0x00000000000000bb"] if (variant, scenario.op) == ("ballista", "merge") else []


def test_expected_invalid_runs_do_not_fail_the_series(tmp_path):
    cfg = config(expected_invalid=[{"scenario": "merge/1", "variant": "ballista", "reason": "checksum"}])
    summary = run(tmp_path, cfg=cfg, factory=make_factory(_wrong_ballista_merge))
    assert summary.ok and (summary.invalid, summary.expected, summary.unexpected) == (3, 3, [])
    assert orch.summary_lines("test", summary)[0].startswith("test OK: runs 18, invalid 3 (expected 3)")


def test_unexpected_invalid_runs_fail_the_series_and_are_listed(tmp_path):
    summary = run(tmp_path, factory=make_factory(_wrong_ballista_merge))
    assert not summary.ok and summary.expected == 0 and len(summary.unexpected) == 3
    lines = orch.summary_lines("test", summary)
    assert lines[0].startswith("test FAILED:")
    assert lines[1] == (
        "  unexpected: ballista P=1 merge/1: checksum 0x00000000000000bb ≠ reference 0x00000000000000aa"
    )


def _record_settle(monkeypatch, events: list) -> list:
    """Replaces the pause with an event record; returns the list of pause durations."""
    pauses: list[float] = []

    def settle(seconds):
        pauses.append(seconds)
        events.append("settle")

    monkeypatch.setattr(orch, "_settle", settle)
    return pauses


def test_settle_pause_precedes_every_measured_run(tmp_path, monkeypatch):
    events: list[str] = []
    pauses = _record_settle(monkeypatch, events)

    def customize(engine):
        original = engine.server_pids

        def server_pids():
            events.append("run")
            return original()

        engine.server_pids = server_pids

    summary = run(tmp_path, cfg=config(settle_s=3), factory=make_factory(customize=customize))
    # Reference, warm-up, measurement and control runs, each run once.
    assert pauses == [3.0] * rows(summary).height
    assert events == ["settle", "run"] * rows(summary).height


def test_no_settle_call_without_settle_s(tmp_path, monkeypatch):
    events: list[str] = []
    pauses = _record_settle(monkeypatch, events)
    run(tmp_path)
    assert pauses == []


def test_explain_pass_has_no_settle_pause(tmp_path, monkeypatch):
    pauses = _record_settle(monkeypatch, [])
    summary = run(tmp_path, cfg=config(explain=True, settle_s=1.5))
    assert (summary.directory / "explain").exists()
    assert len(pauses) == rows(summary).height  # explain (2 runs) adds no pauses


def test_laptop_constant_matches_the_fake_sysfs(tmp_path):
    cores = [[2 * k, 2 * k + 1] for k in range(6)]
    assert read_layout(make(tmp_path, cores), affinity=set(range(12))) == LAPTOP


SKIPPED_P = "skipped: P exceeds available CPUs"


def test_oversized_parallelism_is_skipped_not_failed(tmp_path):
    """Machine with 4 CPUs outside the system core (3 SMT cores), series with P = 4 and 8: the
    P = 8 block does not start the engine, gets one row per scenario with a skip reason, and
    the series counts as passed (exit code 0); the report will show the gap."""
    small = read_layout(make(tmp_path, [[0, 1], [2, 3], [4, 5]]), affinity=set(range(6)))
    factory = make_factory(layout=small)
    lines: list[str] = []
    cfg = config(variants=["ballista"], parallelism=[4, 8])
    summary = run(tmp_path, cfg=cfg, factory=factory, layout=small, out=lines.append)
    df = rows(summary)
    skipped = df.filter(pl.col("parallelism") == 8)
    assert skipped.height == 2 and sorted(skipped["scenario_id"]) == ["merge/1", "overlap/1-2"]
    assert set(skipped["variant"]) == {"ballista"} and not skipped["valid"].any()
    assert set(skipped["invalid_reason"]) == {SKIPPED_P} == {orch.SKIPPED_P_REASON}
    assert set(skipped["cpus"]) == {"[]"} and skipped["smt"].is_null().all()
    assert not skipped["is_control"].any() and not skipped["is_reference"].any()
    assert block(df, "ballista").filter(pl.col("parallelism") == 4)["valid"].all()
    assert ("start", "ballista", 8) not in factory.log
    assert summary.ok and (summary.invalid, summary.expected, summary.unexpected) == (2, 2, [])
    assert orch.summary_lines("test", summary)[0].startswith("test OK:")
    assert any("ballista P=8" in line and SKIPPED_P in line for line in lines)


def test_rows_record_cpus_and_smt(tmp_path):
    """P = 8 on the laptop reaches for the second threads of cores 1-3; rows carry the CPU list
    and the SMT flag; the reference (1 CPU) has no SMT, the control run (both threads of the
    first core) has SMT."""
    df = rows(run(tmp_path, cfg=config(variants=["ballista"], parallelism=[8])))
    measured = block(df, "ballista")
    assert set(measured["parallelism"]) == {8}
    assert [json.loads(c) for c in set(measured["cpus"])] == [[2, 4, 6, 8, 10, 3, 5, 7]]
    assert measured["smt"].all()
    reference = df.filter(pl.col("is_reference"))
    assert set(reference["cpus"]) == {"[2]"} and not reference["smt"].any()
    assert set(reference["parallelism"]) == {1}
    control = df.filter(pl.col("is_control"))
    assert set(control["cpus"]) == {"[2, 3]"} and control["smt"].all()
    assert set(control["parallelism"]) == {2}


def test_progress_lines_name_parallelism(tmp_path):
    lines: list[str] = []
    run(tmp_path, out=lines.append)
    assert any(line.startswith("ballista") and " P=1 " in line for line in lines)
    assert not any(" N=" in line for line in lines)


def test_measured_runs_use_count_and_warmup_uses_checksum(tmp_path):
    """Result mode A: the reference and warm-up runs validate the checksum, the measured and
    control runs report rows only."""
    factory = make_factory()
    summary = run(tmp_path, cfg=config(result_mode="a"), factory=factory)
    df = rows(summary)
    assert df["valid"].all() and summary.ok
    assert df.filter(pl.col("is_reference"))["checksum"].is_not_null().all()
    for variant in ("polars_bio", "ballista"):
        b = block(df, variant)
        assert b.filter(pl.col("is_warmup"))["checksum"].is_not_null().all()
        assert b.filter(~pl.col("is_warmup"))["checksum"].is_null().all()
    assert df.filter(pl.col("is_control"))["checksum"].is_null().all()
    modes = {(variant, mode) for variant, _, mode in factory.modes}
    assert modes == {
        ("polars_bio_ref", "checksum"), ("polars_bio", "checksum"), ("polars_bio", "count"),
        ("ballista", "checksum"), ("ballista", "count"), ("polars_bio_control", "count"),
    }


def test_failed_validation_invalidates_measured_runs(tmp_path):
    """Result mode A: the measured runs report rows only, so a wrong result with the right row
    count is caught by the warm-up (validating) run - and then the block's measured runs of
    that scenario are invalid too."""
    def args_for(variant, n, scenario):
        return ["--checksum", "0x00000000000000bb"] if (variant, scenario.op) == ("ballista", "merge") else []

    df = rows(run(tmp_path, cfg=config(result_mode="a"), factory=make_factory(args_for)))
    bad = block(df, "ballista").filter(pl.col("op") == "merge")
    assert bad.height == 3 and not bad["valid"].any()
    measured = bad.filter(~pl.col("is_warmup"))
    assert all(r.startswith("validation run invalid: checksum") for r in measured["invalid_reason"])
    assert block(df, "ballista").filter(pl.col("op") != "merge")["valid"].all()


def test_configured_skip_writes_one_row_and_runs_nothing(tmp_path):
    """A `skip` entry of the configuration: the cell is not run (no warm-up, no measured run, no
    EXPLAIN), it gets one row with the reason, and it is an expected invalid row."""
    cfg = config(result_mode="a", explain=True,
                 skip=[{"variant": "ballista", "op": "merge", "reason": "overlap only in this variant"}])
    factory = make_factory()
    summary = run(tmp_path, cfg=cfg, factory=factory)
    df = rows(summary)
    skipped = block(df, "ballista").filter(pl.col("op") == "merge")
    assert skipped["invalid_reason"].to_list() == ["skipped by configuration: overlap only in this variant"]
    assert not any(v == "ballista" and sid == "merge/1" for v, sid, _ in factory.modes)
    assert block(df, "ballista").filter(pl.col("op") == "overlap")["valid"].all()
    assert block(df, "polars_bio").filter(pl.col("op") == "merge")["valid"].all()
    assert summary.ok and summary.failures == []


def test_count_runs_with_wrong_rows_are_invalid(tmp_path):
    def args_for(variant, n, scenario):
        return ["--rows", "4"] if (variant, scenario.op) == ("ballista", "merge") else []

    bad = rows(run(tmp_path, cfg=config(result_mode="a"), factory=make_factory(args_for)))
    bad = bad.filter(~pl.col("valid"))
    assert bad.height == 3 and set(bad["invalid_reason"]) == {"row count 4 ≠ reference 3"}


def test_sail_runs_full_in_result_mode_a(tmp_path):
    factory = make_factory()
    summary = run(tmp_path, cfg=config(result_mode="a", variants=["sail"]), factory=factory)
    assert rows(summary)["valid"].all()
    assert {mode for variant, _, mode in factory.modes if variant == "sail"} == {"full"}
    assert block(rows(summary), "sail")["checksum"].is_not_null().all()


def test_full_series_never_asks_for_another_mode(tmp_path):
    factory = make_factory()
    run(tmp_path, cfg=config(result_mode="full"), factory=factory)
    assert {mode for _, _, mode in factory.modes} == {"full"}


def _alive(pid: int) -> bool:
    try:
        state = Path(f"/proc/{pid}/stat").read_text().split(")")[-1].split()[0]
    except (FileNotFoundError, ProcessLookupError):
        # ProcessLookupError: the process was reaped between opening its stat file and reading it.
        return False
    return state != "Z"


def test_execute_measures_the_cpu_time_of_the_runner(tmp_path):
    """The CPU time of the runner and of the children it waited for, not the time it slept, and not the
    CPU time of an earlier run."""
    burn = "import time\nwhile time.process_time() < 0.5: pass"
    child = f"import subprocess, sys; subprocess.run([sys.executable, '-c', {burn!r}])"

    def cpu_s(code: str) -> float:
        command = Command([sys.executable, "-c", code], dict(os.environ), tmp_path)
        return orch.execute(command, timeout_s=30, mem_floor=0, probe=probe(), scratch=tmp_path).cpu_s

    assert 0.5 <= cpu_s(burn) < 1.5
    assert 0.5 <= cpu_s(child) < 1.5
    assert cpu_s("import time; time.sleep(0.7)") < 0.4


def test_execute_kills_what_the_runner_left_behind(tmp_path):
    """A runner that exits while its child still runs (the Python flight runner killed alone,
    bench_client still running): the child must not live on into the next run."""
    pid_file = tmp_path / "child.pid"
    command = Command(["sh", "-c", f"sleep 60 & echo $! > {pid_file}; exit 3"], dict(os.environ), tmp_path)
    outcome = orch.execute(command, timeout_s=30, mem_floor=0, probe=probe(), scratch=tmp_path)
    assert outcome.returncode == 3
    child = int(pid_file.read_text())
    deadline = time.monotonic() + 5
    while _alive(child) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not _alive(child), f"process {child} outlived its runner"


def test_narrow_variants_keeps_the_yaml_order(tmp_path):
    """`--variants` narrows the series' variants; the order stays that of the YAML file."""
    cfg = config()
    narrowed = orch.narrow_variants(cfg, "ballista,polars_bio")
    assert narrowed.variants == ("polars_bio", "ballista")
    assert orch.narrow_variants(cfg, " polars_bio ").variants == ("polars_bio",)


@pytest.mark.parametrize("requested", ["sail", "nonsense", "", "polars_bio,"])
def test_narrow_variants_rejects_variants_outside_the_series(requested):
    with pytest.raises(orch.ConfigError):
        orch.narrow_variants(config(), requested)


def test_main_rejects_an_unknown_variant_with_code_2(tmp_path, capsys):
    cfg = tmp_path / "series.yaml"
    cfg.write_text(yaml.safe_dump({
        "series": "s", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "control": {"op": "overlap", "pair": "1-2"},
        "variants": ["polars_bio"], "parallelism": [1], "seed": 1,
    }))
    assert orch.main([str(cfg), "--variants", "sail", "--results-dir", str(tmp_path / "results")]) == 2
    assert "--variants" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()


def test_series_records_the_variants_filter(tmp_path):
    summary = run(tmp_path, orch.narrow_variants(config(), "polars_bio"), variants_filter=("polars_bio",))
    env = json.loads((summary.directory / "env.json").read_text())
    assert env["--variants"] == {"variants": "polars_bio"}
    assert "ballista P=1" not in env


# --- An engine per scenario --------------------------------------------------------------------


def test_every_scenario_runs_on_a_fresh_engine_with_its_runs_together(tmp_path):
    """In a block every scenario gets its own engine: start, warm-up, the rounds of that
    scenario one after another, stop - so the memory an engine keeps after a query never
    reaches another scenario. The order of the scenarios comes from the seed."""
    events: list[tuple] = []

    def customize(engine):
        original = engine.command

        def command(scenario, result_mode="full"):
            events.append(("run", engine.variant, scenario.id))
            return original(scenario, result_mode)

        engine.command = command
        engine.log = _Journal(engine.log, events)

    cfg = config(variants=["ballista"], repeats=3,
                 scenarios=[{"op": "overlap", "pair": "1-2"}, {"op": "merge", "dataset": 1},
                            {"op": "nearest", "pair": "1-2"}])
    df = rows(run(tmp_path, cfg=cfg, factory=make_factory(customize=customize)))
    measured = block(df, "ballista")
    order = list(dict.fromkeys(measured["scenario_id"]))
    assert sorted(order) == ["merge/1", "nearest/1-2", "overlap/1-2"]
    assert order == [s.id for s in orch.round_order(cfg, orch.Block("ballista", 1), "scenarios")]
    for scenario_id in order:
        runs = measured.filter(pl.col("scenario_id") == scenario_id)
        assert runs["rep"].to_list() == [0, 1, 2, 3]
    ballista = [e for e in events if e[1] == "ballista"]
    expected = []
    for scenario_id in order:
        expected += [("start", "ballista", 1)] + [("run", "ballista", scenario_id)] * 4 + [("stop", "ballista", 1)]
    assert ballista == expected


class _Journal(list):
    """The engine journal that also copies every entry into `events` (keeps the order of the
    engine's starts and stops among its runs)."""

    def __init__(self, journal, events):
        super().__init__()
        self.journal, self.events = journal, events

    def append(self, entry):
        self.journal.append(entry)
        self.events.append(entry)


# --- Emptying swap before every block -----------------------------------------------------------


def test_swap_is_emptied_before_every_block(tmp_path):
    """Before the control runs of every block (the previous block's engine is stopped), so that
    pages another block left in swap never come back during a measured run."""
    factory = make_factory()
    summary = run(tmp_path, factory=factory, swap_reset=lambda: factory.log.append(("swap reset",)))
    assert [e[:2] for e in factory.log if e[0] in ("start", "swap reset")] == [
        ("start", "polars_bio_ref"),
        ("swap reset",), ("start", "polars_bio"), ("start", "polars_bio"),
        ("swap reset",), ("start", "ballista"), ("start", "ballista"),
    ]
    assert summary.ok


def test_swap_is_emptied_before_a_repeated_block(tmp_path):
    factory = _control_times(tmp_path, [1.0, 2.0, 1.0, 1.0])
    resets: list[int] = []
    run(tmp_path, cfg=config(variants=["ballista"], control_tolerance=0.1), factory=factory,
        swap_reset=lambda: resets.append(1))
    assert len(resets) == 2


def test_failed_swap_reset_is_a_series_failure_and_the_block_still_runs(tmp_path):
    def swap_reset():
        raise orch.SwapResetError("not enough memory to take the pages back from swap")

    lines: list[str] = []
    summary = run(tmp_path, swap_reset=swap_reset, out=lines.append)
    assert summary.failures == [
        "polars_bio P=1: swap reset failed: not enough memory to take the pages back from swap",
        "ballista P=1: swap reset failed: not enough memory to take the pages back from swap",
    ]
    assert block(rows(summary), "ballista")["valid"].all()
    assert any("swap reset failed" in line for line in lines)


def test_swap_reset_command_runs_the_given_command(tmp_path):
    marker = tmp_path / "reset"
    orch.swap_reset_command(f"touch {marker}")()
    assert marker.exists()


def test_failing_swap_reset_command_names_its_error(tmp_path):
    reset = orch.swap_reset_command(f"{sys.executable} -c \"import sys; sys.exit('swapoff failed')\"")
    with pytest.raises(orch.SwapResetError, match="swapoff failed"):
        reset()


def test_main_empties_swap_before_the_preflight(tmp_path, monkeypatch):
    """With --swap-reset the series empties swap at the start (so the preflight finds it empty)
    and passes the command on to the blocks."""
    events: list[str] = []
    monkeypatch.setattr(orch, "swap_reset_command", lambda command: lambda: events.append(f"reset: {command}"))
    monkeypatch.setattr(orch, "preflight", lambda *args, **kwargs: events.append("preflight"))
    captured = {}

    def run_series(cfg, **kwargs):
        captured.update(kwargs)
        raise orch.SeriesError("stop here")

    monkeypatch.setattr(orch, "run_series", run_series)
    monkeypatch.setattr(orch.os, "sched_setaffinity", lambda *args: None)
    root = _fixture_data(tmp_path / "data")
    cfg = tmp_path / "series.yaml"
    cfg.write_text(yaml.safe_dump({
        "series": "s", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "control": {"op": "overlap", "pair": "1-2"},
        "variants": ["polars_bio"], "parallelism": [1], "seed": 1,
    }))
    orch.main([str(cfg), "--data-root", str(root), "--results-dir", str(tmp_path / "results"),
               "--swap-reset", "sudo -n /usr/local/sbin/reset-swap"])
    assert events == ["reset: sudo -n /usr/local/sbin/reset-swap", "preflight"]
    captured["swap_reset"]()
    assert events[-1] == "reset: sudo -n /usr/local/sbin/reset-swap"


def test_main_stops_when_the_swap_reset_fails(tmp_path, monkeypatch, capsys):
    root = _fixture_data(tmp_path / "data")
    cfg = tmp_path / "series.yaml"
    cfg.write_text(yaml.safe_dump({
        "series": "s", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "control": {"op": "overlap", "pair": "1-2"},
        "variants": ["polars_bio"], "parallelism": [1], "seed": 1,
    }))
    code = orch.main([str(cfg), "--data-root", str(root), "--results-dir", str(tmp_path / "results"),
                      "--swap-reset", "false"])
    assert code == 2
    assert "swap reset" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()


# --- Sampled PSS --------------------------------------------------------------------------------


def _pss_values(table):
    """A probe.pss that returns, for every pid, the next value of its list (the last one repeats)."""
    calls: dict[int, int] = {}

    def pss(pid):
        values = table[pid]
        i = calls.get(pid, 0)
        calls[pid] = i + 1
        pss_value = values[min(i, len(values) - 1)]
        return {"pss": pss_value, "pss_anon": pss_value * 3 // 4, "pss_file": pss_value // 4, "pss_shmem": 0}

    return pss


def test_pss_of_the_engine_and_the_runner_is_sampled_during_a_run(tmp_path, monkeypatch):
    """Engine processes by name, the runner's whole process group as `runner`; the base PSS of
    the engine processes is read before the run."""
    monkeypatch.setattr(orch, "PSS_INTERVAL_S", 0.0)
    runner_pids: list[int] = []

    def group_pids(pgrp):
        runner_pids.append(pgrp)
        return [pgrp]

    def pss(pid):
        if pid in (4242, 4243):
            value = {4242: 400, 4243: 800}[pid]
        else:
            value = 40
        return {"pss": value, "pss_anon": value // 2, "pss_file": value // 8, "pss_shmem": value // 8}

    def customize(engine):
        if engine.variant == "ballista":
            engine.pids = {"executor_1": 4242, "executor_2": 4243}

    def args_for(variant, n, scenario):
        return ["--sleep", "0.3"]

    summary = run(tmp_path, cfg=config(variants=["ballista"]), factory=make_factory(args_for, customize),
                  probe=probe(pss=pss, group_pids=group_pids))
    b = block(rows(summary), "ballista")
    assert set(b["peak_pss"]) == {json.dumps({"executor_1": 400, "executor_2": 800, "runner": 40})}
    assert set(b["peak_pss_sum"]) == {1240}
    assert set(b["peak_pss_anon_sum"]) == {620}
    assert set(b["peak_pss_file_sum"]) == {155}
    assert set(b["peak_pss_shmem_sum"]) == {155}
    assert set(b["base_pss"]) == {json.dumps({"executor_1": 400, "executor_2": 800})}
    assert (b["pss_samples"] >= 2).all()
    assert runner_pids and all(pid != os.getpid() for pid in runner_pids)


def test_peak_pss_sum_is_the_largest_sum_of_one_sample(tmp_path, monkeypatch):
    """Two processes peaking at different moments: the peak of the sum is that of one sample,
    not the sum of the processes' own peaks (which `peak_pss` keeps)."""
    monkeypatch.setattr(orch, "PSS_INTERVAL_S", 0.0)
    table = {4242: [0, 100, 300, 100], 4243: [0, 300, 100, 100]}
    pss_fn = _pss_values(table)

    def probe_pss(pid):
        return pss_fn(pid) if pid in table else {"pss": 0, "pss_anon": 0, "pss_file": 0, "pss_shmem": 0}

    def customize(engine):
        if engine.variant == "ballista":
            engine.pids = {"executor_1": 4242, "executor_2": 4243}

    cfg = config(variants=["ballista"], scenarios=[{"op": "overlap", "pair": "1-2"}], warmup=0, repeats=1)
    summary = run(tmp_path, cfg=cfg, factory=make_factory(lambda v, n, s: ["--sleep", "0.5"], customize),
                  probe=probe(pss=probe_pss))
    b = block(rows(summary), "ballista")
    assert b.height == 1
    assert json.loads(b["peak_pss"][0]) == {"executor_1": 300, "executor_2": 300, "runner": 0}
    assert b["peak_pss_sum"][0] == 400
    assert json.loads(b["base_pss"][0]) == {"executor_1": 0, "executor_2": 0}


def test_pss_of_a_vanished_process_is_left_out(tmp_path, monkeypatch):
    monkeypatch.setattr(orch, "PSS_INTERVAL_S", 0.0)

    def pss(pid):
        if pid == 4243:
            raise FileNotFoundError(f"/proc/{pid}/smaps_rollup")
        return {"pss": 100, "pss_anon": 60, "pss_file": 40, "pss_shmem": 0}

    def customize(engine):
        if engine.variant == "ballista":
            engine.pids = {"executor_1": 4242, "executor_2": 4243}

    summary = run(tmp_path, cfg=config(variants=["ballista"]), factory=make_factory(customize=customize),
                  probe=probe(pss=pss))
    b = block(rows(summary), "ballista")
    assert b["valid"].all()
    assert set(b["base_pss"]) == {json.dumps({"executor_1": 100})}
    assert all(set(json.loads(p)) == {"executor_1", "runner"} for p in b["peak_pss"])


def test_skipped_runs_have_no_pss(tmp_path):
    cfg = config(skip=[{"variant": "ballista", "scenario": "merge/1", "reason": "too big"}])
    df = rows(run(tmp_path, cfg=cfg))
    skipped = block(df, "ballista").filter(pl.col("scenario_id") == "merge/1")
    assert skipped.height == 1
    assert skipped.select("peak_pss", "peak_pss_sum", "base_pss", "pss_samples").null_count().row(0) == (1, 1, 1, 1)



# Result mode parquet (the write Parquet variants): the run's directory, the checks of its files,
# their removal, the Dirty + Writeback samples.

def parquet_setup(tmp_path, args_for, **config_overrides):
    """A series of polars_bio_parquet at P = 1 on overlap 1-2: the reference reports the checksum
    of the fake files of 3 rows; the parquet engine's runner gets `args_for(scenario)`."""
    from tests.bench import fake_parquet

    engines = []

    def args(variant, n, scenario):
        if variant == "polars_bio_parquet":
            return args_for(scenario)
        return ["--rows", "3", "--checksum", fake_parquet.checksum(scenario.op, 3)]

    def customize(engine):
        engine.writes_parquet = engine.variant == "polars_bio_parquet"
        engines.append(engine)

    cfg = config(
        variants=["polars_bio_parquet"], scenarios=[{"op": "overlap", "pair": "1-2"}], result_mode="a",
        output_dir=str(tmp_path / "bench_output"), **config_overrides,
    )
    return cfg, make_factory(args, customize), engines


def parquet_rows(summary):
    import polars as pl

    df = pl.read_parquet(summary.parquet)
    return df.filter(pl.col("variant") == "polars_bio_parquet").sort("rep")


def test_parquet_run_records_files_and_removes_them(tmp_path):
    cfg, factory, engines = parquet_setup(tmp_path, lambda scenario: ["--rows", "3"])
    summary = run(tmp_path, cfg, factory=factory)
    rows = parquet_rows(summary)
    assert rows["valid"].to_list() == [True, True, True]
    assert rows["output_files"].to_list() == [2, 2, 2]
    assert all(b > 0 for b in rows["output_bytes"].to_list())
    assert rows["output_schema"][0].startswith("chrom_1:BYTE_ARRAY/String/")
    assert rows["sync_s"].to_list() == [0.125, 0.125, 0.125]
    dirs = [d for e in engines for d in e.parquet_dirs]
    assert len(dirs) == 3 and len(set(dirs)) == 3, "every run writes into a directory of its own"
    assert all(not d.exists() for d in dirs)
    assert not any((tmp_path / "bench_output").iterdir()), "the series' output directory is removed"


def test_validating_parquet_run_checks_the_checksum_of_the_files(tmp_path):
    """The warm-up reads the files back: the row carries their checksum, that of the reference."""
    from tests.bench import fake_parquet

    cfg, factory, _ = parquet_setup(tmp_path, lambda scenario: ["--rows", "3"])
    rows = parquet_rows(run(tmp_path, cfg, factory=factory))
    warmup = rows.filter(rows["is_warmup"])
    assert warmup["checksum"].to_list() == [fake_parquet.checksum("overlap", 3)]
    assert warmup["valid"].to_list() == [True]
    measured = rows.filter(~rows["is_warmup"])
    assert measured["checksum"].to_list() == [None, None], "measured runs check only the rows"


def test_wrong_rows_in_files_fail_the_warm_up(tmp_path):
    """Files whose rows differ from the reference (here: shifted values) fail the warm-up's
    checksum, and the measured runs of the scenario are invalidated with it."""
    from tests.bench import fake_parquet

    def args(variant, n, scenario):
        if variant == "polars_bio_parquet":
            return ["--rows", "3"]
        return ["--rows", "3", "--checksum", fake_parquet.checksum(scenario.op, 4)]

    def customize(engine):
        engine.writes_parquet = engine.variant == "polars_bio_parquet"

    cfg = config(variants=["polars_bio_parquet"], scenarios=[{"op": "overlap", "pair": "1-2"}], result_mode="a",
                 output_dir=str(tmp_path / "bench_output"))
    rows = parquet_rows(run(tmp_path, cfg, factory=make_factory(args, customize)))
    warmup = rows.filter(rows["is_warmup"])
    assert warmup["output_files"].to_list() == [2], "the warm-up wrote and read its files"
    assert warmup["checksum"].to_list() == [fake_parquet.checksum("overlap", 3)]
    assert "≠ reference" in warmup["invalid_reason"][0]
    assert not rows["valid"].any()


def test_extra_file_invalidates_run(tmp_path):
    cfg, factory, _ = parquet_setup(tmp_path, lambda scenario: ["--rows", "3", "--extra-rows", "3"])
    rows = parquet_rows(run(tmp_path, cfg, factory=factory))
    measured = rows.filter(~rows["is_warmup"])
    assert not measured["valid"].any()
    assert all("rows in Parquet files 6 ≠ runner rows 3" in r for r in measured["invalid_reason"].to_list())


def test_unreadable_file_invalidates_run(tmp_path):
    """A file without its footer (a killed engine process) makes the run invalid, not the series fail."""
    cfg, factory, _ = parquet_setup(tmp_path, lambda scenario: ["--rows", "3", "--broken"])
    summary = run(tmp_path, cfg, factory=factory)
    rows = parquet_rows(summary)
    assert not rows["valid"].any()
    assert all("Parquet files unreadable" in r for r in rows["invalid_reason"].to_list())
    assert not any((tmp_path / "bench_output").iterdir())


def test_killed_parquet_run_leaves_no_files(tmp_path):
    cfg, factory, engines = parquet_setup(
        tmp_path, lambda scenario: ["--rows", "3", "--sleep", "30"], timeout_s=2, repeats=1, warmup=1,
    )
    rows = parquet_rows(run(tmp_path, cfg, factory=factory))
    assert "timeout" in rows["invalid_reason"][0]
    dirs = [d for e in engines for d in e.parquet_dirs]
    assert dirs and all(not d.exists() for d in dirs)
    assert not any((tmp_path / "bench_output").iterdir())


def test_dirty_writeback_peak_is_sampled(tmp_path):
    """Dirty + Writeback is read before the run and in every sample: with a value that grows by 1
    at every read, the peak is the base plus the number of samples."""
    import itertools

    counter = itertools.count(1)
    cfg, factory, _ = parquet_setup(tmp_path, lambda scenario: ["--rows", "3", "--sleep", "1.2"], repeats=1)
    rows = parquet_rows(run(tmp_path, cfg, factory=factory, probe=probe(dirty_writeback=lambda: next(counter))))
    for row in rows.iter_rows(named=True):
        assert row["pss_samples"] >= 2
        assert row["peak_dirty_writeback"] - row["base_dirty_writeback"] == row["pss_samples"]


def test_run_after_a_killed_parquet_run_is_valid(tmp_path):
    """The killed run's directory is gone; the next scenario writes into a new one and is valid."""
    from tests.bench import fake_parquet

    engines = []

    def args(variant, n, scenario):
        if variant == "polars_bio_parquet":
            return ["--rows", "3", *(["--sleep", "30"] if scenario.op == "overlap" else [])]
        return ["--rows", "3", "--checksum", fake_parquet.checksum(scenario.op, 3)]

    def customize(engine):
        engine.writes_parquet = engine.variant == "polars_bio_parquet"
        engines.append(engine)

    cfg = config(variants=["polars_bio_parquet"], result_mode="a", timeout_s=2, repeats=1,
                 output_dir=str(tmp_path / "bench_output"))
    rows = parquet_rows(run(tmp_path, cfg, factory=make_factory(args, customize)))
    overlap = rows.filter(pl.col("op") == "overlap")
    merge = rows.filter(pl.col("op") == "merge")
    assert "timeout" in overlap["invalid_reason"][0]
    assert merge["valid"].all() and merge.height == 2
    dirs = [d for e in engines for d in e.parquet_dirs]
    assert len(dirs) == len(set(dirs)) and all(not d.exists() for d in dirs)


def test_interrupted_series_removes_its_output(tmp_path, monkeypatch):
    """Ctrl-C, SIGTERM or SIGHUP during a write Parquet block: the series' output directory goes."""
    calls = []

    def settle(seconds):
        calls.append(seconds)
        if len(calls) == 6:  # in the block, after its first runs
            raise KeyboardInterrupt("test")

    monkeypatch.setattr(orch, "_settle", settle)
    cfg, factory, engines = parquet_setup(tmp_path, lambda scenario: ["--rows", "3"], settle_s=0.01)
    with pytest.raises(KeyboardInterrupt):
        run(tmp_path, cfg, factory=factory)
    assert [d for e in engines for d in e.parquet_dirs], "the block wrote before the interruption"
    assert not any((tmp_path / "bench_output").iterdir())


def test_files_written_after_a_kill_are_removed_before_the_next_scenario(tmp_path):
    """A task of a killed job may still write when its run's directory is gone: once the engine is
    stopped, the series' output directory is cleared before the next scenario starts."""
    from tests.bench import fake_parquet

    late_files, seen = [], []

    def args(variant, n, scenario):
        if variant == "polars_bio_parquet":
            return ["--rows", "3", *(["--sleep", "30"] if scenario.op == "overlap" else [])]
        return ["--rows", "3", "--checksum", fake_parquet.checksum(scenario.op, 3)]

    def customize(engine):
        engine.writes_parquet = engine.variant == "polars_bio_parquet"
        if not engine.writes_parquet:
            return
        stop, command = engine.stop, engine.command

        def late_stop(grace_s=None):
            stop(grace_s)
            if grace_s is not None and engine.parquet_dirs:  # the hard stop after a killed run
                late = engine.parquet_dirs[-1].parent / "late-part-0.parquet"
                late.write_bytes(b"PAR1")
                late_files.append(late)

        def checking_command(scenario, result_mode="full", parquet_dir=None):
            seen.append([f.exists() for f in late_files])
            return command(scenario, result_mode, parquet_dir=parquet_dir)

        engine.stop, engine.command = late_stop, checking_command

    cfg = config(variants=["polars_bio_parquet"], result_mode="a", timeout_s=2, repeats=1,
                 output_dir=str(tmp_path / "bench_output"))
    run(tmp_path, cfg, factory=make_factory(args, customize))
    assert late_files, "the overlap run was killed and its engine stopped hard"
    after_kill = [s for s in seen if s]
    assert after_kill and not any(any(s) for s in after_kill), "a late file was still there at the next run"



def test_a_file_check_that_cannot_start_invalidates_only_its_run(tmp_path, monkeypatch):
    """An OSError starting the reader process (no memory, the environment changed) makes the run
    invalid; the series goes on."""
    def broken(op, directory, *, checksum):
        raise OSError("cannot start the reader")

    monkeypatch.setattr(orch.parquet_out, "inspect", broken)
    cfg, factory, _ = parquet_setup(tmp_path, lambda scenario: ["--rows", "3"])
    summary = run(tmp_path, cfg, factory=factory)
    rows = parquet_rows(summary)
    assert rows.height == 3 and not rows["valid"].any()
    assert all("Parquet files not checked: OSError" in r for r in rows["invalid_reason"].to_list())


def _swapping_ballista_overlap(tmp_path):
    """Arguments and a probe with which the first run of overlap on Ballista swaps out 18 pages."""
    marker = tmp_path / "swap"

    def args_for(variant, n, scenario):
        return ["--touch", str(marker)] if (variant, scenario.op) == ("ballista", "overlap") else []

    return args_for, probe(pswpout=lambda: 18 if marker.exists() else 0)


def test_swap_does_not_fail_a_check_only_series_but_is_reported(tmp_path):
    """The warm-up swapped, so in result mode A the measured runs are invalid too: the rows say so and
    the summary names them, yet the engines work and the series is OK."""
    args_for, swapping = _swapping_ballista_overlap(tmp_path)
    cfg = config(check_only=True, result_mode="a")
    summary = run(tmp_path, cfg=cfg, factory=make_factory(args_for), probe=swapping)
    assert summary.ok and (summary.invalid, summary.expected, summary.unexpected) == (3, 0, [])
    assert rows(summary).filter(~pl.col("valid"))["invalid_reason"].to_list() == [
        "swap: pswpout +18", *["validation run invalid: swap: pswpout +18"] * 2]
    lines = orch.summary_lines("test", summary)
    assert lines[0].startswith("test OK: runs 18, invalid 3 (expected 0)")
    assert "3 runs" in lines[1] and "swap" in lines[1]
    assert lines[2] == "  machine: ballista P=1 overlap/1-2: swap: pswpout +18"


def test_swap_fails_a_series_that_measures(tmp_path):
    args_for, swapping = _swapping_ballista_overlap(tmp_path)
    summary = run(tmp_path, cfg=config(result_mode="a"), factory=make_factory(args_for), probe=swapping)
    assert not summary.ok and len(summary.unexpected) == 3


def test_a_wrong_result_fails_a_check_only_series(tmp_path):
    summary = run(tmp_path, cfg=config(check_only=True), factory=make_factory(_wrong_ballista_merge))
    assert not summary.ok and len(summary.unexpected) == 3
