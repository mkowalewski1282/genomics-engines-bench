"""Checks before the first measurement of a series: the CPU topology can be read, at least
P = 1 and the control run (2 CPUs) fit outside the system core, taskset and pysail are present,
swap is empty, the binaries of Ballista and datafusion-distributed exist and are fresh, and the
engines run the same kernels: the native module of sail-genomics is a release build, all engines use
the COITree variant of the polars-bio wheel and are built from the same pinned commit of
genomics-interval-kernels (`git:<rev>`, never a local checkout). Every error aborts the series
before the first measurement (exit code 2).
A P larger than the CPU layout does not abort the series: preflight warns and the orchestrator
skips those blocks with a stated reason (the default series is meant to run on a smaller
machine and show the gaps in the report)."""

from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

from bench import metrics
from bench.config import PARQUET_VARIANTS, ConfigError, SeriesConfig
from bench.cpus import SYSFS_CPU, CpuLayout, TopologyError, control_cpus, max_parallelism, read_layout
from bench.engines import (
    CONTROL_THREADS, POLARS_BIO_COITREES_VARIANT, ballista_build_info, dfd_build_info,
    require_ballista_binaries, require_ballista_variant, require_dfd_binaries, uses_ballista, uses_dfd,
)


def cpu_layout(sysfs: Path = SYSFS_CPU) -> CpuLayout:
    """CPU layout of this process (the affinity mask); an unreadable topology → ConfigError with the reason."""
    try:
        return read_layout(sysfs)
    except TopologyError as e:
        raise ConfigError(f"cannot read the CPU topology: {e}") from e


def check_cpus(cfg: SeriesConfig, layout: CpuLayout) -> list[int]:
    """The P values of the series that do not fit the layout (they will be skipped). An error when
    there is not a single CPU outside the system core (P = 1) or not two CPUs for the control run."""
    available = max_parallelism(layout)
    if available < 1:
        raise ConfigError(
            f"no CPU outside the system core {list(layout.system)} - a series needs at least P = 1"
        )
    control = control_cpus(layout)
    if len(control) < CONTROL_THREADS:
        raise ConfigError(
            f"the control run needs {CONTROL_THREADS} CPUs outside the system core "
            f"{list(layout.system)}, available: {list(layout.order)}"
        )
    return [p for p in cfg.parallelism if p > available]


def _importable(module: str) -> bool:
    """Whether `import module` succeeds. The import runs in a separate process so that the
    orchestrator does not load the native pysail library (memory on a 5 GB machine) while a
    broken extension is still detected."""
    try:
        done = subprocess.run(
            [sys.executable, "-c", f"import {module}"], capture_output=True, timeout=120, env=os.environ.copy()
        )
    except subprocess.TimeoutExpired:
        return False
    return done.returncode == 0


def check_tools(variants) -> None:
    if shutil.which("taskset") is None:
        raise ConfigError("taskset not found (package util-linux) - it pins engines to CPUs")
    if uses_sail(variants) and not _importable("pysail"):
        raise ConfigError("pysail is not importable - run 'uv sync'")
    if "ballista_flight_py" in variants and not _importable("pyarrow.flight"):
        raise ConfigError(
            "pyarrow.flight is not importable - the Python receiver of ballista_flight_py needs it; run 'uv sync'"
        )


def uses_sail(variants) -> bool:
    return any(v.startswith("sail") for v in variants)


def sail_build_info() -> dict:
    """`sail_genomics._native.build_info()`, read in a separate process (the orchestrator does not
    load the module)."""
    code = "import json; from sail_genomics import _native; print(json.dumps(_native.build_info()))"
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=120, env=os.environ.copy()
    )
    if done.returncode != 0:
        raise ConfigError(
            "the native module of sail-genomics is not importable - run 'uv sync' (it builds the module): "
            + done.stderr.strip()[-300:]
        )
    return json.loads(done.stdout)


#: Manifests that pin genomics-interval-kernels, per engine (the submodules of this repository).
KERNELS_MANIFESTS = {
    "bench_client": Path(__file__).resolve().parent.parent / "engines" / "ballista-genomics" / "Cargo.toml",
    "sail_genomics._native": Path(__file__).resolve().parent.parent / "engines" / "sail-genomics" / "native" / "Cargo.toml",
    "dfd_bench_client":
        Path(__file__).resolve().parent.parent / "engines" / "datafusion-distributed-genomics" / "Cargo.toml",
}
_KERNELS_REV = re.compile(r'genomics-interval-kernels = \{[^}\n]*rev = "([0-9a-f]{40})"')


