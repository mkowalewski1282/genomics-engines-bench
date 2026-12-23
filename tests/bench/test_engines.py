"""Series engines (P semantics): pinning processes to CPUs from the layout
(bench/cpus.py), explicit thread counts and runner commands. Tests without engine processes use
the laptop layout from a fake sysfs; tests with a real cluster use this machine's layout.

Ballista cluster tests require debug binaries (missing = ERROR):
cd engines/ballista-genomics && CARGO_BUILD_JOBS=1 cargo build --bins"""

from __future__ import annotations

import itertools
import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

from bench import engines, metrics
from bench.engines import PYTHON_RECEIVER_ENV
from bench.config import Scenario
from bench.cpus import NotEnoughCpus, cpus_for, read_layout
from bench.procutil import EngineError
from bench.runners.sail_server import WORKER_TASK_SLOTS, sail_env
from tests.bench.fake_sysfs import make

#: Measurement laptop: 6 cores, core k = CPUs {2k, 2k+1} (lscpu -e).
LAPTOP_CORES = [[2 * k, 2 * k + 1] for k in range(6)]


@pytest.fixture
def laptop(tmp_path):
    return read_layout(make(tmp_path, LAPTOP_CORES), affinity=set(range(12)))


@pytest.fixture
def machine():
    """CPU layout of this machine, for tests that start real engine processes."""
    return read_layout()


def environ(pid: int) -> set[str]:
    return {e.decode() for e in Path(f"/proc/{pid}/environ").read_bytes().split(b"\0") if e}


def allowed(pid: int) -> set[int]:
    """CPUs the process may run on (Cpus_allowed_list, e.g. '0-1,4')."""
    out: set[int] = set()
    for part in metrics.cpus_allowed(pid).split(","):
        first, _, last = part.partition("-")
        out.update(range(int(first), int(last or first) + 1))
    return out


def cpu_list(cpus) -> str:
    return ",".join(str(c) for c in cpus)


def engine(variant, parallelism, layout, tmp_path, **kwargs):
    kwargs.setdefault("log_dir", tmp_path / "logs")
    return engines.make_engine(
        variant, parallelism, layout=layout, data_root=tmp_path, profile="debug", **kwargs
    )


def test_taskset_lists_cpus():
    assert engines.taskset((2, 3)) == ["taskset", "-c", "2,3"]
    assert engines.taskset((2, 4, 3)) == ["taskset", "-c", "2,4,3"]


@pytest.mark.parametrize(
    "variant, p, threads, cpus",
    [
        ("polars_bio_ref", 1, 1, "2"),
        ("polars_bio_control", 2, 2, "2,3"),
        ("polars_bio", 1, 1, "2"),
        ("polars_bio", 4, 4, "2,4,6,8"),
        ("polars_bio", 8, 8, "2,4,6,8,10,3,5,7"),
    ],
)
def test_polars_bio_runs_pinned_with_explicit_threads(variant, p, threads, cpus, laptop, tmp_path):
    engine_ = engine(variant, p, laptop, tmp_path)
    cmd = engine_.command(Scenario("overlap", "1-2"))
    base = tmp_path / "databio-8p"
    assert cmd.argv == [
        "taskset", "-c", cpus, sys.executable, "-m", "bench.runners.polars_bio_runner",
        "--op", "overlap", "--left", str(base / "fBrain-DS14718"), "--right", str(base / "exons"),
        "--threads", str(threads),
    ]
    assert cmd.env["POLARS_MAX_THREADS"] == str(threads) and cmd.env["MPLBACKEND"] == "Agg"
    assert cmd.cwd == engines.REPO
    assert engine_.server_pids() == {} and engine_.shuffle_dirs() == []
    assert engine_.cpus == tuple(int(c) for c in cpus.split(","))


def test_control_engine_uses_two_threads_on_first_core(laptop, tmp_path):
    """Control run: polars-bio, 2 threads on both threads of the first non-system core,
    regardless of the block's P."""
    control = engine(engines.CONTROL_VARIANT, engines.CONTROL_THREADS, laptop, tmp_path)
    assert engines.CONTROL_VARIANT == "polars_bio_control"
    assert control.threads == 2 and control.cpus == (2, 3)


def test_reference_engine_uses_one_thread_on_one_cpu(laptop, tmp_path):
    reference = engine(engines.REFERENCE_VARIANT, 1, laptop, tmp_path)
    assert reference.threads == 1 and reference.cpus == (2,)


def test_parallelism_beyond_the_layout_is_rejected(laptop, tmp_path):
    for variant in ("polars_bio", "ballista", "sail"):
        with pytest.raises(NotEnoughCpus):
            engine(variant, 11, laptop, tmp_path)


def test_merge_command_has_no_right_side(laptop, tmp_path):
    assert "--right" not in engine("polars_bio", 1, laptop, tmp_path).command(Scenario("merge", "1")).argv


def test_unknown_variant_is_rejected(laptop, tmp_path):
    for variant in ("spark", "polars_bio_a", "polars_bio_b"):
        with pytest.raises(ValueError, match="unknown variant"):
            engine(variant, 1, laptop, tmp_path)


class _FakePopen:
    """A process stand-in: records argv and the environment, lives until terminate()."""

    def __init__(self, argv, **kwargs):
        self.argv, self.env, self.returncode, self.pid = argv, kwargs.get("env"), None, 0

    def poll(self):
        return self.returncode

    def terminate(self):
        self.returncode = -15

    kill = terminate

    def wait(self, timeout=None):
        return self.returncode


