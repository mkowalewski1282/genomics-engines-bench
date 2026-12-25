"""Orchestrator of a measurement series: the reference run, then blocks (variant × P) — swap
emptied (with --swap-reset), control runs, the scenarios in a random order derived from the seed,
each on a freshly started engine (warm-up, then its rounds one after another), control runs —
with validation of every run and one result row per run. Block CPUs come from the machine layout
(bench/cpus.py); a block with a P larger than the number of CPUs outside the system core is
skipped with a stated reason (one row per scenario) and does not spoil the exit code.

Usage (a measurement series: only on an idle machine, see README, Run protocol):
    uv run python -m bench.orchestrator bench/conf/smoke.yaml [--ballista-profile debug] \
        [--swap-reset "sudo -n /usr/local/sbin/reset-swap"]
Exit codes: 0 — the series passed (every invalid run is on the expected_invalid list);
1 — unexpected invalid runs or interrupted blocks; 2 — a configuration error, missing data or
missing binaries (before the first measurement)."""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import hashlib
import itertools
import json
import os
import platform
import resource
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from importlib.metadata import version
from pathlib import Path
from typing import Callable

from bench import metrics, parquet_out, preflight as preflight_checks
from bench.config import (
    Block, ConfigError, Scenario, SeriesConfig, blocks, check_data, load, round_order,
)
from bench.cpus import CpuLayout, max_parallelism, read_layout, uses_smt
from bench.data.datasets import data_dir
from bench.engines import (
    BALLISTA_DIR, CONTROL_THREADS, CONTROL_VARIANT, PROFILES, REFERENCE_VARIANT, REPO, Command,
    ballista_binary, ballista_build_info, dfd_binary, dfd_build_info, make_engine, uses_ballista, uses_dfd,
)
from bench.procutil import EngineError
from bench.results import ResultsWriter, to_parquet
from bench.validity import (
    VALIDATION_INVALID, Expected, caused_by_machine, control_drift, invalid_reasons, parse_report, stderr_tail,
)

#: How often, in seconds, the orchestrator checks the runner (time limit, memory guard).
POLL_S = 0.2
#: Memory guard: when MemAvailable falls below this value the run is aborted, before the system
#: starts swapping heavily or brings WSL down.
MEM_FLOOR_BYTES = 300 * 2**20
#: A block with control-run drift is repeated once.
MAX_BLOCK_ATTEMPTS = 2
#: After a timeout, the memory guard or a process death the engine is restarted; a process that
#: does not exit within this time after SIGTERM gets SIGKILL.
HARD_STOP_GRACE_S = 3.0
#: Reason in the rows of a block whose P exceeds the number of CPUs outside the system core —
#: these rows are expected: the series goes on and passes, and the report shows the gap.
SKIPPED_P_REASON = "skipped: P exceeds available CPUs"
#: Prefix of the reason of a cell the configuration skips (`skip`, bench/config.py).
SKIPPED_BY_CONFIG = "skipped by configuration: "
#: How often, in seconds, the PSS of the engine processes and the runner is sampled during a run.
#: Reading smaps_rollup walks a process's page tables (~10 ms per GiB resident, on the system
#: core, where the client also runs), so it is sampled less often than the runner is polled.
PSS_INTERVAL_S = 0.5
#: How long the swap reset command may take (it moves the pages in swap back to memory).
SWAP_RESET_TIMEOUT_S = 600

_METRIC_KEYS = (
    "valid", "invalid_reason", "rows", "checksum", "t_total_s", "wall_s", "phases", "extra",
    "peak_rss", "peak_rss_sum", "base_rss", "peak_pss", "peak_pss_sum", "peak_pss_anon_sum",
    "peak_pss_file_sum", "peak_pss_shmem_sum", "base_pss", "pss_samples", "shuffle_bytes", "broadcast_bytes",
    "pswpout_delta", "pswpin_delta", "sync_s", "output_files", "output_bytes", "output_schema",
    "peak_dirty_writeback", "base_dirty_writeback",
)


@dataclass
class Probe:
    """Sources of system metrics (bench/metrics.py) — replaced in tests."""

    mem_available: Callable[[], int] = metrics.mem_available
    pswpout: Callable[[], int] = metrics.pswpout
    pswpin: Callable[[], int] = metrics.pswpin
    peak_rss: Callable[[int], int] = metrics.peak_rss
    reset_peak_rss: Callable[[int], None] = metrics.reset_peak_rss
    rss: Callable[[int], int] = metrics.rss
    dir_size: Callable[[Path], int] = metrics.dir_size
    pss: Callable[[int], dict[str, int]] = metrics.pss
    group_pids: Callable[[int], list[int]] = metrics.group_pids
    swap_used: Callable[[], int] = metrics.swap_used
    dirty_writeback: Callable[[], int] = metrics.dirty_writeback


@dataclass
class Outcome:
    """Result of one runner execution."""

    returncode: int
    stdout: str
    stderr: str
    killed: str | None
    wall_s: float
    #: CPU time (user + system) of the runner and of the child processes it waited for, from its start
    #: to its end.
    cpu_s: float


@dataclass
class SeriesSummary:
    directory: Path
    parquet: Path
    rows: int = 0
    invalid: int = 0
    #: Invalid runs that are expected: those matching the configuration's expected_invalid list,
    #: and the rows of P values skipped because P exceeds the available CPUs.
    expected: int = 0
    #: Remaining invalid runs: "variant P=p scenario: reason".
    unexpected: list[str] = field(default_factory=list)
    #: In a check_only series: the runs that are invalid only because of the machine, as above.
    machine: list[str] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.unexpected and not self.failures