def pinned_kernels(manifest: Path) -> str | None:
    """`git:<rev>` of genomics-interval-kernels pinned in a Cargo.toml (None: no pin found)."""
    try:
        match = _KERNELS_REV.search(manifest.read_text())
    except OSError:
        return None
    return f"git:{match.group(1)}" if match else None


def check_kernels(infos: dict[str, dict | None], pinned: dict[str, str | None] | None = None) -> None:
    """The engines of a series run the same kernels. `infos`: what each engine reports about its
    build, under the names of KERNELS_MANIFESTS (None - an engine that is not in the series).

    Each one is built from the pinned commit of genomics-interval-kernels (`kernels_source` =
    `git:<rev>`), all of them from the same one, with the same COITree variant (that of the Ballista
    binaries; without Ballista in the series: of the polars-bio wheel), and the native module of
    sail-genomics in release mode. `pinned`: the `git:<rev>` each engine's Cargo.toml pins (default:
    read from the submodules); a build of another rev (e.g. a `[patch]` to another commit) is
    rejected too."""
    if pinned is None:
        pinned = {name: pinned_kernels(path) for name, path in KERNELS_MANIFESTS.items()}
    built = {name: info for name, info in infos.items() if info is not None}
    for name, info in built.items():
        source = info.get("kernels_source")
        if not str(source or "").startswith("git:"):
            raise ConfigError(
                f"{name} is built from {source!r}, not from the pinned commit of "
                "genomics-interval-kernels (git:<rev>) - rebuild it without the local [patch]"
            )
        expected = pinned.get(name)
        if expected is not None and source != expected:
            raise ConfigError(f"{name} is built from {source}, its Cargo.toml pins {expected} - rebuild it")
    sail = built.get("sail_genomics._native")
    if sail is not None and sail.get("release") is not True:
        raise ConfigError(
            "sail_genomics._native is a debug build - measurements need the release build of 'uv sync' "
            "([tool.maturin] profile = release in engines/sail-genomics)"
        )
    ballista = built.get("bench_client", {})
    expected = ballista.get("coitrees_variant") or POLARS_BIO_COITREES_VARIANT.get(platform.machine())
    for name, info in built.items():
        # The key of the native module of sail-genomics is `coitree_variant`.
        variant = info.get("coitrees_variant", info.get("coitree_variant"))
        if expected is not None and variant != expected:
            raise ConfigError(
                f"{name} uses the COITree variant {variant!r}, the other engines {expected!r} - "
                "rebuild it without RUSTFLAGS"
            )
    sources = {name: info["kernels_source"] for name, info in built.items()}
    if len(set(sources.values())) > 1:
        raise ConfigError(
            f"the engines run different kernels: {', '.join(f'{n} {s}' for n, s in sources.items())} - pin the "
            "same rev of genomics-interval-kernels in every submodule"
        )


def check_swap(used: int) -> None:
    if used > 0:
        raise ConfigError(
            f"swap is not empty ({used // 2**20} MiB used) - a run touching swap is invalid, so "
            "a series starts from empty swap: on WSL2 run 'wsl --shutdown' in Windows and reopen "
            "the terminal; on native Linux run 'sudo swapoff -a && sudo swapon -a'"
        )


def check_index_leftovers() -> None:
    """Index directories (of Ballista or datafusion-distributed) left on the tmpfs by a series that was killed without
    cleanup (SIGKILL): a tmpfs is memory, so they would take it from every run of the series."""
    from bench import engines

    if not engines.INDEX_TMPFS.is_dir():
        return
    left = sorted(d for d in engines.INDEX_TMPFS.iterdir()
                  if d.is_dir() and d.name.startswith(engines.INDEX_DIR_PREFIX))
    if left:
        size = sum(metrics.dir_size(d) for d in left)
        raise ConfigError(
            f"index directories left on {engines.INDEX_TMPFS} take {size // 2**20} MiB of "
            f"memory: {', '.join(d.name for d in left)} - a killed series left them; remove them "
            f"(rm -r {engines.INDEX_TMPFS}/{engines.INDEX_DIR_PREFIX}*) when no series runs"
        )


