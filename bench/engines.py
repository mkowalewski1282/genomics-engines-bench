"""Engines of a measurement block: pinning to CPUs from the machine layout (bench/cpus.py), the
Ballista cluster, the Sail server and the runner commands.

Equal resources at parallelism P: polars-bio — one process with P threads on P CPUs; Ballista —
P executors with 1 slot each, every one pinned to a single CPU; Sail — one server process with
P workers of 1 slot each, pinned to P CPUs; datafusion-distributed — P worker processes, every one
pinned to a single CPU. The Ballista scheduler and the clients run on the system core; the client of
datafusion-distributed is also its coordinator (it plans the query and computes the last phase of
merge). An engine has a `cpus` attribute — the block's CPUs (recorded in the results,
SMT flag).

An engine's interface: start(), stop(), restart(), command(scenario) → Command,
server_pids() → {name: PID} (long-lived processes whose peak memory the orchestrator
measures) and shuffle_dirs() → the executors' working directories (shuffle volume).
log_mark() and log_metrics(mark) → counters from the engine process logs for the duration of a
run (Sail workers, Ballista broadcast).
explain_command(scenario, file) → Command or None (EXPLAIN ANALYZE; Ballista and
datafusion-distributed).
dead() → names of engine processes that died; stop(grace_s) and restart(grace_s) — SIGKILL
grace_s seconds after SIGTERM.
env_record() → environment variables set by the tool (recorded in the series' env.json)."""

from __future__ import annotations

import http.client
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from bench import logscan
from bench.config import (
    DFD_OWN_HOSTS, DFD_VARIANTS, PARQUET_VARIANTS, SAIL_TRANSPORT, SAIL_VARIANTS, VARIANT_DELIVERY,
    VARIANT_ENV, Scenario,
)
from bench.cpus import CpuLayout, control_cpus, cpus_for
from bench.data.datasets import resolve
from bench.procutil import EngineError, check_alive, free_port, wait_for_port
from bench.runners.sail_server import sail_env

REPO = Path(__file__).resolve().parent.parent
#: Environment of the Python receiver of ballista_flight_py (bench/runners/ballista_flight_runner.py),
#: on top of the cluster's: Arrow buffers from the system allocator and two glibc arenas, so the
#: process returns the buffers it has counted. With the defaults (jemalloc, one arena per
#: thread) a receiver of 8 streams kept up to 1.9 GB of freed buffers (smoke run of 2026-11-30,
#: overlap 7-8 at P = 8: memory guard, swap); with these settings a pyarrow Flight server fed
#: at the same rate peaked at 0.5-0.85 GB instead of 1.6 GB, at the same throughput.
PYTHON_RECEIVER_ENV = {"ARROW_DEFAULT_MEMORY_POOL": "system", "MALLOC_ARENA_MAX": "2"}
#: Where the index directory (BIO_INDEX_DIR) of Ballista and datafusion-distributed lives: a tmpfs, so an index file never goes
#: to disk. On ext4 the index file of nearest 7-8 (797 MB, more than the kernel lets wait for
#: writeback) was throttled to the speed of the disk: 3-13 s of a 5-15 s query, for a file
#: removed right after the query (diagnosis of 2026-12-11). Without it (macOS) the directory
#: lies in the block's temporary directory.
INDEX_TMPFS = Path("/dev/shm")
#: Prefix of the index directories on INDEX_TMPFS (the preflight looks for leftovers by it).
INDEX_DIR_PREFIX = "bench_ballista_index_"


def _ballista_submodule() -> Path:
    return REPO / "engines" / "ballista-genomics"


def ballista_dir() -> Path:
    """Ballista project directory: the engines/ballista-genomics submodule (in the benchmark
    repository), if it has a Cargo.toml, otherwise a single-repository layout with
    `ballista_genomics/` next to `bench/`. An uninitialised submodule is an empty directory: the
    fallback is used then too, and require_ballista_binaries asks to initialise the submodule."""
    submodule = _ballista_submodule()
    return submodule if (submodule / "Cargo.toml").is_file() else REPO / "ballista_genomics"