class SeriesError(RuntimeError):
    """Series aborted: a scenario without a reference result."""


class SwapResetError(RuntimeError):
    """The swap reset command failed (its message names the reason)."""


def swap_reset_command(command: str) -> Callable[[], None]:
    """A function that runs `command` (split as a shell would) to empty swap, e.g. `sudo -n
    /usr/local/sbin/reset-swap` on WSL2 (swapoff + swapon); it raises SwapResetError when the
    command fails, with the end of its output."""
    argv = shlex.split(command)

    def reset() -> None:
        try:
            done = subprocess.run(argv, capture_output=True, text=True, timeout=SWAP_RESET_TIMEOUT_S)
        except (OSError, subprocess.SubprocessError) as e:
            raise SwapResetError(f"{command}: {e}") from e
        if done.returncode != 0:
            raise SwapResetError(
                f"{command}: exit code {done.returncode}: {stderr_tail(done.stderr or done.stdout)}"
            )

    return reset


class PssSampler:
    """Proportional set size (PSS, bench/metrics.py) of the engine processes (by name) and of the
    runner's process group (`runner`: the runner and what it started, e.g. bench_client under the
    Python flight runner), sampled during a run. A shared page counts once in the sum - a file
    that 8 executors map counts 1/8 in each - unlike the sum of peak RSS. Keeps the peak of every
    process and the peaks of the sums of PSS and of its anonymous, file and shared-memory parts
    over the samples; a process that is gone is left out of a sample."""

    def __init__(self, probe: Probe, pids: dict[str, int]):
        self.probe, self.pids = probe, pids
        self.samples = 0
        self.peak: dict[str, int] = {}
        self.peak_sum = self.peak_anon = self.peak_file = self.peak_shmem = 0
        #: Dirty + Writeback of the system (file data waiting for the disk, in no process's PSS):
        #: before the run and its largest value in a sample.
        self.base_dirty: int | None = None
        self.peak_dirty: int | None = None

    def _dirty(self) -> int | None:
        try:
            return self.probe.dirty_writeback()
        except (OSError, KeyError, ValueError):
            return None

    def _read(self, pid: int) -> dict[str, int] | None:
        try:
            return self.probe.pss(pid)
        except (OSError, KeyError, ValueError):
            return None

    def base(self) -> dict[str, int]:
        """PSS of the engine processes before the run (as base_rss); also Dirty + Writeback."""
        self.base_dirty = self._dirty()
        values = {name: self._read(pid) for name, pid in self.pids.items()}
        return {name: v["pss"] for name, v in values.items() if v is not None}

    def sample(self, runner_pgrp: int) -> None:
        dirty = self._dirty()
        if dirty is not None:
            self.peak_dirty = dirty if self.peak_dirty is None else max(self.peak_dirty, dirty)
        try:
            runner = self.probe.group_pids(runner_pgrp)
        except OSError:
            runner = []
        targets = [*self.pids.items(), *(("runner", pid) for pid in runner)]
        per_process: dict[str, int] = {}
        total = anon = file = shmem = 0
        for name, pid in targets:
            v = self._read(pid)
            if v is None:
                continue
            per_process[name] = per_process.get(name, 0) + v["pss"]
            total, anon = total + v["pss"], anon + v["pss_anon"]
            file, shmem = file + v["pss_file"], shmem + v["pss_shmem"]
        if not per_process:
            return
        self.samples += 1
        for name, value in per_process.items():
            self.peak[name] = max(self.peak.get(name, 0), value)
        self.peak_sum = max(self.peak_sum, total)
        self.peak_anon = max(self.peak_anon, anon)
        self.peak_file = max(self.peak_file, file)
        self.peak_shmem = max(self.peak_shmem, shmem)

    def measured(self) -> dict:
        dirty = {"peak_dirty_writeback": self.peak_dirty, "base_dirty_writeback": self.base_dirty}
        if not self.samples:
            return {"peak_pss": None, "peak_pss_sum": None, "peak_pss_anon_sum": None,
                    "peak_pss_file_sum": None, "peak_pss_shmem_sum": None, "pss_samples": 0, **dirty}
        return {
            **dirty,
            "peak_pss": json.dumps(self.peak),
            "peak_pss_sum": self.peak_sum,
            "peak_pss_anon_sum": self.peak_anon,
            "peak_pss_file_sum": self.peak_file,
            "peak_pss_shmem_sum": self.peak_shmem,
            "pss_samples": self.samples,
        }


def _settle(seconds: float) -> None:
    """Pause before a run (a separate function so that tests can replace it)."""
    time.sleep(seconds)