def test_ballista_pins_one_executor_per_cpu(laptop, tmp_path, monkeypatch):
    """P = 4: four executors with 1 slot each, executor k on the k-th CPU of the layout;
    scheduler and client on the system core; BIO_TARGET_PARTITIONS = P in every process."""
    spawned: list[_FakePopen] = []

    def popen(argv, **kwargs):
        spawned.append(_FakePopen(argv, **kwargs))
        return spawned[-1]

    monkeypatch.setattr(engines, "require_ballista_binaries", lambda profile: None)
    monkeypatch.setattr(engines.subprocess, "Popen", popen)
    monkeypatch.setattr(
        engines, "_registered_executors", lambda port: sum("executor" in p.argv for p in spawned)
    )
    ballista = engine("ballista", 4, laptop, tmp_path)
    ballista.start()
    try:
        scheduler, *executors = spawned
        assert scheduler.argv[:3] == ["taskset", "-c", "0,1"] and "scheduler" in scheduler.argv
        assert [p.argv[:3] for p in executors] == [["taskset", "-c", str(c)] for c in (2, 4, 6, 8)]
        for p in executors:
            flag = p.argv.index("--concurrent-tasks")
            assert p.argv[flag + 1] == "1"
        assert all(p.env["BIO_TARGET_PARTITIONS"] == "4" for p in spawned)
        assert ballista.cpus == (2, 4, 6, 8)
        cmd = ballista.command(Scenario("merge", "1"))
        assert cmd.argv[:3] == ["taskset", "-c", "0,1"] and cmd.env["BIO_TARGET_PARTITIONS"] == "4"
    finally:
        ballista.stop()


def _flight_engine(variant, laptop, tmp_path):
    e = engine(variant, 2, laptop, tmp_path)
    e.port = 50123
    return e


@pytest.mark.parametrize("result_mode", ["count", "checksum"])
def test_rust_delivery_command_uses_stream_mode(result_mode, laptop, tmp_path):
    """ballista_flight_rs: bench_client with its built-in Flight receiver, on the system core."""
    cmd = _flight_engine("ballista_flight_rs", laptop, tmp_path).command(Scenario("overlap", "1-2"), result_mode)
    assert cmd.argv[:3] == ["taskset", "-c", "0,1"]
    assert cmd.argv[3].endswith("bench_client")
    flag = cmd.argv.index("--result-mode")
    assert cmd.argv[flag + 1] == f"stream-{result_mode}"
    assert "--stream-to" not in cmd.argv
    assert cmd.env["BALLISTA_SCHEDULER_URL"] == "df://localhost:50123"
    assert cmd.env["BIO_INDEX_MODE"] == "shared" and cmd.env["BIO_OVERLAP_INDEX_SIDE"] == "smaller"


@pytest.mark.parametrize("result_mode", ["count", "checksum"])
def test_python_delivery_command_runs_the_flight_runner(result_mode, laptop, tmp_path):
    """ballista_flight_py: the Python runner hosts the receiver and runs bench_client, on the
    system core, with the cluster's environment."""
    cmd = _flight_engine("ballista_flight_py", laptop, tmp_path).command(Scenario("overlap", "1-2"), result_mode)
    assert cmd.argv[:3] == ["taskset", "-c", "0,1"]
    assert cmd.argv[cmd.argv.index("-m") + 1] == "bench.runners.ballista_flight_runner"
    assert cmd.argv[cmd.argv.index("--result-mode") + 1] == result_mode
    assert cmd.argv[cmd.argv.index("--bench-client") + 1].endswith("bench_client")
    assert cmd.env["BALLISTA_SCHEDULER_URL"] == "df://localhost:50123"
    assert cmd.env["BIO_INDEX_MODE"] == "shared" and cmd.env["BIO_TARGET_PARTITIONS"] == "2"


def test_python_receiver_returns_freed_memory(laptop, tmp_path):
    """The Python receiver runs with the system allocator for Arrow and two glibc arenas: with
    the defaults its process kept up to 1.9 GB of freed buffers at P = 8 (smoke run of
    2026-11-30). The Rust receiver and the cluster keep the defaults; the settings are recorded."""
    py = _flight_engine("ballista_flight_py", laptop, tmp_path)
    rs = _flight_engine("ballista_flight_rs", laptop, tmp_path)
    scenario = Scenario("overlap", "1-2")
    assert {k: py.command(scenario, "count").env[k] for k in PYTHON_RECEIVER_ENV} == PYTHON_RECEIVER_ENV
    assert PYTHON_RECEIVER_ENV == {"ARROW_DEFAULT_MEMORY_POOL": "system", "MALLOC_ARENA_MAX": "2"}
    assert not set(PYTHON_RECEIVER_ENV) & set(rs.command(scenario, "count").env)
    assert not set(PYTHON_RECEIVER_ENV) & set(py.env)
    assert py.env_record().items() >= PYTHON_RECEIVER_ENV.items()
    assert not set(PYTHON_RECEIVER_ENV) & set(rs.env_record())


@pytest.mark.parametrize("variant", ["ballista_flight_py", "ballista_flight_rs"])
def test_flight_variants_have_no_explain_run_and_no_full_mode(variant, laptop, tmp_path):
    e = _flight_engine(variant, laptop, tmp_path)
    assert e.explain_command(Scenario("overlap", "1-2"), tmp_path / "plan.txt", "count") is None
    with pytest.raises(ValueError, match="result mode A"):
        e.command(Scenario("overlap", "1-2"), "full")


def test_ballista_keeps_at_least_two_target_partitions(laptop, tmp_path):
    """P = 1: the Ballista binaries reject BIO_TARGET_PARTITIONS < 2 (runner.rs, target_partitions:
    with 1 partition DataFusion does not insert a hash repartition), so a single executor with
    1 slot computes 2 partitions in sequence."""
    assert engine("ballista", 1, laptop, tmp_path).env["BIO_TARGET_PARTITIONS"] == "2"
    assert engine("ballista", 2, laptop, tmp_path).env["BIO_TARGET_PARTITIONS"] == "2"
    assert engine("ballista", 8, laptop, tmp_path).env["BIO_TARGET_PARTITIONS"] == "8"


def test_sail_env_uses_parallelism():
    env = sail_env(4)
    assert env["SAIL_CLUSTER__WORKER_INITIAL_COUNT"] == "4"
    assert env["SAIL_EXECUTION__DEFAULT_PARALLELISM"] == "4"
    assert env["SAIL_CLUSTER__WORKER_TASK_SLOTS"] == str(WORKER_TASK_SLOTS) == "1"


def test_sail_engine_pins_server_to_the_block_cpus(laptop, tmp_path):
    sail = engine("sail", 4, laptop, tmp_path)
    assert sail.cpus == (2, 4, 6, 8) and sail.system == (0, 1)
    assert sail.command(Scenario("overlap", "1-2")).argv[:3] == ["taskset", "-c", "0,1"]


def _arg(argv, flag):
    return argv[argv.index(flag) + 1]