BALLISTA_DIR = ballista_dir()
#: The datafusion-distributed project: the engines/datafusion-distributed-genomics submodule.
DFD_DIR = REPO / "engines" / "datafusion-distributed-genomics"
#: Smallest number of tasks of a datafusion-distributed query: a stage of a single task runs in the
#: client, not on a worker. At P = 1 the only worker therefore gets two tasks.
DFD_MIN_TASKS = 2
PROFILES = ("release", "debug")
#: Ballista gRPC message limit: in nearest and coverage the stage plan carries the whole
#: broadcast table (~29 MiB for 2-7, ~56 MiB for 7-0). Ballista 55 encodes the plan separately for
#: each task and sends the tasks assigned to an executor in one round as a single message; an
#: executor has 1 slot, so the message carries one copy of the table (Ballista 53: one per
#: executor and stage). Ballista's default 16 MiB is not enough; the broadcast guard counts with
#: a margin MESSAGE_SIZE_MARGIN = 2 copies, so with 1 slot it has headroom.
GRPC_MAX_MESSAGE_BYTES = 512 * 2**20
#: Task slots of a Ballista executor: P executors with 1 slot each, every one on a single CPU.
BALLISTA_EXECUTOR_SLOTS = 1
#: Smallest number of partitions of a Ballista session: the binaries reject
#: BIO_TARGET_PARTITIONS < 2 (engines/ballista-genomics/src/runner.rs, target_partitions — with 1
#: partition DataFusion inserts no hash repartitioning and the query runs in a single stage,
#: without distribution). At P = 1 the only executor, with 1 slot, therefore computes 2
#: partitions one after the other.
BALLISTA_MIN_TARGET_PARTITIONS = 2
#: Reference result: polars-bio on 1 partition (1 thread, 1 CPU) — with more partitions
#: polars-bio 0.28 broke merge and subtract (bench/runners/polars_bio_runner.py).
REFERENCE_VARIANT = "polars_bio_ref"
#: Control run: polars-bio with 2 threads on both hardware threads of the first core outside
#: the system core (bench.cpus.control_cpus) — independent of the block's P.
CONTROL_VARIANT = "polars_bio_control"
CONTROL_THREADS = 2
#: Start attempts of the Ballista cluster — a safeguard, not a workaround for a known bug.
#: Ballista 53 registered an executor with the scheduler before its gRPC server accepted
#: connections, and the scheduler in push mode connected to it at once: under CPU load the
#: registration was sometimes refused ("Connection refused") and the executor exited with
#: code 1 (smoke run, 2026-10-02). Ballista 55 binds the executor's gRPC port before
#: registering (#2225; ballista_executor::executor_server, step 1 before step 2), so that cause
#: is gone; retrying stays for other failed starts (port in use, registration wait timeout).
BALLISTA_START_ATTEMPTS = 3
#: Time to exit after SIGTERM on a normal engine stop (then SIGKILL).
BALLISTA_STOP_GRACE_S = 10.0
SAIL_STOP_GRACE_S = 30.0
#: Start attempts of the Sail server (as BALLISTA_START_ATTEMPTS; a single failed start, e.g. a busy port, should not abort a series).
SAIL_START_ATTEMPTS = 3
#: Variables that steer the engines, removed from the environment inherited from the shell: a
#: value exported e.g. in .bashrc (SAIL_MODE, POLARS_MAX_THREADS, RUST_LOG…) would silently
#: change the run's configuration. An engine sets the ones it needs itself — see env_record().
INHERITED_PREFIXES = (
    "SAIL_", "BALLISTA_", "DFD_", "POLARS_", "BIO_", "SPARK_", "PYSPARK_", "RUST_LOG", "DIST_OUTPUT_DIR",
    "DATAFUSION_", "TOKIO_", "RAYON_", "OMP_",
)