def _children_cpu_s() -> float:
    """CPU time of the finished child processes this process has waited for."""
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def execute(command: Command, *, timeout_s: float, mem_floor: int, probe: Probe, scratch: Path,
            dead: Callable[[], list[str]] = lambda: [],
            sample: Callable[[int], None] | None = None) -> Outcome:
    """Run the runner with its output going to files — pipes could deadlock a runner that floods
    stderr — while watching the time limit, the memory guard and the engine processes (`dead`:
    names of processes that died); kills the runner's whole process group - also after the
    runner has exited, so a child it left behind (bench_client under the Python flight runner)
    does not run on into the next run. `sample` (PssSampler.sample) gets the runner's process
    group at the start and then every PSS_INTERVAL_S."""
    out_path, err_path = scratch / "stdout.txt", scratch / "stderr.txt"
    killed: str | None = None
    cpu_before = _children_cpu_s()
    t0 = time.monotonic()
    with out_path.open("w") as out, err_path.open("w") as err:
        proc = subprocess.Popen(
            command.argv, cwd=command.cwd, env=command.env, stdout=out, stderr=err,
            start_new_session=True,
        )
        next_sample = t0
        try:
            while proc.poll() is None:
                if sample is not None and time.monotonic() >= next_sample:
                    sample(proc.pid)
                    next_sample = time.monotonic() + PSS_INTERVAL_S
                if time.monotonic() - t0 > timeout_s:
                    killed = "timeout"
                else:
                    available = probe.mem_available()
                    if available < mem_floor:
                        killed = (
                            f"memory guard: MemAvailable {available // 2**20} MiB "
                            f"< {mem_floor // 2**20} MiB"
                        )
                    else:
                        gone = dead()
                        if gone:
                            killed = f"process {', '.join(gone)} exited during the run"
                if killed:
                    break
                time.sleep(POLL_S)
        finally:
            # The group outlives its leader while a member lives; no member left -> ProcessLookupError.
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
    return Outcome(
        proc.returncode,
        out_path.read_text(errors="replace"),
        err_path.read_text(errors="replace"),
        killed,
        time.monotonic() - t0,
        # The engine processes are not among the finished children: they run on.
        _children_cpu_s() - cpu_before,
    )


def git_commit() -> str:
    """The repository HEAD; the suffix -dirty when tracked files have changes."""

    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()

    head = git("rev-parse", "HEAD") or "unknown"
    return f"{head}-dirty" if git("status", "--porcelain", "--untracked-files=no") else head


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "missing"


def engine_versions(profile: str, *, ballista: bool, sail: bool = False, dfd: bool = False) -> dict[str, str]:
    """Versions of the engines and libraries of a run; for a series with Ballista or
    datafusion-distributed, the SHA-256 sums of the binaries, for a series with Sail the build information and the SHA-256 sum of the
    native module of sail-genomics (so it is known exactly what was measured). Without Cargo.lock
    (an uninitialised Ballista submodule) the Ballista versions are "unknown" — a series without
    Ballista does not need its sources."""
    lock_file = BALLISTA_DIR / "Cargo.lock"
    lock = lock_file.read_text() if lock_file.is_file() else ""

    def locked(name: str) -> str:
        m = re.search(rf'name = "{re.escape(name)}"\nversion = "([^"]+)"', lock)
        return m.group(1) if m else "unknown"

    versions = {
        "polars_bio": version("polars-bio"),
        "pysail": version("pysail"),
        "pyspark": version("pyspark"),
        "ballista": f"{locked('ballista')} ({profile})",
        "datafusion_ballista": locked("datafusion"),
        "datafusion_bio_function_ranges": locked("datafusion-bio-function-ranges"),
        "python": platform.python_version(),
    }
    if ballista:
        for name in ("ballista_node", "bench_client"):
            versions[f"{name}_sha256"] = _sha256(ballista_binary(name, profile))
        try:
            info = ballista_build_info(profile)
        except (OSError, EngineError, ValueError, subprocess.SubprocessError) as e:
            info = {"error": str(e)[:200]}
        versions["ballista_coitrees_variant"] = str(info.get("coitrees_variant", "unknown"))
        versions["bench_client_version_info"] = json.dumps(info, sort_keys=True)
    if sail:
        try:
            info = preflight_checks.sail_build_info()
        except (OSError, ValueError, subprocess.SubprocessError, preflight_checks.ConfigError) as e:
            info = {"error": str(e)[:200]}
        versions["sail_genomics_build_info"] = json.dumps(info, sort_keys=True)
        versions["sail_genomics_native_sha256"] = native_module_sha256()
    if dfd:
        for name in ("dfd_worker", "dfd_bench_client"):
            versions[f"{name}_sha256"] = _sha256(dfd_binary(name, profile))
        try:
            info = dfd_build_info(profile)
        except (OSError, EngineError, ValueError, subprocess.SubprocessError) as e:
            info = {"error": str(e)[:200]}
        versions["datafusion_distributed"] = f"{info.get('datafusion_distributed', 'unknown')} ({profile})"
        versions["dfd_bench_client_version_info"] = json.dumps(info, sort_keys=True)
    return versions


def native_module_sha256() -> str:
    """SHA-256 of the native module of sail-genomics in the environment (found without importing it)."""
    import importlib.util

    package = importlib.util.find_spec("sail_genomics")
    if package is None or not package.submodule_search_locations:
        return "missing"
    modules = sorted(Path(next(iter(package.submodule_search_locations))).glob("_native*.so"))
    return hashlib.sha256(modules[0].read_bytes()).hexdigest() if modules else "missing"


def _engine_mode(engine, result_mode: str) -> str:
    """The result mode an engine can run (every engine of the series has result modes; an engine
    without them would deliver the whole result)."""
    return result_mode if engine.supports_result_modes else "full"


def _skipped(reason: str) -> dict:
    return {**dict.fromkeys(_METRIC_KEYS), "valid": False, "invalid_reason": reason}


def _invalidate(rows: list[dict], reason: str) -> list[dict]:
    for row in rows:
        row["valid"] = False
        row["invalid_reason"] = "; ".join(filter(None, [row["invalid_reason"], reason]))
    return rows


def _print(line: str) -> None:
    """Series progress as it happens — also when redirected to a file (hence flush)."""
    print(line, flush=True)