#: Free space the output directory of the write Parquet variants needs before a series: the
#: largest result (overlap 7-8 and 8-7, 307 M rows) takes 1.11 GiB of files per run (memory and disk
#: trial of 2026-12-22, bench/conf/parquet_memory.yaml); a run's files are removed after it, so
#: this keeps a wide margin over twice that.
OUTPUT_MIN_FREE_BYTES = 20 * 2**30
#: Below this much free space on C: (WSL: the Linux disk is a growing file on C:, and a full C:
#: stops WSL) a warning is printed.
WINDOWS_C = Path("/mnt/c")
WINDOWS_C_WARN_BYTES = 20 * 2**30


#: The mount table: the filesystem of the output directory (no tmpfs - it is memory).
MOUNTS = Path("/proc/mounts")


def _filesystem_type(path: Path) -> str | None:
    """The type of the filesystem `path` (resolved: symlinks followed) is on, from MOUNTS."""
    real = Path(os.path.realpath(path))
    best, kind = -1, None
    try:
        lines = MOUNTS.read_text().splitlines()
    except OSError:
        return None
    for line in lines:
        fields = line.split()
        if len(fields) < 3:
            continue
        # Spaces, tabs, newlines and backslashes are escaped as octal (\040, \011, \012, \134).
        mountpoint = Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), fields[1]))
        if real == mountpoint or mountpoint in real.parents:
            depth = len(mountpoint.parts)
            # `>=`: of several mounts on one mount point the last one of the table is visible.
            if depth >= best:
                best, kind = depth, fields[2]
    return kind


def check_output_dir(path: Path) -> None:
    """The output directory of the write Parquet variants (config `output_dir`): created if
    missing; it must be empty - a series removes its files, so files left in it come from a series
    that was killed (they would also take the space of this one) - and have
    OUTPUT_MIN_FREE_BYTES free."""
    path.mkdir(parents=True, exist_ok=True)
    kind = _filesystem_type(path)
    if kind in ("tmpfs", "ramfs"):
        raise ConfigError(f"output_dir {path} is on a {kind} (memory): give a directory on a disk")
    left = sorted(p.name for p in path.iterdir())
    if left:
        raise ConfigError(
            f"output_dir {path} holds {', '.join(left[:5])}{' ...' if len(left) > 5 else ''} - left by a "
            f"series that was killed; remove them (rm -r {path}/*) when no series runs"
        )
    free = shutil.disk_usage(path).free
    if free < OUTPUT_MIN_FREE_BYTES:
        raise ConfigError(
            f"output_dir {path}: {free / 2**30:.1f} GiB free, the write Parquet variants need "
            f"{OUTPUT_MIN_FREE_BYTES / 2**30:.0f} GiB"
        )
    if WINDOWS_C.is_dir():
        try:
            c_free = shutil.disk_usage(WINDOWS_C).free
        except OSError:
            return
        if c_free < WINDOWS_C_WARN_BYTES:
            print(
                f"warning: {c_free / 2**30:.1f} GiB free on {WINDOWS_C} - the WSL disk grows on C:, "
                "and a full C: stops WSL",
                file=sys.stderr,
            )


def run(cfg: SeriesConfig, profile: str, layout: CpuLayout) -> list[int]:
    """All the checks; returns the P values the orchestrator will skip (a warning on stderr)."""
    skipped = check_cpus(cfg, layout)
    check_swap(metrics.swap_used())
    check_tools(cfg.variants)
    builds: dict[str, dict | None] = dict.fromkeys(KERNELS_MANIFESTS)
    if uses_ballista(cfg.variants) or uses_dfd(cfg.variants):
        check_index_leftovers()
    if uses_ballista(cfg.variants):
        require_ballista_binaries(profile)
        require_ballista_variant(profile)
        builds["bench_client"] = ballista_build_info(profile)
    if uses_dfd(cfg.variants):
        require_dfd_binaries(profile)
        builds["dfd_bench_client"] = dfd_build_info(profile)
    if uses_sail(cfg.variants):
        builds["sail_genomics._native"] = sail_build_info()
    check_kernels(builds)
    if PARQUET_VARIANTS & set(cfg.variants):
        check_output_dir(cfg.output_dir)
    if skipped:
        print(
            f"warning: P = {', '.join(map(str, skipped))} exceed the {max_parallelism(layout)} CPUs "
            "outside the system core - those blocks will be skipped (reason recorded in the results)",
            file=sys.stderr,
        )
    return skipped