@pytest.mark.parametrize("variant, side, transport", [
    ("sail", "smaller", None), ("sail_right", "right", None), ("sail_stream_py", "smaller", "spark_connect"),
    ("sail_flight_py", "smaller", "flight"),
])
def test_sail_variants_route_to_sail_engine(variant, side, transport, laptop, tmp_path):
    """The sail variants run the Sail engine with result modes; the indexed side of overlap and
    the delivery are arguments of the client runner, not environment variables."""
    e = engine(variant, 2, laptop, tmp_path)
    e.port = 50124
    assert isinstance(e, engines.SailEngine) and e.supports_result_modes
    cmd = e.command(Scenario("overlap", "1-2"), "checksum")
    assert cmd.argv[cmd.argv.index("-m") + 1] == "bench.runners.sail_runner"
    assert _arg(cmd.argv, "--result-mode") == "checksum" and _arg(cmd.argv, "--overlap-side") == side
    stream = transport is not None
    assert ("--stream" in cmd.argv) == (transport == "spark_connect")
    assert ("--flight" in cmd.argv) == (transport == "flight")
    assert not any(k.startswith(("BIO_", "POLARS_")) for k in cmd.env)
    receiver = PYTHON_RECEIVER_ENV if stream else {}
    assert e.env_record() == {**sail_env(2), **receiver}
    # The Python receiver of sail_stream_py runs with the allocator settings of ballista_flight_py.
    assert ({k: cmd.env.get(k) for k in PYTHON_RECEIVER_ENV} == PYTHON_RECEIVER_ENV) == stream
    if stream:
        with pytest.raises(ValueError, match="result mode A"):
            e.command(Scenario("overlap", "1-2"), "full")
    else:
        assert _arg(e.command(Scenario("merge", "5"), "full").argv, "--result-mode") == "full"


def test_ballista_dir_prefers_submodule(tmp_path, monkeypatch):
    """The benchmark repository has Ballista in the engines/ballista-genomics submodule; a
    single-repository layout has it in `ballista_genomics/` next to `bench/`. Missing binaries in
    the submodule are an error with a build command for that directory, not a FileNotFoundError."""
    monkeypatch.setattr(engines, "REPO", tmp_path)
    assert engines.ballista_dir() == tmp_path / "ballista_genomics"
    submodule = tmp_path / "engines" / "ballista-genomics"
    submodule.mkdir(parents=True)
    assert engines.ballista_dir() == tmp_path / "ballista_genomics"  # empty submodule (not initialized)
    (submodule / "Cargo.toml").write_text("[package]\n")
    assert engines.ballista_dir() == submodule
    monkeypatch.setattr(engines, "BALLISTA_DIR", submodule)
    with pytest.raises(EngineError, match=r"missing binary .*cd engines/ballista-genomics && "
                                          r"CARGO_BUILD_JOBS=1 cargo build --release"):
        engines.require_ballista_binaries("release")


def test_uninitialised_submodule_is_reported_with_submodule_command(tmp_path, monkeypatch):
    """A clone without --recursive leaves engines/ballista-genomics empty: the error names the
    submodule command first, then the build in the submodule (not the fallback directory)."""
    monkeypatch.setattr(engines, "REPO", tmp_path)
    (tmp_path / "engines" / "ballista-genomics").mkdir(parents=True)
    monkeypatch.setattr(engines, "BALLISTA_DIR", engines.ballista_dir())
    with pytest.raises(EngineError) as info:
        engines.require_ballista_binaries("release")
    message = str(info.value)
    assert "git submodule update --init --recursive, then build: cd engines/ballista-genomics && " \
           "CARGO_BUILD_JOBS=1 cargo build --release --bin ballista_node" in message
    assert "ballista_genomics" not in message


def test_missing_ballista_binaries_are_reported_with_build_command(tmp_path, monkeypatch):
    monkeypatch.setattr(engines, "BALLISTA_DIR", tmp_path)
    with pytest.raises(EngineError, match=r"missing binary .*ballista_node.*cargo build --release"):
        engines.require_ballista_binaries("release")