def _kind(*, reference: bool = False, position: str | None = None, warmup: bool = False, rep: int = 0) -> str:
    if reference:
        return "reference"
    if position is not None:
        return f"control {position} {rep}"
    return "warmup" if warmup else f"round {rep}"


def _start_line(variant: str, parallelism: int, kind: str, scenario_id: str) -> str:
    return f"{variant:<18} P={parallelism:<2} {kind:<16} {scenario_id:<14}   start"


def _progress(row: dict) -> str:
    kind = _kind(reference=row["is_reference"], position=row["control_position"],
                 warmup=row["is_warmup"], rep=row["rep"])
    t = f"{row['t_total_s']:9.3f} s" if row["t_total_s"] is not None else "        – s"
    status = "OK" if row["valid"] else f"INVALID: {row['invalid_reason']}"
    return (f"{row['variant']:<18} P={row['parallelism']:<2} {kind:<16} {row['scenario_id']:<14} "
            f"{t}  {status}")


class _Series:
    """State of one series: configuration, engines, metric sources, output and summary."""

    def __init__(self, cfg, factory, probe, mem_floor, directory, scratch, writer, out, summary, profile,
                 layout: CpuLayout, swap_reset: Callable[[], None] | None = None):
        self.cfg, self.factory, self.probe, self.mem_floor = cfg, factory, probe, mem_floor
        self.layout, self.swap_reset = layout, swap_reset
        self.directory, self.scratch, self.writer, self.out, self.summary = directory, scratch, writer, out, summary
        self.env_records: dict[str, dict[str, str]] = {}
        self.failed_logs = 0
        #: The write Parquet variants' runs: `<output_dir>/<series>-<time>/run-NNNNN` (measure).
        self.output_root = cfg.output_dir / f"{cfg.series}-{directory.name}"
        self.parquet_runs = 0
        self.git_commit = git_commit()
        self.versions = json.dumps(engine_versions(
            profile, ballista=uses_ballista(cfg.variants), sail=preflight_checks.uses_sail(cfg.variants),
            dfd=uses_dfd(cfg.variants),
        ))

    def record_env(self, label: str, engine) -> None:
        """Environment variables set by the tool for a block → the series' env.json."""
        self.env_records[label] = engine.env_record()
        (self.directory / "env.json").write_text(json.dumps(self.env_records, indent=2, sort_keys=True))

    def row(self, scenario: Scenario, variant: str, parallelism: int, cpus: tuple[int, ...] | None,
            rep: int, attempt: int, measured: dict, *, warmup=False,
            control_position: str | None = None, reference=False) -> dict:
        """A result row; `cpus` — the engine's CPUs, None — a skipped block (cpus "[]", smt null)."""
        return {
            "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
            "git_commit": self.git_commit,
            "engine_versions": self.versions,
            "series": self.cfg.series,
            "seed": self.cfg.seed,
            "scenario_id": scenario.id,
            "op": scenario.op,
            "pair": scenario.data,
            "algorithm": None,
            "variant": variant,
            "parallelism": parallelism,
            "cpus": json.dumps(list(cpus or ())),
            "smt": None if cpus is None else uses_smt(self.layout, cpus),
            "rep": rep,
            "attempt": attempt,
            "is_warmup": warmup,
            "is_control": control_position is not None,
            "is_reference": reference,
            "control_position": control_position,
            **measured,
        }

    def write(self, rows: list[dict]) -> None:
        for row in rows:
            self.writer.write(row)
            self.summary.rows += 1
            if row["valid"]:
                continue
            self.summary.invalid += 1
            reason = row["invalid_reason"] or ""
            if reason == SKIPPED_P_REASON or reason.startswith(SKIPPED_BY_CONFIG) or any(
                e.matches(row) for e in self.cfg.expected_invalid
            ):
                self.summary.expected += 1
            else:
                machine = self.cfg.check_only and caused_by_machine(reason)
                (self.summary.machine if machine else self.summary.unexpected).append(
                    f"{row['variant']} P={row['parallelism']} {row['scenario_id']}: {row['invalid_reason']}"
                )

    def skip_block(self, block: Block) -> None:
        """A block with a P larger than the CPU layout: the engine does not start, every scenario
        gets one row with the reason SKIPPED_P_REASON (the report shows a gap instead of
        silence)."""
        available = max_parallelism(self.layout)
        self.out(f"{block.label}: {SKIPPED_P_REASON} ({available} CPUs outside the system core)")
        self.write([
            self.row(scenario, block.variant, block.parallelism, None, 0, 1, _skipped(SKIPPED_P_REASON))
            for scenario in self.cfg.scenarios
        ])

    def explain(self, engine, block: Block, scenario: Scenario) -> bool:
        """An extra, unmeasured EXPLAIN ANALYZE run of the scenario, the last run on its engine:
        the plan with operator metrics goes to a file; it does not enter the results. A failure
        → the series summary (the series exits with code 1). True = the run was killed (the
        engine is then stopped hard)."""
        target = (self.directory / "explain" / f"{block.variant}-p{block.parallelism}"
                  / f"{scenario.id.replace('/', '_')}.txt")
        command = engine.explain_command(
            scenario, target, _engine_mode(engine, self.cfg.run_mode(validating=False))
        )
        if command is None:
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        self.out(f"{block.label}: EXPLAIN ANALYZE {scenario.id}")
        outcome = execute(
            command, timeout_s=self.cfg.timeout_s, mem_floor=self.mem_floor, probe=self.probe,
            scratch=self.scratch, dead=engine.dead,
        )
        if outcome.killed or outcome.returncode != 0 or not target.exists() or not target.stat().st_size:
            why = outcome.killed or stderr_tail(outcome.stderr)
            self.summary.failures.append(f"{block.label}: EXPLAIN ANALYZE {scenario.id}: {why}")
        return outcome.killed is not None

    def measure(self, engine, scenario: Scenario, expected: Expected | None,
                label: str, result_mode: str = "full") -> tuple[dict, bool]:
        """One run with metrics, the runner asked for `result_mode` (an engine without result
        mode A gets `full`). The second element: whether the engine must be restarted (the
        runner was killed or an engine process died).

        A write Parquet variant (`engine.writes_parquet`) writes into a directory of its own for
        every run, `<output_dir>/<series>-<time>/run-NNNNN`, never reused (a task of a killed job
        that still writes cannot add files to a later run), and removed after the run - also
        after a killed one."""
        if not getattr(engine, "writes_parquet", False):
            return self._measure(engine, scenario, expected, label, result_mode, None)
        self.parquet_runs += 1
        run_dir = self.output_root / f"run-{self.parquet_runs:05d}"
        run_dir.mkdir(parents=True)
        try:
            return self._measure(engine, scenario, expected, label, result_mode, run_dir)
        finally:
            shutil.rmtree(run_dir, ignore_errors=True)
            # The removal's metadata to the disk now, not during the next run.
            os.sync()

    def _measure(self, engine, scenario: Scenario, expected: Expected | None, label: str,
                 result_mode: str, parquet_dir: Path | None) -> tuple[dict, bool]:
        """`measure`; with `parquet_dir` (a write Parquet variant): after the run the files'
        footers give the rows (they must equal the runner's), their number, bytes and schema, and
        a validating run (`checksum`) takes its checksum from the files read back; a file that
        cannot be read (no footer) makes the run invalid."""
        result_mode = _engine_mode(engine, result_mode)
        # WSL2: memory freed by the previous run returns to the host after ~2 s, so runs started
        # at different intervals alternately hit warm and cold pages. The pause gives every run
        # the same starting state; outside WSL, a noise study decides whether it is needed.
        if self.cfg.settle_s > 0:
            _settle(self.cfg.settle_s)
        pids = engine.server_pids()
        base = {}
        for name, pid in pids.items():
            try:
                self.probe.reset_peak_rss(pid)
                base[name] = self.probe.rss(pid)
            except (OSError, KeyError):
                pass  # a dead process will be detected when the peak is read after the run
        sampler = PssSampler(self.probe, pids)
        base_pss = sampler.base()
        dirs = engine.shuffle_dirs()
        shuffle_before = sum(self.probe.dir_size(d) for d in dirs)
        swap_before, swap_in_before = self.probe.pswpout(), self.probe.pswpin()
        mark = engine.log_mark()
        command = (engine.command(scenario, result_mode) if parquet_dir is None
                   else engine.command(scenario, result_mode, parquet_dir=parquet_dir))
        outcome = execute(
            command, timeout_s=self.cfg.timeout_s,
            mem_floor=self.mem_floor, probe=self.probe, scratch=self.scratch, dead=engine.dead,
            sample=sampler.sample,
        )
        swap_delta = self.probe.pswpout() - swap_before
        swap_in_delta = self.probe.pswpin() - swap_in_before
        report = report_error = None
        if outcome.killed is None and outcome.returncode == 0:
            try:
                # The runner of a write Parquet variant reports no checksum (the files carry it).
                report = parse_report(outcome.stdout, "count" if parquet_dir is not None else result_mode)
            except ValueError as e:
                report_error = str(e)
        output: dict = {}
        file_reason = None
        if parquet_dir is not None and report is not None:
            try:
                info = parquet_out.inspect(scenario.op, parquet_dir, checksum=result_mode == "checksum")
                output = {"output_files": info["files"], "output_bytes": info["bytes"], "output_schema": info["schema"]}
                if info["rows"] != report["rows"]:
                    file_reason = f"rows in Parquet files {info['rows']} ≠ runner rows {report['rows']}"
                elif result_mode == "checksum":
                    report["checksum"] = info["checksum"]
            except ValueError as e:  # a file without its footer (a killed engine process)
                file_reason = f"Parquet files unreadable: {e}"
            except OSError as e:  # the reader process could not start: this run only is invalid
                file_reason = f"Parquet files not checked: {type(e).__name__}: {e}"
        reasons = invalid_reasons(
            returncode=outcome.returncode, killed=outcome.killed, report=report,
            report_error=report_error, expected=expected, pswpout_delta=swap_delta,
            pswpin_delta=swap_in_delta, stderr=outcome.stderr,
        )
        if file_reason is not None:
            reasons.append(file_reason)
        if reasons and outcome.stderr.strip():
            self.failed_logs += 1
            path = (self.directory / "logs" / "failed"
                    / f"{self.failed_logs:04d}-{label}-{scenario.id.replace('/', '_')}.stderr.txt")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(outcome.stderr)
        peak = {"runner": report["peak_rss_bytes"]} if report else {}
        dead = []
        for name, pid in pids.items():
            try:
                peak[name] = self.probe.peak_rss(pid)
            except (OSError, KeyError):
                dead.append(name)
        if dead and outcome.killed is None:
            reasons.append(f"process {', '.join(dead)} exited during the run")
        logged = engine.log_metrics(mark)
        broadcast = logged.pop("broadcast_bytes", None)
        extra = {**report["extra"], **logged, "client_cpu_s": round(outcome.cpu_s, 3)} if report else None
        measured = {
            "valid": not reasons,
            "invalid_reason": "; ".join(reasons) or None,
            "rows": report["rows"] if report else None,
            "checksum": report["checksum"] if report else None,
            "t_total_s": float(report["t_total_s"]) if report else None,
            "wall_s": outcome.wall_s,
            "phases": json.dumps(report["phases"]) if report else None,
            "extra": json.dumps(extra) if extra is not None else None,
            "peak_rss": json.dumps(peak) if peak else None,
            "peak_rss_sum": sum(peak.values()) if peak else None,
            "base_rss": json.dumps(base) if base else None,
            **sampler.measured(),
            "base_pss": json.dumps(base_pss) if base_pss else None,
            "shuffle_bytes": sum(self.probe.dir_size(d) for d in dirs) - shuffle_before if dirs else None,
            "broadcast_bytes": broadcast,
            "pswpout_delta": swap_delta,
            "pswpin_delta": swap_in_delta,
            "sync_s": report["extra"].get("sync_s") if report else None,
            "output_files": output.get("output_files"),
            "output_bytes": output.get("output_bytes"),
            "output_schema": output.get("output_schema"),
        }
        return measured, bool(outcome.killed or dead)

    def reference_pass(self) -> dict[str, Expected]:
        """The reference result of every scenario and of the control run: polars-bio on 1 partition."""
        engine = self.factory(REFERENCE_VARIANT, 1)
        expected: dict[str, Expected] = {}
        engine.start()
        try:
            for scenario in dict.fromkeys([*self.cfg.scenarios, self.cfg.control]):
                self.out(_start_line(REFERENCE_VARIANT, 1, "reference", scenario.id))
                measured, _ = self.measure(
                    engine, scenario, None, f"{REFERENCE_VARIANT}-p1",
                    self.cfg.run_mode(validating=True),
                )
                row = self.row(scenario, REFERENCE_VARIANT, 1, engine.cpus, 0, 1, measured, reference=True)
                self.write([row])
                self.out(_progress(row))
                if measured["rows"] is None:
                    raise SeriesError(
                        f"no reference result for {scenario.id}: {measured['invalid_reason']}"
                    )
                expected[scenario.id] = Expected(measured["rows"], measured["checksum"])
        finally:
            engine.stop()
        return expected

    def run_block(self, block: Block, attempt: int, expected: dict[str, Expected], rows: list[dict]) -> bool:
        """A block: control runs → for every scenario, in an order derived from the seed: engine
        start → warm-up → its rounds, one after another → (EXPLAIN ANALYZE) → engine stop →
        control runs. A fresh engine per scenario: an engine keeps memory after a query (the
        executors of Ballista several GiB at P = 8, the Sail server 2 GiB), so a scenario run
        after others found less free memory than one run first, and its time depended on its
        place in the block. The control runs measure the machine, so they run while no engine of
        the block is running. Rows go to `rows` as they are produced (the caller saves them also
        after an interruption). True = drift or invalid control runs."""
        engine = self.factory(block.variant, block.parallelism)
        control = self.factory(CONTROL_VARIANT, CONTROL_THREADS)
        self.record_env("control", control)
        self.record_env(block.label, engine)
        skipped: dict[str, str] = {}
        # Cells the configuration skips: one row each, never run (not in the warm-up, the rounds
        # or the EXPLAIN pass).
        configured = {s.id: r for s in self.cfg.scenarios if (r := self.cfg.skip_reason(s, block))}
        for scenario in self.cfg.scenarios:
            if scenario.id in configured:
                rows.append(self.row(scenario, block.variant, block.parallelism, None, 0, attempt,
                                     _skipped(SKIPPED_BY_CONFIG + configured[scenario.id])))
        # Result mode A: the measured runs report rows only, so a scenario whose validating
        # (warm-up) run was invalid has its measured runs of the block invalidated too.
        failed_validation: dict[str, str] = {}
        # A run killed on the block's engine (timeout, memory guard, a dead engine process): the
        # rest of its scenario is skipped and its engine is stopped hard.
        killed = False

        def run(scenario: Scenario, rep: int, *, warmup: bool = False,
                position: str | None = None) -> dict:
            is_control = position is not None
            if is_control:
                eng, variant, p = control, CONTROL_VARIANT, CONTROL_THREADS
            else:
                eng, variant, p = engine, block.variant, block.parallelism
            if not is_control and scenario.id in skipped:
                measured = _skipped(f"skipped: {skipped[scenario.id]}")
            else:
                self.out(_start_line(variant, p, _kind(position=position, warmup=warmup, rep=rep), scenario.id))
                measured, restart = self.measure(
                    eng, scenario, expected[scenario.id], f"{variant}-p{p}",
                    self.cfg.run_mode(validating=warmup),
                )
                if restart:
                    if is_control:
                        eng.restart(grace_s=HARD_STOP_GRACE_S)
                    else:
                        nonlocal killed
                        skipped[scenario.id] = measured["invalid_reason"]
                        killed = True
            if not is_control and self.cfg.result_mode == "a":
                if warmup and not measured["valid"]:
                    failed_validation[scenario.id] = measured["invalid_reason"]
                elif not warmup and measured["valid"] and scenario.id in failed_validation:
                    measured = {
                        **measured, "valid": False,
                        "invalid_reason": VALIDATION_INVALID + failed_validation[scenario.id],
                    }
            row = self.row(scenario, variant, p, eng.cpus, rep, attempt, measured, warmup=warmup,
                           control_position=position)
            rows.append(row)
            self.out(_progress(row))
            return row

        def controls(position: str) -> list[float]:
            """Times of the valid control runs from one end of the block."""
            times = []
            for rep in range(1, self.cfg.control_repeats + 1):
                row = run(self.cfg.control, rep, position=position)
                if row["valid"]:
                    times.append(row["t_total_s"])
            return times

        start = controls("start")
        for scenario in round_order(self.cfg, block, "scenarios"):
            if scenario.id in configured:
                continue
            killed = False
            engine.start()
            try:
                for _ in range(self.cfg.warmup):
                    run(scenario, 0, warmup=True)
                for r in range(1, self.cfg.repeats + 1):
                    run(scenario, r)
                if self.cfg.explain and scenario.id not in skipped:
                    killed = self.explain(engine, block, scenario) or killed
            finally:
                if killed:
                    engine.stop(grace_s=HARD_STOP_GRACE_S)
                    # Tasks of a killed job may have written after the run's directory was removed:
                    # with the engine stopped, its leftovers go too (later runs make new ones).
                    if getattr(engine, "writes_parquet", False):
                        shutil.rmtree(self.output_root, ignore_errors=True)
                else:
                    engine.stop()
        end = controls("end")
        reason = control_drift(
            start, end, repeats=self.cfg.control_repeats, tolerance=self.cfg.control_tolerance
        )
        if reason is None:
            return False
        _invalidate(rows, reason)
        return True

    def reset_swap(self, block: Block) -> None:
        """Empties swap before a block (its engine not started yet, the previous one stopped):
        pages earlier blocks left in swap would otherwise come back during measured runs and
        invalidate them (swap-in). A failure is a series failure; the block still runs."""
        if self.swap_reset is None:
            return
        before = self.probe.swap_used()
        try:
            self.swap_reset()
        except SwapResetError as e:
            self.summary.failures.append(f"{block.label}: swap reset failed: {e}")
            self.out(f"{block.label}: swap reset failed - {e}")
            return
        self.out(f"{block.label}: swap emptied ({before // 2**20} MiB were in swap)")

    def run_block_with_retry(self, block: Block, expected: dict[str, Expected]) -> None:
        for attempt in range(1, MAX_BLOCK_ATTEMPTS + 1):
            self.reset_swap(block)
            rows: list[dict] = []
            try:
                drifted = self.run_block(block, attempt, expected, rows)
            except EngineError as e:
                self.write(_invalidate(rows, f"block interrupted: {e}"))
                self.summary.failures.append(f"{block.label}: {e}")
                self.out(f"{block.label}: block interrupted - {e}")
                return
            except BaseException:
                self.write(_invalidate(rows, "series interrupted"))
                raise
            self.write(rows)
            if not drifted:
                return
            last = attempt == MAX_BLOCK_ATTEMPTS
            self.out(f"{block.label}: control run drift - {'block invalid' if last else 'repeating the block'}")