def base_env() -> dict[str, str]:
    """Environment of engine and runner processes: inherited without the engine-steering
    variables, with a windowless matplotlib backend (bench/__init__.py)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(INHERITED_PREFIXES)}
    env["MPLBACKEND"] = "Agg"
    return env


def taskset(cpus) -> list[str]:
    return ["taskset", "-c", ",".join(str(c) for c in cpus)]


@dataclass(frozen=True)
class Command:
    argv: list[str]
    env: dict[str, str]
    cwd: Path


def scenario_args(scenario: Scenario, data_root: Path) -> list[str]:
    left, right = resolve(scenario.data, data_root)
    args = ["--op", scenario.op, "--left", str(left)]
    return args if right is None else [*args, "--right", str(right)]


def result_mode_args(result_mode: str) -> list[str]:
    """`--result-mode` of a runner; `full` is every runner's default, so it is not passed (the
    command of a "full" series is the same as before result mode A)."""
    return [] if result_mode == "full" else ["--result-mode", result_mode]


def parquet_args(writes_parquet: bool, parquet_dir: Path | None) -> list[str] | None:
    """The runner's arguments of result mode parquet: a write Parquet variant writes in its warm-up
    and its measured runs alike (the orchestrator checks the files), into the run's directory;
    None for the other variants, which take no directory."""
    if writes_parquet:
        if parquet_dir is None:
            raise ValueError("a write Parquet variant needs parquet_dir, the run's output directory")
        return ["--result-mode", "parquet", "--parquet-dir", str(parquet_dir)]
    if parquet_dir is not None:
        raise ValueError(f"parquet_dir {parquet_dir} is only for the write Parquet variants")
    return None


def _python(module: str, cpus, args: list[str], env: dict[str, str]) -> Command:
    return Command(
        [*taskset(cpus), sys.executable, "-m", module, *args],
        {**base_env(), **env},
        REPO,
    )


class PolarsBioEngine:
    """polars-bio: a fresh process per run, no long-lived processes."""

    supports_result_modes = True

    def __init__(self, threads: int, cpus, data_root: Path, parquet: bool = False):
        self.threads, self.cpus, self.data_root = threads, tuple(cpus), data_root
        #: polars_bio_parquet: the result written to Parquet files (bench/parquet_out.py).
        self.writes_parquet = parquet

    def env_record(self) -> dict[str, str]:
        return {"POLARS_MAX_THREADS": str(self.threads)}

    def start(self) -> None:
        pass

    def stop(self, grace_s: float = 0.0) -> None:
        pass

    def restart(self, grace_s: float = 0.0) -> None:
        pass

    def dead(self) -> list[str]:
        return []

    def command(self, scenario: Scenario, result_mode: str = "full", parquet_dir: Path | None = None) -> Command:
        mode = parquet_args(self.writes_parquet, parquet_dir) or result_mode_args(result_mode)
        return _python(
            "bench.runners.polars_bio_runner",
            self.cpus,
            [*scenario_args(scenario, self.data_root), "--threads", str(self.threads), *mode],
            {"POLARS_MAX_THREADS": str(self.threads)},
        )

    def explain_command(self, scenario: Scenario, target: Path, result_mode: str = "full") -> Command | None:
        return None

    def log_mark(self) -> dict[Path, int]:
        return {}

    def log_metrics(self, mark: dict[Path, int]) -> dict:
        return {}

    def server_pids(self) -> dict[str, int]:
        return {}

    def shuffle_dirs(self) -> list[Path]:
        return []


def _shown(path: Path) -> str:
    """Path in a message: relative to the repository if it lies in it (a command to paste)."""
    try:
        return str(path.relative_to(REPO))
    except ValueError:
        return str(path)


def ballista_binary(name: str, profile: str) -> Path:
    return BALLISTA_DIR / "target" / profile / name


def crate_sources(root: Path, binary: str | None = None) -> list[Path]:
    """Sources shared by the binaries of an engine's crate: Cargo.toml, Cargo.lock, build.rs and the
    Rust code in src/ (except src/bin/) - without documentation, whose change does not require a
    rebuild. The shared kernels (genomics-interval-kernels) are a git dependency pinned by rev: a new
    rev changes Cargo.toml and Cargo.lock, which are tracked here. With a binary name, its own entry
    point src/bin/<name>.rs is added: cargo relinks only the binaries whose entry points changed,
    so other binaries' entry points do not count."""
    files = [root / "Cargo.toml", root / "Cargo.lock", root / "build.rs"]
    # The build configuration: the target CPU decides the COITree variant (`.cargo/config.toml`).
    files += [root / ".cargo" / "config.toml", root / "rust-toolchain.toml"]
    src, bin_dir = root / "src", root / "src" / "bin"
    files.extend(p for p in src.rglob("*.rs") if p.is_file() and bin_dir not in p.parents)
    if binary is not None:
        files.append(bin_dir / f"{binary}.rs")
    return [p for p in files if p.exists()]


def _require_binaries(engine: str, root: Path, names: tuple[str, ...], profile: str, submodule: Path) -> None:
    """The binaries exist and each is newer than its own sources (shared ones and its entry
    point) — otherwise the measurement would cover code from before the latest change."""
    binaries = {name: root / "target" / profile / name for name in names}
    flag = "--release " if profile == "release" else ""
    bins = " ".join(f"--bin {name}" for name in names)
    where = _shown(root)
    build = (
        f"cd {where} && CARGO_BUILD_JOBS=1 cargo build {flag}{bins}"
        f" (if cargo has nothing to rebuild, touch {where}/src/lib.rs first)"
    )
    missing = [str(b) for b in binaries.values() if not b.exists()]
    if missing and submodule.is_dir() and not (submodule / "Cargo.toml").is_file():
        sub = _shown(submodule)
        raise EngineError(
            f"missing {engine} binaries: the {sub} submodule is not initialised - run "
            f"git submodule update --init --recursive, then build: cd {sub} && CARGO_BUILD_JOBS=1 "
            f"cargo build {flag}{bins}"
        )
    if missing:
        raise EngineError(f"missing binary {', '.join(missing)} - build it: {build}")
    for name, binary in binaries.items():
        newest = max(crate_sources(root, name), key=lambda p: p.stat().st_mtime, default=None)
        if newest is not None and binary.stat().st_mtime < newest.stat().st_mtime:
            raise EngineError(f"binary {binary} is older than {newest} - rebuild it: {build}")


def require_ballista_binaries(profile: str) -> None:
    _require_binaries("Ballista", BALLISTA_DIR, ("ballista_node", "bench_client"), profile, _ballista_submodule())


def dfd_binary(name: str, profile: str) -> Path:
    return DFD_DIR / "target" / profile / name


def require_dfd_binaries(profile: str) -> None:
    _require_binaries("datafusion-distributed", DFD_DIR, ("dfd_worker", "dfd_bench_client"), profile, DFD_DIR)


#: The COITree variant of the polars-bio 0.37 wheel per machine: the Linux x86_64 wheel is built
#: for `target-cpu=skylake` (AVX2, `AVXCOITree`), the aarch64 one uses NEON.
POLARS_BIO_COITREES_VARIANT = {"x86_64": "avx", "aarch64": "neon"}


def uses_ballista(variants) -> bool:
    return any(v.startswith("ballista") for v in variants)


def uses_dfd(variants) -> bool:
    return any(v in DFD_VARIANTS for v in variants)