@pytest.mark.parallelism(2)
def test_ballista_cluster_is_pinned_and_configured(machine, tmp_path):
    engine = engines.make_engine(
        "ballista", 2, layout=machine, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    first, second = cpus_for(machine, 2)
    engine.start()
    try:
        pids = engine.server_pids()
        assert {name: allowed(pid) for name, pid in pids.items()} == {
            "scheduler": set(machine.system), "executor_1": {first}, "executor_2": {second},
        }
        assert all("BIO_TARGET_PARTITIONS=2" in environ(pid) for pid in pids.values())
        for name in ("executor_1", "executor_2"):
            assert ", slots 1, " in (tmp_path / "logs" / f"{name}.log").read_text()
        cmd = engine.command(Scenario("merge", "1"))
        # gRPC limit of 512 MiB in every process, confirmed by the nodes.
        assert all("BALLISTA_GRPC_MAX_MESSAGE_BYTES=536870912" in environ(pid) for pid in pids.values())
        assert cmd.env["BALLISTA_GRPC_MAX_MESSAGE_BYTES"] == "536870912"
        for name in pids:
            assert "grpc max message 536870912 B" in (tmp_path / "logs" / f"{name}.log").read_text()
        assert cmd.argv[:3] == ["taskset", "-c", cpu_list(machine.system)]
        assert cmd.argv[3] == str(engines.BALLISTA_DIR / "target" / "debug" / "bench_client")
        assert cmd.env["BALLISTA_SCHEDULER_URL"] == f"df://localhost:{engine.port}"
        assert cmd.env["BIO_TARGET_PARTITIONS"] == "2" and cmd.cwd == engines.BALLISTA_DIR
        dirs = engine.shuffle_dirs()
        assert len(dirs) == 2 and all(d.is_dir() for d in dirs)
    finally:
        engine.stop()
    assert not any(Path(f"/proc/{pid}").exists() for pid in pids.values())
    assert not any(d.exists() for d in dirs)


@pytest.mark.parallelism(1)
def test_ballista_start_retries_when_executor_registration_fails(machine, tmp_path, monkeypatch):
    """A failed executor start (exit code 1) must retry the cluster start on new ports.
    Ballista 53 registered the executor before its gRPC server accepted connections, so with
    the gRPC port taken the registration was rejected ("Connection refused"; the same symptom
    came from a race in the 2026-10-02 smoke run, block N = 3). Ballista 55 binds the port
    before registering (#2225), so a taken port ends the executor already at bind time
    ("Address already in use")."""
    blocker = socket.socket()
    blocker.bind(("127.0.0.1", 0))  # taken (no listen()): the executor's bind will fail
    taken = blocker.getsockname()[1]
    real_free_port = engines.free_port
    calls = itertools.count(1)
    # The first attempt picks ports: scheduler, flight of executor 1 and gRPC of executor 1 (taken).
    monkeypatch.setattr(engines, "free_port", lambda: taken if next(calls) == 3 else real_free_port())
    engine = engines.make_engine(
        "ballista", 1, layout=machine, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    try:
        engine.start()
        assert set(engine.server_pids()) == {"scheduler", "executor_1"}
        assert "Address already in use" in (tmp_path / "logs" / "executor_1.log").read_text()
    finally:
        engine.stop()
        blocker.close()


@pytest.mark.parallelism(1)
def test_ballista_restart_replaces_processes(machine, tmp_path):
    engine = engines.make_engine(
        "ballista", 1, layout=machine, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    engine.start()
    try:
        before = set(engine.server_pids().values())
        engine.restart()
        after = set(engine.server_pids().values())
        assert len(after) == 2 and before.isdisjoint(after)
    finally:
        engine.stop()


@pytest.mark.parallelism(2)
def test_sail_server_is_pinned_and_configured(machine, tmp_path):
    engine = engines.make_engine(
        "sail", 2, layout=machine, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    engine.start()
    try:
        pid = engine.server_pids()["sail_server"]
        assert allowed(pid) == set(cpus_for(machine, 2))
        assert {
            "SAIL_MODE=local-cluster",
            "SAIL_CLUSTER__WORKER_INITIAL_COUNT=2",
            "SAIL_CLUSTER__WORKER_TASK_SLOTS=1",
            "SAIL_EXECUTION__DEFAULT_PARALLELISM=2",
            "MPLBACKEND=Agg",
        } <= environ(pid)
        assert not any(e.startswith("POLARS_") for e in environ(pid))
        cmd = engine.command(Scenario("overlap", "1-2"))
        assert cmd.argv[:6] == [
            "taskset", "-c", cpu_list(machine.system), sys.executable, "-m", "bench.runners.sail_runner",
        ]
        assert cmd.argv[cmd.argv.index("--remote") + 1] == f"sc://127.0.0.1:{engine.port}"
        assert cmd.cwd == engines.REPO
    finally:
        engine.stop()
    assert not Path(f"/proc/{pid}").exists()


def test_sail_engine_counts_session_workers_from_its_log(laptop, tmp_path):
    engine = engines.make_engine(
        "sail", 2, layout=laptop, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    log = tmp_path / "logs" / "sail_server.log"
    log.parent.mkdir()
    log.write_text("worker 1 server is ready\nworker 2 server is ready\nworker 3 server is ready\n")
    mark = engine.log_mark()
    with log.open("a") as f:
        f.write("creating session\nworker 1 server is ready\nworker 2 server is ready\n")
    assert engine.log_metrics(mark) == {"sail_workers": 2}


def test_polars_bio_engine_has_no_log_metrics(laptop, tmp_path):
    engine_ = engine("polars_bio", 2, laptop, tmp_path)
    assert engine_.log_metrics(engine_.log_mark()) == {}


def _fake_ballista(tmp_path: Path) -> Path:
    root = tmp_path / "ballista_genomics"
    (root / "src").mkdir(parents=True)
    (root / "src" / "lib.rs").write_text("// source\n")
    (root / "src" / "bin").mkdir()
    for entry in ("ballista_node", "bench_client", "dist_ops"):
        (root / "src" / "bin" / f"{entry}.rs").write_text("// entry point\n")
    (root / "Cargo.toml").write_text("[package]\n")
    (root / "Cargo.lock").write_text("")
    (root / "target" / "debug").mkdir(parents=True)
    for name in ("ballista_node", "bench_client"):
        (root / "target" / "debug" / name).write_bytes(b"binary")
    for source in (root / "Cargo.toml", root / "Cargo.lock", *(root / "src" / "bin").iterdir()):
        _set_mtime(source, 500_000)  # manifests older than the binaries: lib.rs decides the outcome
    return root


def _set_mtime(path: Path, t: float) -> None:
    os.utime(path, (t, t))


def test_stale_ballista_binary_is_rejected(tmp_path, monkeypatch):
    root = _fake_ballista(tmp_path)
    monkeypatch.setattr(engines, "BALLISTA_DIR", root)
    for binary in (root / "target" / "debug").iterdir():
        _set_mtime(binary, 1_000_000)
    _set_mtime(root / "src" / "lib.rs", 2_000_000)
    with pytest.raises(EngineError, match=r"ballista_node is older than .*lib\.rs.*cargo build"):
        engines.require_ballista_binaries("debug")
    _set_mtime(root / "src" / "lib.rs", 500_000)
    engines.require_ballista_binaries("debug")  # binaries newer than the sources


def test_ballista_freshness_tracks_cargo_lock(tmp_path, monkeypatch):
    """The shared kernels are a git dependency pinned by rev: a new rev changes Cargo.lock, which
    makes the binaries stale; documentation does not."""
    root = _fake_ballista(tmp_path)
    monkeypatch.setattr(engines, "BALLISTA_DIR", root)
    _set_mtime(root / "src" / "lib.rs", 500_000)
    for binary in (root / "target" / "debug").iterdir():
        _set_mtime(binary, 1_000_000)
    (root / "README.md").write_text("docs\n")
    _set_mtime(root / "README.md", 9_000_000_000)
    engines.require_ballista_binaries("debug")
    _set_mtime(root / "Cargo.lock", 2_000_000)
    with pytest.raises(EngineError, match=r"older than .*Cargo\.lock"):
        engines.require_ballista_binaries("debug")


def test_other_binaries_entry_points_do_not_make_a_binary_stale(tmp_path, monkeypatch):
    root = _fake_ballista(tmp_path)
    monkeypatch.setattr(engines, "BALLISTA_DIR", root)
    _set_mtime(root / "src" / "lib.rs", 500_000)
    _set_mtime(root / "target" / "debug" / "ballista_node", 1_000_000)
    _set_mtime(root / "target" / "debug" / "bench_client", 3_000_000)
    for entry in ("dist_ops", "bench_client"):
        _set_mtime(root / "src" / "bin" / f"{entry}.rs", 2_000_000)
        engines.require_ballista_binaries("debug")  # ballista_node does not depend on these entry points
    _set_mtime(root / "src" / "bin" / "bench_client.rs", 4_000_000)
    with pytest.raises(EngineError, match=r"bench_client is older than .*bench_client\.rs"):
        engines.require_ballista_binaries("debug")


def test_stop_kills_a_process_that_ignores_sigterm(laptop, tmp_path):
    engine = engines.make_engine("ballista", 1, layout=laptop, data_root=tmp_path, log_dir=tmp_path, profile="debug")
    proc = subprocess.Popen(
        [sys.executable, "-c",
         "import signal, sys, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); "
         "print('ready', flush=True); time.sleep(60)"],
        stdout=subprocess.PIPE, text=True,
    )
    assert proc.stdout.readline().strip() == "ready"
    engine.procs = {"scheduler": proc}
    t0 = time.monotonic()
    engine.stop(grace_s=1)
    assert time.monotonic() - t0 < 10 and proc.poll() is not None


@pytest.mark.parallelism(1)
def test_ballista_reports_a_dead_process(machine, tmp_path):
    engine = engines.make_engine(
        "ballista", 1, layout=machine, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    engine.start()
    try:
        assert engine.dead() == []
        os.kill(engine.server_pids()["executor_1"], signal.SIGKILL)
        deadline = time.monotonic() + 10
        while not engine.dead() and time.monotonic() < deadline:
            time.sleep(0.1)
        assert engine.dead() == ["executor_1"]
    finally:
        engine.stop()


@pytest.mark.parallelism(1)
def test_sail_start_retries_on_a_taken_port(machine, tmp_path, monkeypatch):
    blocker = socket.socket()
    blocker.bind(("127.0.0.1", 0))  # taken without listen(): the server cannot bind the port and exits
    taken = blocker.getsockname()[1]
    real_free_port = engines.free_port
    calls = itertools.count(1)
    monkeypatch.setattr(engines, "free_port", lambda: taken if next(calls) == 1 else real_free_port())
    engine = engines.make_engine(
        "sail", 1, layout=machine, data_root=tmp_path, log_dir=tmp_path / "logs", profile="debug",
    )
    try:
        engine.start()
        assert engine.port != taken and engine.dead() == []
    finally:
        engine.stop()
        blocker.close()


def test_polars_bio_engine_never_reports_dead_processes(laptop, tmp_path):
    engine_ = engine("polars_bio", 1, laptop, tmp_path)
    assert engine_.dead() == []
    engine_.restart(grace_s=1)


def test_inherited_engine_variables_are_dropped(laptop, tmp_path, monkeypatch):
    for name, value in {"SAIL_MODE": "local", "POLARS_MAX_THREADS": "12", "RUST_LOG": "warn",
                        "BIO_TARGET_PARTITIONS": "8", "BALLISTA_GRPC_MAX_MESSAGE_BYTES": "1",
                        "TOKIO_WORKER_THREADS": "3"}.items():
        monkeypatch.setenv(name, value)
    env = engines.base_env()
    assert not {"SAIL_MODE", "POLARS_MAX_THREADS", "RUST_LOG", "BIO_TARGET_PARTITIONS",
                "BALLISTA_GRPC_MAX_MESSAGE_BYTES", "TOKIO_WORKER_THREADS"} & set(env)
    assert env["MPLBACKEND"] == "Agg" and env["PATH"] == os.environ["PATH"]
    pb_env = engine("polars_bio", 2, laptop, tmp_path).command(Scenario("overlap", "1-2")).env
    assert pb_env["POLARS_MAX_THREADS"] == "2" and "SAIL_MODE" not in pb_env and "RUST_LOG" not in pb_env
    ballista = engine("ballista", 4, laptop, tmp_path)
    assert ballista.env["BIO_TARGET_PARTITIONS"] == "4" and "RUST_LOG" not in ballista.env


def test_env_records_list_what_the_tool_sets(laptop, tmp_path):
    assert engine("polars_bio", 4, laptop, tmp_path).env_record() == {"POLARS_MAX_THREADS": "4"}
    assert engine("ballista", 4, laptop, tmp_path).env_record() == {
        "BIO_TARGET_PARTITIONS": "4", "BALLISTA_GRPC_MAX_MESSAGE_BYTES": "536870912",
        "BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller",
    }
    assert engine("ballista_local", 4, laptop, tmp_path).env_record() == {
        "BIO_TARGET_PARTITIONS": "4", "BALLISTA_GRPC_MAX_MESSAGE_BYTES": "536870912",
        "BIO_INDEX_MODE": "local", "BIO_OVERLAP_INDEX_SIDE": "smaller",
    }
    sail = engine("sail", 4, laptop, tmp_path).env_record()
    assert sail == sail_env(4)  # no polars-bio in the server: no POLARS_MAX_THREADS


def test_sail_server_gets_only_the_sail_variables(laptop, tmp_path, monkeypatch):
    """sail_stream_py: the Python receiver settings go to the runner, not to the Sail server, so
    the servers of sail and sail_stream_py run alike."""
    started = []

    def popen(argv, **kwargs):
        started.append(kwargs["env"])
        return _FakePopen(argv, **kwargs)

    monkeypatch.setattr(engines.subprocess, "Popen", popen)
    monkeypatch.setattr(engines, "wait_for_port", lambda *args, **kwargs: None)
    for variant in ("sail", "sail_stream_py", "sail_flight_py"):
        engine(variant, 2, laptop, tmp_path).start()
    sail, stream, flight = started
    assert {k: v for k, v in flight.items() if k.startswith("SAIL_")} == sail_env(2)
    assert not set(PYTHON_RECEIVER_ENV) & set(flight)
    assert {k: v for k, v in sail.items() if k.startswith("SAIL_")} == sail_env(2)
    assert {k: v for k, v in stream.items() if k.startswith("SAIL_")} == sail_env(2)
    assert not set(PYTHON_RECEIVER_ENV) & set(stream)


def _fake_cluster(monkeypatch) -> list[_FakePopen]:
    spawned: list[_FakePopen] = []

    def popen(argv, **kwargs):
        spawned.append(_FakePopen(argv, **kwargs))
        return spawned[-1]

    monkeypatch.setattr(engines, "require_ballista_binaries", lambda profile: None)
    monkeypatch.setattr(engines.subprocess, "Popen", popen)
    monkeypatch.setattr(
        engines, "_registered_executors", lambda port: sum("executor" in p.argv for p in spawned)
    )
    return spawned


@pytest.mark.parametrize(
    "variant, variable, value",
    [("ballista_local", "BIO_INDEX_MODE", "local"), ("ballista_right", "BIO_OVERLAP_INDEX_SIDE", "right")],
)
def test_variant_env_reaches_cluster_and_client(variant, variable, value, laptop, tmp_path, monkeypatch):
    spawned = _fake_cluster(monkeypatch)
    ballista = engine(variant, 2, laptop, tmp_path)
    ballista.start()
    try:
        assert all(p.env[variable] == value for p in spawned) and len(spawned) == 3
        assert ballista.command(Scenario("overlap", "1-2")).env[variable] == value
        assert ballista.env_record()[variable] == value
    finally:
        ballista.stop()
    plain = engine("ballista", 2, laptop, tmp_path)
    assert plain.env[variable] != value and plain.env_record()[variable] == plain.env[variable]


def test_index_dir_is_shared_on_tmpfs_and_removed_on_stop(laptop, tmp_path, monkeypatch):
    """BIO_INDEX_DIR: one directory for the scheduler, the executors and the client, on the
    tmpfs (INDEX_TMPFS, /dev/shm): an index file there never goes to disk. Removed when the
    engine stops."""
    shm = tmp_path / "shm"
    shm.mkdir()
    monkeypatch.setattr(engines, "INDEX_TMPFS", shm)
    spawned = _fake_cluster(monkeypatch)
    ballista = engine("ballista", 2, laptop, tmp_path)
    ballista.start()
    try:
        dirs = {p.env["BIO_INDEX_DIR"] for p in spawned}
        assert len(dirs) == 1
        index_dir = Path(dirs.pop())
        assert ballista.command(Scenario("merge", "1")).env["BIO_INDEX_DIR"] == str(index_dir)
        assert index_dir.parent.parent == shm
        assert index_dir.parent.name.startswith(engines.INDEX_DIR_PREFIX)
        index_dir.mkdir()
        (index_dir / "index.arrow").write_bytes(b"x")
    finally:
        ballista.stop()
    assert not index_dir.exists() and list(shm.iterdir()) == []


def test_index_dir_without_tmpfs_is_in_the_block_directory(laptop, tmp_path, monkeypatch):
    """A system without /dev/shm (macOS): the index directory lies in the block's temporary
    directory, next to the executors' work directories."""
    monkeypatch.setattr(engines, "INDEX_TMPFS", tmp_path / "no-shm")
    spawned = _fake_cluster(monkeypatch)
    ballista = engine("ballista", 2, laptop, tmp_path)
    ballista.start()
    try:
        index_dir = Path({p.env["BIO_INDEX_DIR"] for p in spawned}.pop())
        assert index_dir.parent == ballista.shuffle_dirs()[0].parent
    finally:
        ballista.stop()
    assert not index_dir.parent.exists()


@pytest.mark.parametrize("variant", ["polars_bio", "ballista"])
def test_result_mode_is_passed_to_the_runner(variant, laptop, tmp_path, monkeypatch):
    _fake_cluster(monkeypatch)
    eng = engine(variant, 2, laptop, tmp_path)
    eng.start()
    try:
        assert eng.supports_result_modes
        full = eng.command(Scenario("merge", "1"))
        count = eng.command(Scenario("merge", "1"), "count")
        assert "--result-mode" not in full.argv
        assert count.argv[-2:] == ["--result-mode", "count"]
    finally:
        eng.stop()


def test_ballista_log_metrics_include_index_build_time(laptop, tmp_path):
    ballista = engine("ballista", 2, laptop, tmp_path)
    (tmp_path / "logs").mkdir()
    mark = ballista.log_mark()
    (tmp_path / "logs" / "executor_2.log").write_text(
        "INFO ballista_genomics::indexed_probe: index_build_ms=250 index_rows=9 index_bytes=99\n"
    )
    assert ballista.log_metrics(mark) == {"index_build_s": 0.25}
    assert ballista.log_metrics(ballista.log_mark()) == {}


def _fake_version_info(root: Path, profile: str, info: dict) -> None:
    """A bench_client that answers --version-info with `info`."""
    binary = root / "target" / profile / "bench_client"
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_text(f"#!/bin/sh\necho '{json.dumps(info)}'\n")
    binary.chmod(0o755)


def test_ballista_build_info_reads_version_info(tmp_path, monkeypatch):
    monkeypatch.setattr(engines, "BALLISTA_DIR", tmp_path)
    _fake_version_info(tmp_path, "release", {"coitrees_variant": "avx", "ballista": "55.0.0"})
    assert engines.ballista_build_info("release")["coitrees_variant"] == "avx"


@pytest.mark.parametrize("machine, variant, ok", [
    ("x86_64", "avx", True), ("x86_64", "basic", False), ("x86_64", None, False),
    ("aarch64", "neon", True), ("aarch64", "basic", False),
])
def test_ballista_variant_must_match_the_polars_bio_wheel(tmp_path, monkeypatch, machine, variant, ok):
    """A RUSTFLAGS in the build environment overrides .cargo/config.toml and silently gives the
    basic COITree, while the polars-bio wheel uses the SIMD one: such binaries are refused."""
    monkeypatch.setattr(engines, "BALLISTA_DIR", tmp_path)
    monkeypatch.setattr(engines.platform, "machine", lambda: machine)
    _fake_version_info(tmp_path, "debug", {} if variant is None else {"coitrees_variant": variant})
    if ok:
        engines.require_ballista_variant("debug")
    else:
        with pytest.raises(EngineError, match="COITree variant"):
            engines.require_ballista_variant("debug")


def test_build_configuration_makes_binaries_stale(tmp_path, monkeypatch):
    """.cargo/config.toml (the target CPU, hence the COITree variant) and rust-toolchain.toml
    are sources of the binaries."""
    root = _fake_ballista(tmp_path)
    monkeypatch.setattr(engines, "BALLISTA_DIR", root)
    for binary in (root / "target" / "debug").iterdir():
        _set_mtime(binary, 1_000_000)
    _set_mtime(root / "src" / "lib.rs", 500_000)
    for name in (".cargo/config.toml", "rust-toolchain.toml"):
        path = root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("# build\n")
        _set_mtime(path, 2_000_000)
        with pytest.raises(EngineError, match=rf"older than .*{path.name}"):
            engines.require_ballista_binaries("debug")
        _set_mtime(path, 500_000)
    engines.require_ballista_binaries("debug")


@pytest.mark.parametrize("result_mode", ["count", "checksum"])
@pytest.mark.parametrize("variant", ["polars_bio_parquet", "ballista_parquet", "sail_parquet", "datafusion_distributed_parquet"])
def test_parquet_command_passes_the_directory(variant, result_mode, laptop, tmp_path):
    """A write Parquet variant writes in its warm-up and its measured runs alike: the runner gets
    `--result-mode parquet --parquet-dir DIR` whether the orchestrator asks for count or checksum."""
    e = engine(variant, 2, laptop, tmp_path)
    e.port = 50123
    assert e.writes_parquet
    out = tmp_path / "run"
    cmd = e.command(Scenario("overlap", "1-2"), result_mode, parquet_dir=out)
    assert cmd.argv[cmd.argv.index("--result-mode") + 1] == "parquet"
    assert cmd.argv[cmd.argv.index("--parquet-dir") + 1] == str(out)


@pytest.mark.parametrize("variant", ["polars_bio", "ballista", "sail", "datafusion_distributed"])
def test_parquet_dir_refused_by_other_engines(variant, laptop, tmp_path):
    e = engine(variant, 2, laptop, tmp_path)
    e.port = 50123
    assert not e.writes_parquet
    with pytest.raises(ValueError, match="parquet"):
        e.command(Scenario("overlap", "1-2"), "count", parquet_dir=tmp_path / "run")


@pytest.mark.parametrize("variant", ["polars_bio_parquet", "ballista_parquet", "sail_parquet", "datafusion_distributed_parquet"])
def test_parquet_engine_needs_a_directory(variant, laptop, tmp_path):
    e = engine(variant, 2, laptop, tmp_path)
    e.port = 50123
    with pytest.raises(ValueError, match="parquet_dir"):
        e.command(Scenario("overlap", "1-2"), "count")


# --- datafusion-distributed: P workers, no scheduler, the client is the coordinator ---


def _fake_workers(monkeypatch) -> list[_FakePopen]:
    spawned: list[_FakePopen] = []

    def popen(argv, **kwargs):
        spawned.append(_FakePopen(argv, **kwargs))
        return spawned[-1]

    monkeypatch.setattr(engines, "require_dfd_binaries", lambda profile: None)
    monkeypatch.setattr(engines.subprocess, "Popen", popen)
    monkeypatch.setattr(engines, "wait_for_port", lambda *args, **kwargs: None)
    return spawned


def _listen_address(worker: _FakePopen) -> str:
    return worker.argv[worker.argv.index("--listen") + 1]


def test_dfd_engine_pins_one_worker_per_cpu(laptop, tmp_path, monkeypatch):
    """P = 4: worker k on the k-th CPU of the layout, the client (the coordinator) on the system
    core, BIO_TARGET_PARTITIONS = P in the client."""
    spawned = _fake_workers(monkeypatch)
    dfd = engine("datafusion_distributed", 4, laptop, tmp_path)
    dfd.start()
    try:
        assert [p.argv[:3] for p in spawned] == [["taskset", "-c", str(c)] for c in (2, 4, 6, 8)]
        assert all(p.argv[3].endswith("/dfd_worker") for p in spawned)
        assert dfd.cpus == (2, 4, 6, 8)
        assert list(dfd.server_pids()) == ["worker_1", "worker_2", "worker_3", "worker_4"]
        assert dfd.shuffle_dirs() == [] and dfd.supports_result_modes
        cmd = dfd.command(Scenario("overlap", "1-2"), "count")
        assert cmd.argv[:3] == ["taskset", "-c", "0,1"] and cmd.argv[3].endswith("/dfd_bench_client")
        assert cmd.argv[-2:] == ["--result-mode", "count"]
        assert cmd.env["BIO_TARGET_PARTITIONS"] == "4"
        assert "--result-mode" not in dfd.command(Scenario("merge", "1")).argv
    finally:
        dfd.stop()


def test_dfd_engine_uses_two_tasks_at_p1(laptop, tmp_path, monkeypatch):
    """datafusion-distributed runs a stage of a single task in the client: P = 1 is two tasks on one
    worker (as Ballista's two partitions on one executor)."""
    spawned = _fake_workers(monkeypatch)
    dfd = engine("datafusion_distributed", 1, laptop, tmp_path)
    dfd.start()
    try:
        assert len(spawned) == 1
        assert dfd.command(Scenario("overlap", "1-2")).env["BIO_TARGET_PARTITIONS"] == "2"
        assert dfd.env_record() == {
            "BIO_TARGET_PARTITIONS": "2", "BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller",
        }
    finally:
        dfd.stop()


def test_dfd_command_passes_every_worker_address(laptop, tmp_path, monkeypatch):
    """DFD_WORKERS: the addresses in the order of the CPUs (task k runs on worker k mod P)."""
    spawned = _fake_workers(monkeypatch)
    dfd = engine("datafusion_distributed", 3, laptop, tmp_path)
    dfd.start()
    try:
        workers = dfd.command(Scenario("overlap", "1-2")).env["DFD_WORKERS"].split(",")
        assert workers == [f"http://{_listen_address(p)}" for p in spawned] and len(set(workers)) == 3
    finally:
        dfd.stop()


def test_dfd_stop_removes_index_dir_and_processes(laptop, tmp_path, monkeypatch):
    """The index directory is one for the workers and the client, on the tmpfs, and is gone with the
    engine; a restart starts new workers."""
    shm = tmp_path / "shm"
    shm.mkdir()
    monkeypatch.setattr(engines, "INDEX_TMPFS", shm)
    spawned = _fake_workers(monkeypatch)
    dfd = engine("datafusion_distributed", 2, laptop, tmp_path)
    dfd.start()
    dirs = {p.env["BIO_INDEX_DIR"] for p in spawned} | {dfd.command(Scenario("merge", "1")).env["BIO_INDEX_DIR"]}
    index_dir = Path(dirs.pop())
    assert not dirs and index_dir.parent.parent == shm
    assert index_dir.parent.name.startswith(engines.INDEX_DIR_PREFIX)
    index_dir.mkdir()
    (index_dir / "index.arrow").write_bytes(b"x")
    dfd.restart()
    assert not index_dir.exists() and len(spawned) == 4
    assert [p.returncode for p in spawned[:2]] == [-15, -15] and dfd.dead() == []
    spawned[-1].returncode = 1
    assert dfd.dead() == ["worker_2"]
    dfd.stop()
    assert list(shm.iterdir()) == [] and dfd.server_pids() == {}


def test_dfd_log_metrics_include_index_build_time(laptop, tmp_path):
    dfd = engine("datafusion_distributed", 2, laptop, tmp_path)
    (tmp_path / "logs").mkdir()
    mark = dfd.log_mark()
    (tmp_path / "logs" / "worker_2.log").write_text(
        "INFO genomics_interval_kernels::indexed_probe: index_build_ms=250 index_rows=9 index_bytes=99\n"
    )
    assert dfd.log_metrics(mark) == {"index_build_s": 0.25}
    assert dfd.log_metrics(dfd.log_mark()) == {}


@pytest.mark.parametrize("receivers, copies", [((1,), 0), ((2,), 1), ((1, 2), 1)])
def test_dfd_log_metrics_of_a_broadcast_index(receivers, copies, laptop, tmp_path):
    """The index is built by worker 1; a copy received there does not go over the network. The slowest
    receiver gives the time."""
    dfd = engine("datafusion_distributed_broadcast", 2, laptop, tmp_path)
    assert dfd.env_record()["BIO_INDEX_MODE"] == "broadcast" and "dfd_worker --host" not in dfd.env_record()
    own_hosts = engine("datafusion_distributed_broadcast_hosts", 2, laptop, tmp_path)
    assert own_hosts.env_record() == {**dfd.env_record(), "dfd_worker --host": "host-1..host-2"}
    (tmp_path / "logs").mkdir()
    mark = dfd.log_mark()
    lines = [(1, "index_build_ms=250 index_rows=9 index_bytes=99")]
    lines += [(k, f"index_receive_ms={k}0 index_bytes=99") for k in receivers]
    for k, line in lines:
        with (tmp_path / "logs" / f"worker_{k}.log").open("a") as log:
            log.write(f"INFO genomics_interval_kernels::index_build: {line}\n")
    assert dfd.log_metrics(mark) == {
        "index_build_s": 0.25, "index_receive_s": max(receivers) / 100, "index_network_copies": copies,
    }


def test_dfd_explain_command(laptop, tmp_path, monkeypatch):
    _fake_workers(monkeypatch)
    dfd = engine("datafusion_distributed", 2, laptop, tmp_path)
    dfd.start()
    try:
        cmd = dfd.explain_command(Scenario("overlap", "1-2"), tmp_path / "plan.txt", "count")
        assert cmd.argv[-2:] == ["--explain-analyze", str(tmp_path / "plan.txt")]
    finally:
        dfd.stop()
    assert engine("datafusion_distributed_parquet", 2, laptop, tmp_path).explain_command(
        Scenario("overlap", "1-2"), tmp_path / "plan.txt") is None


def test_stale_dfd_binary_is_rejected(tmp_path, monkeypatch):
    root = tmp_path / "datafusion-distributed-genomics"
    (root / "src" / "bin").mkdir(parents=True)
    (root / "target" / "debug").mkdir(parents=True)
    sources = [root / "Cargo.toml", root / "Cargo.lock", root / "src" / "session.rs"]
    sources += [root / "src" / "bin" / f"{name}.rs" for name in ("dfd_worker", "dfd_bench_client")]
    for source in sources:
        source.write_text("")
        _set_mtime(source, 500_000)
    monkeypatch.setattr(engines, "DFD_DIR", root)
    with pytest.raises(EngineError, match=r"missing binary .*dfd_worker.*cargo build"):
        engines.require_dfd_binaries("debug")
    for name in ("dfd_worker", "dfd_bench_client"):
        (root / "target" / "debug" / name).write_bytes(b"binary")
        _set_mtime(root / "target" / "debug" / name, 1_000_000)
    engines.require_dfd_binaries("debug")
    _set_mtime(root / "src" / "session.rs", 2_000_000)
    with pytest.raises(EngineError, match=r"dfd_worker is older than .*session\.rs.*cargo build"):
        engines.require_dfd_binaries("debug")


def test_uninitialised_dfd_submodule_is_reported(tmp_path, monkeypatch):
    root = tmp_path / "engines" / "datafusion-distributed-genomics"
    root.mkdir(parents=True)
    monkeypatch.setattr(engines, "DFD_DIR", root)
    with pytest.raises(EngineError, match="git submodule update --init"):
        engines.require_dfd_binaries("debug")


def test_dfd_variables_are_not_inherited(monkeypatch):
    monkeypatch.setenv("DFD_WORKERS", "http://127.0.0.1:1")
    assert "DFD_WORKERS" not in engines.base_env()


def test_dfd_engine_runs_a_query(machine, tmp_path):
    """Real processes (debug binaries): pinned workers, readiness, a run, a clean stop."""
    from tests.parquet_fixture import FIXTURE_A, FIXTURE_B, write_parts

    left, right = write_parts(FIXTURE_A, tmp_path / "a"), write_parts(FIXTURE_B, tmp_path / "b")
    dfd = engine("datafusion_distributed", 2, machine, tmp_path)
    dfd.start()
    pids = dfd.server_pids()
    try:
        for pid, cpu in zip(pids.values(), cpus_for(machine, 2)):
            assert allowed(pid) == {cpu}
        cmd = dfd.command(Scenario("overlap", "1-2"), "count")
        argv = [str(left) if a.endswith("fBrain-DS14718") else str(right) if a.endswith("exons") else a for a in cmd.argv]
        done = subprocess.run(argv, env=cmd.env, cwd=cmd.cwd, capture_output=True, text=True, timeout=60)
        assert done.returncode == 0, done.stderr
        assert json.loads(done.stdout)["rows"] > 0
    finally:
        dfd.stop()
    assert not any(Path(f"/proc/{pid}").exists() for pid in pids.values())