def _new_directory(results_dir: Path, series: str) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    for i in itertools.count():
        directory = results_dir / series / (stamp if i == 0 else f"{stamp}-{i}")
        try:
            directory.mkdir(parents=True)
            return directory
        except FileExistsError:
            continue


def narrow_variants(cfg: SeriesConfig, requested: str) -> SeriesConfig:
    """`cfg` with only the variants named in `requested` (comma-separated, `--variants`), in the order
    of the series' YAML file. A variant the series does not have is a ConfigError; skips of the
    variants left out no longer apply."""
    names = [name.strip() for name in requested.split(",")]
    if not names or any(not name for name in names):
        raise ConfigError(f"--variants: expected comma-separated variant names, got {requested!r}")
    unknown = [name for name in names if name not in cfg.variants]
    if unknown:
        raise ConfigError(f"--variants: {', '.join(unknown)} not among the series' variants {list(cfg.variants)}")
    return dataclasses.replace(cfg, variants=tuple(v for v in cfg.variants if v in names))


def run_series(
    cfg: SeriesConfig,
    *,
    data_root: Path,
    results_dir: Path,
    profile: str = "release",
    layout: CpuLayout | None = None,
    factory=None,
    probe: Probe | None = None,
    mem_floor: int = MEM_FLOOR_BYTES,
    out: Callable[[str], None] = _print,
    variants_filter: tuple[str, ...] | None = None,
    swap_reset: Callable[[], None] | None = None,
) -> SeriesSummary:
    """A series: the reference run, then blocks (a block with drift is repeated once; a block
    with a P larger than the CPU layout is skipped with a stated reason). Rows go to runs.jsonl
    after every block, and at the end — also after an interruption — to runs.parquet. `layout`:
    the CPU layout (by default read from this machine). `variants_filter`: the variants `--variants`
    kept (recorded in env.json under `--variants`). `swap_reset` (swap_reset_command): empties
    swap before every block; None - swap is not touched."""
    if layout is None:
        layout = read_layout()
    directory = _new_directory(results_dir, cfg.series)
    scratch = directory / "tmp"
    scratch.mkdir()
    if factory is None:
        def factory(variant: str, parallelism: int):
            return make_engine(
                variant, parallelism, layout=layout, data_root=data_root,
                log_dir=directory / "logs" / f"{variant}-p{parallelism}", profile=profile,
            )
    summary = SeriesSummary(directory=directory, parquet=directory / "runs.parquet")
    writer = ResultsWriter(directory / "runs.jsonl")
    series = _Series(cfg, factory, probe or Probe(), mem_floor, directory, scratch, writer, out, summary,
                     profile, layout, swap_reset)
    if variants_filter is not None:
        series.env_records["--variants"] = {"variants": ",".join(variants_filter)}
    out(f"series {cfg.series}: results in {directory}")
    try:
        expected = series.reference_pass()
        for block in blocks(cfg):
            if block.parallelism > max_parallelism(layout):
                series.skip_block(block)
            else:
                series.run_block_with_retry(block, expected)
    finally:
        # The result files first: a series that ended on a full disk must still free it.
        shutil.rmtree(series.output_root, ignore_errors=True)
        try:
            to_parquet(writer.path, summary.parquet)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
    return summary