def ballista_build_info(profile: str) -> dict:
    """What the measured bench_client reports about its build (`--version-info`: versions, the
    Ballista settings of the cluster configuration, the COITree variant)."""
    return _version_info(ballista_binary("bench_client", profile))


def dfd_build_info(profile: str) -> dict:
    """What the measured dfd_bench_client reports about its build (`--version-info`: versions, the
    compression of the exchanges, the COITree variant, the kernels)."""
    return _version_info(dfd_binary("dfd_bench_client", profile))


def _version_info(binary: Path) -> dict:
    done = subprocess.run([str(binary), "--version-info"], capture_output=True, text=True, timeout=60)
    if done.returncode != 0:
        raise EngineError(f"{binary} --version-info failed: {done.stderr.strip()[-500:]}")
    return json.loads(done.stdout)


def require_ballista_variant(profile: str) -> None:
    """bench_client must use the COITree variant of the polars-bio wheel. A RUSTFLAGS or
    CARGO_ENCODED_RUSTFLAGS in the build environment overrides `.cargo/config.toml` and gives the
    basic variant without any other sign."""
    expected = POLARS_BIO_COITREES_VARIANT.get(platform.machine())
    if expected is None:
        return
    got = ballista_build_info(profile).get("coitrees_variant")
    if got != expected:
        where = _shown(BALLISTA_DIR)
        flag = "--release " if profile == "release" else ""
        raise EngineError(
            f"bench_client uses the COITree variant {got!r}, the polars-bio wheel {expected!r} - "
            f"rebuild without RUSTFLAGS: cd {where} && touch src/lib.rs && env -u RUSTFLAGS "
            f"-u CARGO_ENCODED_RUSTFLAGS CARGO_BUILD_JOBS=1 cargo build {flag}--bin ballista_node --bin bench_client"
        )