def _interrupt(signum, frame) -> None:
    raise KeyboardInterrupt(f"signal {signal.Signals(signum).name}")


def handle_termination_signals() -> dict:
    """SIGTERM (`kill`) and SIGHUP (closing the terminal) act like Ctrl-C: they interrupt the
    series along the same path — killing the runner's group, stopping the engine, saving the rows
    of the interrupted block and runs.parquet. By default both signals end the process at once,
    without cleanup, and the runner (a separate session) and the engine processes stay on the
    block's CPUs. Returns the previous handlers."""
    return {sig: signal.signal(sig, _interrupt) for sig in (signal.SIGTERM, signal.SIGHUP)}


def preflight(cfg: SeriesConfig, profile: str, layout: CpuLayout) -> list[int]:
    """Checks before the first measurement (bench/preflight.py); returns the P values the series will skip."""
    return preflight_checks.run(cfg, profile, layout)


#: How many unexpected invalid runs to list in the summary.
SHOWN_UNEXPECTED = 20


def summary_lines(series: str, summary: SeriesSummary) -> list[str]:
    """Series summary: passed (OK) or not (FAILED) and a list of reasons (this lets a smoke
    series be accepted automatically)."""
    status = "OK" if summary.ok else "FAILED"
    lines = [
        f"{series} {status}: runs {summary.rows}, invalid {summary.invalid} (expected "
        f"{summary.expected}), failures {len(summary.failures)}; results: {summary.parquet}"
    ]
    if summary.machine:
        lines.append(f"  {len(summary.machine)} runs invalid only because of the machine (swap, control runs); this "
                     "series checks the engines, so they do not fail it. Such runs are lost in a measurement")
        lines += [f"  machine: {m}" for m in summary.machine[:SHOWN_UNEXPECTED]]
    lines += [f"  unexpected: {u}" for u in summary.unexpected[:SHOWN_UNEXPECTED]]
    if len(summary.unexpected) > SHOWN_UNEXPECTED:
        lines.append(f"  ... and {len(summary.unexpected) - SHOWN_UNEXPECTED} more unexpected invalid runs")
    lines += [f"  failure: {f}" for f in summary.failures]
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m bench.orchestrator",
        description="Measurement series from a YAML configuration (scenarios, variants, values of P).",
    )
    parser.add_argument("config", type=Path, help="series YAML file, e.g. bench/conf/smoke.yaml")
    parser.add_argument(
        "--data-root", type=Path,
        help="parent directory of databio-8p (default: $BENCH_DATA_ROOT or ~/bench_data)",
    )
    parser.add_argument("--results-dir", type=Path, default=REPO / "bench" / "results")
    parser.add_argument("--ballista-profile", choices=PROFILES, default="release",
                        help="cargo profile of the binaries of Ballista and datafusion-distributed")
    parser.add_argument(
        "--variants", metavar="A,B,...",
        help="run only these variants of the series (comma-separated; default: all of the YAML file)",
    )
    parser.add_argument(
        "--swap-reset", metavar="COMMAND",
        help="command that empties swap, run before the preflight and before every block, e.g. "
             "'sudo -n /usr/local/sbin/reset-swap' (README, Run protocol); default: swap is not touched",
    )
    args = parser.parse_args(argv)
    try:
        cfg = load(args.config)
        if args.variants is not None:
            cfg = narrow_variants(cfg, args.variants)
        root = args.data_root if args.data_root is not None else data_dir().parent
        root = root.expanduser().resolve()
        check_data(cfg, root)
        swap_reset = swap_reset_command(args.swap_reset) if args.swap_reset else None
        if swap_reset is not None:
            swap_reset()
        # The layout is read before the orchestrator's affinity is narrowed to the system core (below).
        layout = preflight_checks.cpu_layout()
        preflight(cfg, args.ballista_profile, layout)
    except SwapResetError as e:
        print(f"error: swap reset: {e}", file=sys.stderr)
        return 2
    except (ConfigError, EngineError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    os.sched_setaffinity(0, layout.system)
    previous = handle_termination_signals()
    try:
        summary = run_series(
            cfg, data_root=root, results_dir=args.results_dir.expanduser().resolve(),
            profile=args.ballista_profile, layout=layout,
            variants_filter=cfg.variants if args.variants is not None else None,
            swap_reset=swap_reset,
        )
    except SeriesError as e:
        print(f"series interrupted: {e}", file=sys.stderr)
        return 1
    finally:
        for sig, handler in previous.items():
            signal.signal(sig, handler)
    for line in summary_lines(cfg.series, summary):
        print(line)
    return 0 if summary.ok else 1


if __name__ == "__main__":
    sys.exit(main())