def _stop_processes(procs: dict[str, subprocess.Popen], grace_s: float) -> None:
    """SIGTERM to all, SIGKILL to those still running after `grace_s` seconds; empties `procs`."""
    for proc in procs.values():
        if proc.poll() is None:
            proc.terminate()
    deadline = time.monotonic() + grace_s
    for proc in procs.values():
        try:
            proc.wait(timeout=max(0.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    procs.clear()


def _index_metrics(text: str) -> dict:
    """The index build time from the log of a run (`index_build_s`, when a process built an index)."""
    index_build_s = logscan.index_build_s(text)
    return {} if index_build_s is None else {"index_build_s": index_build_s}


def _registered_executors(port: int) -> int:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/executors", timeout=2) as response:
        return len(json.loads(response.read()))


def _require_cpus(parallelism: int, cpus: tuple[int, ...]) -> None:
    """An engine with P processes/workers gets exactly P CPUs (one per Ballista executor)."""
    if len(cpus) != parallelism:
        raise ValueError(f"parallelism {parallelism} needs {parallelism} CPUs, got {list(cpus)}")


class BallistaEngine:
    """Scheduler on the system core (`system`) + P executors with 1 slot each: executor k on a
    single CPU, cpus[k-1]. BIO_TARGET_PARTITIONS = P (at least 2, see
    BALLISTA_MIN_TARGET_PARTITIONS), BALLISTA_GRPC_MAX_MESSAGE_BYTES and the variant's
    environment (`variant_env`, bench.config.VARIANT_ENV) in all processes and in the client; the
    client runs on `system`. BIO_INDEX_DIR: one directory for all processes and the client (the
    index file of mode shared), on the tmpfs INDEX_TMPFS (otherwise inside the block's temporary
    directory), removed on stop."""

    supports_result_modes = True

    def __init__(self, parallelism: int, cpus, *, system, profile: str, data_root: Path,
                 log_dir: Path, grpc_max_message_bytes: int = GRPC_MAX_MESSAGE_BYTES,
                 variant_env: dict[str, str] | None = None, delivery: str | None = None,
                 parquet: bool = False):
        self.cpus, self.system = tuple(cpus), tuple(system)
        _require_cpus(parallelism, self.cpus)
        self.parallelism, self.profile = parallelism, profile
        self.data_root, self.log_dir = data_root, log_dir
        # At least 2 partitions: the binaries reject fewer (see BALLISTA_MIN_TARGET_PARTITIONS).
        partitions = max(parallelism, BALLISTA_MIN_TARGET_PARTITIONS)
        self.variant_env = dict(variant_env or {})
        #: None - result mode A (the result stays on the executors); "rust" / "python" - mode
        #: stream, every row received by bench_client or by the Python runner (VARIANT_DELIVERY).
        self.delivery = delivery
        #: ballista_parquet: every task writes its part of the result to a Parquet file.
        self.writes_parquet = parquet
        if parquet and delivery is not None:
            raise ValueError("a write Parquet variant delivers nothing to the client")
        self.env = {
            **base_env(),
            "BIO_TARGET_PARTITIONS": str(partitions),
            "BALLISTA_GRPC_MAX_MESSAGE_BYTES": str(grpc_max_message_bytes),
            **self.variant_env,
        }
        self.procs: dict[str, subprocess.Popen] = {}
        self.work_dirs: dict[str, Path] = {}
        self.port: int | None = None
        self._tmp: Path | None = None
        self._index_tmp: Path | None = None

    def env_record(self) -> dict[str, str]:
        keys = ("BIO_TARGET_PARTITIONS", "BALLISTA_GRPC_MAX_MESSAGE_BYTES", *self.variant_env)
        receiver = PYTHON_RECEIVER_ENV if self.delivery == "python" else {}
        return {**{k: self.env[k] for k in keys}, **receiver}

    def start(self) -> None:
        """Start the cluster; after a failure (e.g. an executor rejected at registration) start
        again, on new ports, up to BALLISTA_START_ATTEMPTS times. Logs of later attempts are
        appended."""
        require_ballista_binaries(self.profile)
        for attempt in range(1, BALLISTA_START_ATTEMPTS + 1):
            try:
                self._start_once()
                return
            except EngineError:
                if attempt == BALLISTA_START_ATTEMPTS:
                    raise

    def _start_once(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._tmp = Path(tempfile.mkdtemp(prefix="bench_ballista_"))
        if INDEX_TMPFS.is_dir():
            self._index_tmp = Path(tempfile.mkdtemp(prefix=INDEX_DIR_PREFIX, dir=INDEX_TMPFS))
            self.env["BIO_INDEX_DIR"] = str(self._index_tmp / "index")
        else:
            self.env["BIO_INDEX_DIR"] = str(self._tmp / "index")
        self.port = free_port()
        try:
            self._spawn("scheduler", self.system, ["scheduler", "--port", str(self.port)])
            # An executor connects to the scheduler only once, at startup — the scheduler goes first.
            self._wait(lambda: _registered_executors(self.port) >= 0, "scheduler does not respond")
            for k, cpu in enumerate(self.cpus, start=1):
                name = f"executor_{k}"
                work = self._tmp / name
                work.mkdir()
                self.work_dirs[name] = work
                self._spawn(name, (cpu,), [
                    "executor", "--scheduler-port", str(self.port),
                    "--port", str(free_port()), "--grpc-port", str(free_port()),
                    "--work-dir", str(work), "--concurrent-tasks", str(BALLISTA_EXECUTOR_SLOTS),
                ])
            self._wait(
                lambda: _registered_executors(self.port) == self.parallelism,
                f"scheduler does not see {self.parallelism} executors",
            )
        except BaseException:
            self.stop()
            raise

    def _spawn(self, name: str, cpus, args: list[str]) -> None:
        with (self.log_dir / f"{name}.log").open("a") as log:
            self.procs[name] = subprocess.Popen(
                [*taskset(cpus), str(ballista_binary("ballista_node", self.profile)), *args],
                cwd=BALLISTA_DIR, env=self.env, stdout=log, stderr=subprocess.STDOUT,
            )

    def _wait(self, ready, message: str, timeout: float = 60.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for name, proc in self.procs.items():
                check_alive(name, proc, self.log_dir / f"{name}.log")
            try:
                if ready():
                    return
            except (OSError, ValueError, http.client.HTTPException):
                pass  # the scheduler does not respond yet, or responds incompletely (JSON, IncompleteRead, BadStatusLine)
            time.sleep(0.3)
        raise EngineError(f"{message} after {timeout:.0f} s; logs: {self.log_dir}")

    def stop(self, grace_s: float = BALLISTA_STOP_GRACE_S) -> None:
        _stop_processes(self.procs, grace_s)
        self.work_dirs.clear()
        if self._tmp is not None:
            shutil.rmtree(self._tmp, ignore_errors=True)
            self._tmp = None
        if self._index_tmp is not None:
            shutil.rmtree(self._index_tmp, ignore_errors=True)
            self._index_tmp = None

    def restart(self, grace_s: float = BALLISTA_STOP_GRACE_S) -> None:
        self.stop(grace_s)
        self.start()

    def dead(self) -> list[str]:
        return [name for name, proc in self.procs.items() if proc.poll() is not None]

    def command(self, scenario: Scenario, result_mode: str = "full", parquet_dir: Path | None = None) -> Command:
        """bench_client on the system core. With a delivery (mode stream) the runner's
        `count` / `checksum` is what the receiver does with the delivered rows: bench_client
        `--result-mode stream-<mode>` with its built-in receiver ("rust"), or the Python runner
        that hosts the receiver and runs bench_client ("python"), both on the system core."""
        env = {**self.env, "BALLISTA_SCHEDULER_URL": f"df://localhost:{self.port}"}
        client = str(ballista_binary("bench_client", self.profile))
        args = scenario_args(scenario, self.data_root)
        parquet = parquet_args(self.writes_parquet, parquet_dir)
        if parquet is not None:
            return Command([*taskset(self.system), client, *args, *parquet], env, BALLISTA_DIR)
        if self.delivery is None:
            return Command([*taskset(self.system), client, *args, *result_mode_args(result_mode)], env, BALLISTA_DIR)
        if result_mode not in ("count", "checksum"):
            raise ValueError(
                f"delivery {self.delivery}: mode stream takes the count or checksum of result mode A, not {result_mode!r}"
            )
        if self.delivery == "rust":
            return Command(
                [*taskset(self.system), client, *args, "--result-mode", f"stream-{result_mode}"], env, BALLISTA_DIR
            )
        return Command(
            [*taskset(self.system), sys.executable, "-m", "bench.runners.ballista_flight_runner", *args,
             "--result-mode", result_mode, "--bench-client", client],
            {**env, **PYTHON_RECEIVER_ENV},
            REPO,
        )

    def explain_command(self, scenario: Scenario, target: Path, result_mode: str = "full") -> Command | None:
        """An extra, unmeasured EXPLAIN ANALYZE run (of the plan of the given result mode). None
        with a delivery or with the Parquet files: the plan is that of `ballista` up to its top node."""
        if self.delivery is not None or self.writes_parquet:
            return None
        command = self.command(scenario, result_mode)
        return Command([*command.argv, "--explain-analyze", str(target)], command.env, command.cwd)

    def log_mark(self) -> dict[Path, int]:
        return logscan.mark(self.log_dir / f"executor_{k}.log" for k in range(1, self.parallelism + 1))

    def log_metrics(self, mark: dict[Path, int]) -> dict:
        """The index build time (`index_build_s`, when an executor built an index in this run).
        No broadcast is measured any more: task plans carry no data (the `broadcast_bytes`
        column stays null)."""
        return _index_metrics(logscan.text_since(mark))

    def server_pids(self) -> dict[str, int]:
        return {name: proc.pid for name, proc in self.procs.items()}

    def shuffle_dirs(self) -> list[Path]:
        return list(self.work_dirs.values())


class SailEngine:
    """One Sail server process (local-cluster, P workers with 1 slot each) pinned to the block's
    P CPUs (`cpus`); the client runner runs on the system core (`system`). The tasks compute with
    the shared kernels (engines/sail-genomics: mapInArrow and its native module).

    `overlap_side`: the indexed side of overlap, chosen by the client (`smaller` - the input with
    fewer rows, `right` - always df2; SAIL_VARIANTS). `delivery`: None - result mode A (one row
    per task); "python" - every row of the result streamed to the runner, which counts it or
    checksums it as it arrives (VARIANT_DELIVERY), through Spark Connect or over Arrow Flight
    (`transport`, SAIL_TRANSPORT)."""

    supports_result_modes = True

    def __init__(self, parallelism: int, cpus, *, system, data_root: Path, log_dir: Path,
                 overlap_side: str = "smaller", delivery: str | None = None, transport: str | None = None,
                 parquet: bool = False):
        self.cpus, self.system = tuple(cpus), tuple(system)
        _require_cpus(parallelism, self.cpus)
        self.parallelism, self.data_root, self.log_dir = parallelism, data_root, log_dir
        self.overlap_side, self.delivery, self.transport = overlap_side, delivery, transport
        if (delivery is None) != (transport is None):
            raise ValueError(f"a Sail delivery needs its transport: delivery={delivery!r}, transport={transport!r}")
        #: sail_parquet: every task writes its part of the result to a Parquet file.
        self.writes_parquet = parquet
        if parquet and delivery is not None:
            raise ValueError("a write Parquet variant delivers nothing to the client")
        self.proc: subprocess.Popen | None = None
        self.port: int | None = None

    def env_record(self) -> dict[str, str]:
        """SAIL_* variables of the server (local-cluster, P workers); with delivery to Python also
        the receiver's allocator settings (PYTHON_RECEIVER_ENV, as ballista_flight_py)."""
        receiver = PYTHON_RECEIVER_ENV if self.delivery == "python" else {}
        return {**sail_env(self.parallelism), **receiver}

    def start(self) -> None:
        """Start the server; after a failure (e.g. a busy port) start again, on a new port, up to
        SAIL_START_ATTEMPTS times. The log of later attempts is appended."""
        for attempt in range(1, SAIL_START_ATTEMPTS + 1):
            try:
                self._start_once()
                return
            except EngineError:
                if attempt == SAIL_START_ATTEMPTS:
                    raise

    def _start_once(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.port = free_port()
        log = self.log_dir / "sail_server.log"
        with log.open("a") as f:
            self.proc = subprocess.Popen(
                [*taskset(self.cpus), sys.executable, "-m", "bench.runners.sail_server",
                 "--port", str(self.port)],
                # The server gets only the SAIL_* variables; the receiver's settings are the runner's.
                cwd=REPO, env={**base_env(), **sail_env(self.parallelism)},
                stdout=f, stderr=subprocess.STDOUT,
            )
        try:
            wait_for_port(self.port, self.proc, name="sail_server", log=log)
        except BaseException:
            self.stop()
            raise

    def stop(self, grace_s: float = SAIL_STOP_GRACE_S) -> None:
        if self.proc is None:
            return
        if self.proc.poll() is None:
            self.proc.terminate()
        try:
            self.proc.wait(timeout=grace_s)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc = None

    def restart(self, grace_s: float = SAIL_STOP_GRACE_S) -> None:
        self.stop(grace_s)
        self.start()

    def dead(self) -> list[str]:
        return ["sail_server"] if self.proc is not None and self.proc.poll() is not None else []

    def command(self, scenario: Scenario, result_mode: str = "full", parquet_dir: Path | None = None) -> Command:
        """The runner on the system core. With a delivery (mode stream) its `count` / `checksum`
        is what it does with the delivered rows; a write Parquet variant writes into `parquet_dir`."""
        mode = parquet_args(self.writes_parquet, parquet_dir) or ["--result-mode", result_mode]
        args = [
            *scenario_args(scenario, self.data_root), "--remote", f"sc://127.0.0.1:{self.port}",
            *mode, "--overlap-side", self.overlap_side,
        ]
        if self.delivery is not None:
            if result_mode not in ("count", "checksum"):
                raise ValueError(
                    f"delivery {self.delivery}: mode stream takes the count or checksum of result mode A, not {result_mode!r}"
                )
            args.append("--flight" if self.transport == "flight" else "--stream")
        receiver = PYTHON_RECEIVER_ENV if self.delivery == "python" else {}
        return _python("bench.runners.sail_runner", self.system, args, receiver)

    def explain_command(self, scenario: Scenario, target: Path, result_mode: str = "full") -> Command | None:
        return None

    def log_mark(self) -> dict[Path, int]:
        return logscan.mark([self.log_dir / "sail_server.log"])

    def log_metrics(self, mark: dict[Path, int]) -> dict:
        """Session workers of the run: Sail creates a driver and P workers for every Spark Connect
        session (at the session's first RPC) — the count from the log shows whether Sail added a
        worker."""
        return {"sail_workers": logscan.sail_workers(logscan.text_since(mark))}

    def server_pids(self) -> dict[str, int]:
        return {"sail_server": self.proc.pid} if self.proc is not None else {}

    def shuffle_dirs(self) -> list[Path]:
        return []


class DatafusionDistributedEngine:
    """P workers of datafusion-distributed (`dfd_worker`), worker k on a single CPU, cpus[k-1]. There is
    no scheduler process: the client (`dfd_bench_client`, on the system core) is the coordinator - it
    plans the query, sends the tasks to the workers of DFD_WORKERS (task k to worker k mod P) and
    computes the last phase of merge. BIO_TARGET_PARTITIONS = the number of tasks = P (at least
    DFD_MIN_TASKS). BIO_INDEX_DIR: one directory for all processes and the client, on the tmpfs
    INDEX_TMPFS (otherwise a temporary directory), removed on stop, as in BallistaEngine. With
    `own_hosts` every worker has a host name and receives its own copy of a broadcast index."""

    supports_result_modes = True

    def __init__(self, parallelism: int, cpus, *, system, profile: str, data_root: Path, log_dir: Path,
                 variant_env: dict[str, str], parquet: bool = False, own_hosts: bool = False):
        self.cpus, self.system = tuple(cpus), tuple(system)
        _require_cpus(parallelism, self.cpus)
        self.own_hosts = own_hosts
        self.parallelism, self.profile = parallelism, profile
        self.data_root, self.log_dir = data_root, log_dir
        self.variant_env = dict(variant_env)
        #: datafusion_distributed_parquet: every task writes its part of the result to a Parquet file.
        self.writes_parquet = parquet
        self.env = {
            **base_env(), "BIO_TARGET_PARTITIONS": str(max(parallelism, DFD_MIN_TASKS)), **self.variant_env,
        }
        self.procs: dict[str, subprocess.Popen] = {}
        self.workers: list[str] = []
        self._index_tmp: Path | None = None

    def env_record(self) -> dict[str, str]:
        hosts = {"dfd_worker --host": f"host-1..host-{self.parallelism}"} if self.own_hosts else {}
        return {**{k: self.env[k] for k in ("BIO_TARGET_PARTITIONS", *self.variant_env)}, **hosts}

    def start(self) -> None:
        """Start the workers; after a failed start (a port taken in the meantime) start again, on new
        ports, up to BALLISTA_START_ATTEMPTS times. Logs of later attempts are appended."""
        require_dfd_binaries(self.profile)
        for attempt in range(1, BALLISTA_START_ATTEMPTS + 1):
            try:
                self._start_once()
                return
            except EngineError:
                if attempt == BALLISTA_START_ATTEMPTS:
                    raise

    def _start_once(self) -> None:
        self.log_dir.mkdir(parents=True, exist_ok=True)
        tmpfs = INDEX_TMPFS if INDEX_TMPFS.is_dir() else None
        self._index_tmp = Path(tempfile.mkdtemp(prefix=INDEX_DIR_PREFIX, dir=tmpfs))
        self.env["BIO_INDEX_DIR"] = str(self._index_tmp / "index")
        try:
            ports = [free_port() for _ in self.cpus]
            for k, (cpu, port) in enumerate(zip(self.cpus, ports), start=1):
                with self._log(k).open("a") as log:
                    host = ["--host", f"host-{k}"] if self.own_hosts else []
                    self.procs[f"worker_{k}"] = subprocess.Popen(
                        [*taskset((cpu,)), str(dfd_binary("dfd_worker", self.profile)), "--listen", f"127.0.0.1:{port}",
                         *host],
                        cwd=DFD_DIR, env=self.env, stdout=log, stderr=subprocess.STDOUT,
                    )
            for k, port in enumerate(ports, start=1):
                name = f"worker_{k}"
                wait_for_port(port, self.procs[name], name=name, log=self._log(k))
            self.workers = [f"http://127.0.0.1:{port}" for port in ports]
        except BaseException:
            self.stop()
            raise

    def _log(self, k: int) -> Path:
        return self.log_dir / f"worker_{k}.log"

    def stop(self, grace_s: float = BALLISTA_STOP_GRACE_S) -> None:
        _stop_processes(self.procs, grace_s)
        self.workers = []
        if self._index_tmp is not None:
            shutil.rmtree(self._index_tmp, ignore_errors=True)
            self._index_tmp = None

    def restart(self, grace_s: float = BALLISTA_STOP_GRACE_S) -> None:
        self.stop(grace_s)
        self.start()

    def dead(self) -> list[str]:
        return [name for name, proc in self.procs.items() if proc.poll() is not None]

    def command(self, scenario: Scenario, result_mode: str = "full", parquet_dir: Path | None = None) -> Command:
        mode = parquet_args(self.writes_parquet, parquet_dir) or result_mode_args(result_mode)
        client = str(dfd_binary("dfd_bench_client", self.profile))
        return Command(
            [*taskset(self.system), client, *scenario_args(scenario, self.data_root), *mode],
            {**self.env, "DFD_WORKERS": ",".join(self.workers)},
            DFD_DIR,
        )

    def explain_command(self, scenario: Scenario, target: Path, result_mode: str = "full") -> Command | None:
        """An extra, unmeasured EXPLAIN ANALYZE run. None with the Parquet files: the plan is that of
        `datafusion_distributed` up to its top node."""
        if self.writes_parquet:
            return None
        command = self.command(scenario, result_mode)
        return Command([*command.argv, "--explain-analyze", str(target)], command.env, command.cwd)

    def log_mark(self) -> dict[Path, int]:
        return logscan.mark(self._log(k) for k in range(1, self.parallelism + 1))

    def log_metrics(self, mark: dict[Path, int]) -> dict:
        """The index build time and, for a broadcast index, the time it was received in (the slowest
        receiver) and the number of copies that went over the network: a task on the worker that built
        the index gets the chunks in memory."""
        metrics = _index_metrics(logscan.text_since(mark))
        logs = {log: logscan.text_since({log: offset}) for log, offset in mark.items()}
        built = {log for log, text in logs.items() if logscan.index_build_s(text) is not None}
        received = {log: s for log, text in logs.items() if (s := logscan.index_receive_s(text)) is not None}
        if received:
            metrics |= {"index_receive_s": max(received.values()), "index_network_copies": len(set(received) - built)}
        return metrics

    def server_pids(self) -> dict[str, int]:
        return {name: proc.pid for name, proc in self.procs.items()}

    def shuffle_dirs(self) -> list[Path]:
        """No shuffle files: what the tasks exchange goes over gRPC and is held in memory."""
        return []


def make_engine(variant: str, parallelism: int, *, layout: CpuLayout, data_root: Path,
                log_dir: Path, profile: str):
    """The engine of a block (variant × P) on CPUs from `layout`. The reference (1 thread, 1 CPU)
    and the control run (CONTROL_THREADS threads on control_cpus) have a fixed configuration —
    `parallelism` does not change it. A P larger than the layout → bench.cpus.NotEnoughCpus (the
    orchestrator skips such blocks earlier)."""
    if variant == REFERENCE_VARIANT:
        return PolarsBioEngine(1, cpus_for(layout, 1), data_root)
    if variant == CONTROL_VARIANT:
        return PolarsBioEngine(CONTROL_THREADS, control_cpus(layout), data_root)
    if variant in ("polars_bio", "polars_bio_parquet"):
        return PolarsBioEngine(parallelism, cpus_for(layout, parallelism), data_root,
                               parquet=variant in PARQUET_VARIANTS)
    if variant in VARIANT_ENV:
        return BallistaEngine(
            parallelism, cpus_for(layout, parallelism), system=layout.system, profile=profile,
            data_root=data_root, log_dir=log_dir, variant_env=VARIANT_ENV[variant],
            delivery=VARIANT_DELIVERY.get(variant), parquet=variant in PARQUET_VARIANTS,
        )
    if variant in DFD_VARIANTS:
        return DatafusionDistributedEngine(
            parallelism, cpus_for(layout, parallelism), system=layout.system, profile=profile,
            data_root=data_root, log_dir=log_dir, variant_env=DFD_VARIANTS[variant],
            parquet=variant in PARQUET_VARIANTS, own_hosts=variant in DFD_OWN_HOSTS,
        )
    if variant in SAIL_VARIANTS:
        return SailEngine(
            parallelism, cpus_for(layout, parallelism), system=layout.system, data_root=data_root,
            log_dir=log_dir, overlap_side=SAIL_VARIANTS[variant], delivery=VARIANT_DELIVERY.get(variant),
            transport=SAIL_TRANSPORT.get(variant), parquet=variant in PARQUET_VARIANTS,
        )
    raise ValueError(f"unknown variant {variant!r}")
