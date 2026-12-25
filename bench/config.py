"""Configuration of a measurement series and its expansion into blocks (variant × P).

A YAML file describes the series: scenarios (operation and data), variants, values of P
(parallelism — the number of CPUs of a block), number of rounds, warm-up, time limit, drift
tolerance of the control run and the ordering seed.
The configuration is validated in full before the first measurement — an unknown key or missing
data is an error, not a silent default."""

from __future__ import annotations

import os
import random
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from bench.data.datasets import resolve
from bench.ops import OPS, UNARY_OPS

REPO = Path(__file__).resolve().parent.parent

#: Series variants — compared at equal resources P: polars_bio — one process with P threads on
#: P CPUs; ballista — P executors with 1 slot each, every one on a single CPU; sail — one server
#: process with P workers of 1 slot each on P CPUs (mapInArrow with the native module of
#: engines/sail-genomics on the shared kernels). ballista_local and ballista_right are the same
#: Ballista engine with a different environment of all its processes and of the client
#: (VARIANT_ENV). ballista_flight_py, ballista_flight_rs, sail_stream_py and sail_flight_py
#: deliver the result to the client (VARIANT_DELIVERY). sail_right: sail with overlap indexing df2
#: (SAIL_VARIANTS). datafusion_distributed: P workers of datafusion-distributed, every one on a
#: single CPU, the client is the coordinator (DFD_VARIANTS); datafusion_distributed_broadcast,
#: datafusion_distributed_broadcast_hosts: the same engine with the index sent to the tasks.
#: polars_bio_parquet, ballista_parquet,
#: sail_parquet and datafusion_distributed_parquet write the result to Parquet files
#: (PARQUET_VARIANTS).
VARIANTS = (
    "polars_bio", "ballista", "ballista_local", "ballista_right", "ballista_flight_py",
    "ballista_flight_rs", "sail", "sail_right", "sail_stream_py", "sail_flight_py",
    "polars_bio_parquet", "ballista_parquet", "sail_parquet",
    "datafusion_distributed", "datafusion_distributed_parquet", "datafusion_distributed_broadcast",
    "datafusion_distributed_broadcast_hosts",
)
#: The variants of the endpoint "write Parquet" (result mode parquet): every task of an engine -
#: and polars-bio through DataFusion - writes its part of the result to its own Parquet file in
#: the run's output directory (bench/parquet_out.py; genomics-interval-kernels `result_parquet`);
#: the clock stops when every file is closed, `sync` after it gives the time to the disk. As
#: `polars_bio`, `ballista` (index shared, overlap indexing the smaller input), `sail` and
#: `datafusion_distributed`.
PARQUET_VARIANTS = frozenset({
    "polars_bio_parquet", "ballista_parquet", "sail_parquet", "datafusion_distributed_parquet",
})
#: Environment of the Ballista variants (genomics-interval-kernels, src/distributed/dist_options.rs):
#: `ballista` - the index is built once and shared through a file, overlap indexes the smaller
#: input; `ballista_local` - every executor builds the index itself; `ballista_right` - overlap
#: always indexes df2, as polars-bio does.
VARIANT_ENV: dict[str, dict[str, str]] = {
    "ballista": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "ballista_local": {"BIO_INDEX_MODE": "local", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "ballista_right": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "right"},
    "ballista_flight_py": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "ballista_flight_rs": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "ballista_parquet": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
}
#: Environment of the datafusion-distributed variants (engines/datafusion-distributed-genomics; the
#: same variables, read by the same code): the index settings of `ballista`. In
#: `datafusion_distributed_broadcast` one task builds the index and sends its bytes to the probe
#: tasks; one of them on every host writes them to the index file - here one for all workers, usually on
#: the worker that built the index, so the bytes do not leave its memory. In
#: `datafusion_distributed_broadcast_hosts` every worker counts as a host of its own (DFD_OWN_HOSTS) and
#: receives a copy, all but one over the network. Merge has no index, so there both are
#: `datafusion_distributed`.
DFD_VARIANTS: dict[str, dict[str, str]] = {
    "datafusion_distributed": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "datafusion_distributed_parquet": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "datafusion_distributed_broadcast": {"BIO_INDEX_MODE": "broadcast", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    "datafusion_distributed_broadcast_hosts": {"BIO_INDEX_MODE": "broadcast", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
}
#: Variants whose workers get a host name each (`dfd_worker --host`).
DFD_OWN_HOSTS = frozenset({"datafusion_distributed_broadcast_hosts"})
#: Ballista variants that deliver every row of the result to the client (result mode stream of
#: engines/ballista-genomics: the tasks send their batches over Arrow Flight while they compute):
#: "python" - received in a Python process (bench/runners/ballista_flight_runner.py), as
#: polars-bio's runner receives its result; "rust" - received by bench_client's built-in
#: receiver. In a result mode A series their measured runs count the delivered rows and their
#: warm-up runs checksum them, on the receiver's side.
VARIANT_DELIVERY: dict[str, str] = {
    "ballista_flight_py": "python", "ballista_flight_rs": "rust", "sail_stream_py": "python",
    "sail_flight_py": "python",
}
#: The Sail variants and the indexed side of overlap their client chooses (engines/sail-genomics,
#: `build_query(overlap_side=...)`): `smaller` - the input with fewer rows by the Parquet
#: footers, as `ballista`; `right` - always df2, as polars-bio and `ballista_right`. The side is
#: an argument of the client runner, not an environment variable (VARIANT_ENV is Ballista's).
#: sail_stream_py: as sail, every row streamed to the Python runner (Spark Connect), the
#: counterpart of ballista_flight_py.
SAIL_VARIANTS: dict[str, str] = {
    "sail": "smaller", "sail_right": "right", "sail_stream_py": "smaller", "sail_flight_py": "smaller",
    "sail_parquet": "smaller",
}
#: How a delivering Sail variant brings the result to the runner: "spark_connect" - Sail's own
#: path (the tasks' batches through Sail's driver and Spark Connect; Sail 0.7.3 delivers about 2
#: million rows per second and buffers the result without flow control) - the reference of Sail
#: as a system; "flight" - the tasks send their batches over Arrow Flight straight to the runner's
#: receiver (the transport of genomics-interval-kernels, as ballista_flight_py), Sail gets one
#: summary row per task.
SAIL_TRANSPORT: dict[str, str] = {"sail_stream_py": "spark_connect", "sail_flight_py": "flight"}
#: Where the clock of a variant stops - the two endpoints of the benchmark:
#: "compute" - the result is computed and stays in the engine: every task returns its row count
#: (and in the warm-up its checksum), the client adds them up (result mode A); nothing of the
#: result reaches the client;
#: "deliver to Python" / "deliver to Rust" - every row of the result reaches a client process in
#: that language, where it is counted (checksummed in the warm-up) and released, not kept;
#: polars-bio computes in the client's own Python process: its result batches pass through Python
#: without a copy and are counted and released, so it is both endpoints at once;
#: "write Parquet" - every row of the result is written to Parquet files (PARQUET_VARIANTS); the
#: clock stops when the files are closed, the program keeps nothing of the result.
VARIANT_ENDPOINT: dict[str, str] = {
    "polars_bio": "compute, in-process Python",
    "ballista": "compute", "ballista_local": "compute", "ballista_right": "compute",
    "sail": "compute", "sail_right": "compute",
    "ballista_flight_py": "deliver to Python", "sail_stream_py": "deliver to Python",
    "sail_flight_py": "deliver to Python",
    "ballista_flight_rs": "deliver to Rust",
    "polars_bio_parquet": "write Parquet", "ballista_parquet": "write Parquet", "sail_parquet": "write Parquet",
    "datafusion_distributed": "compute", "datafusion_distributed_parquet": "write Parquet",
    "datafusion_distributed_broadcast": "compute", "datafusion_distributed_broadcast_hosts": "compute",
}
#: How the runners deliver the result: "a" (result mode A) - the reference and warm-up runs
#: report the row count and the checksum, the measured and control runs only the row count (the
#: result stays with the engine); "full" - every run delivers the whole result and its checksum,
#: as in the series before result mode A.
RESULT_MODES = ("a", "full")
#: Values of P of the default series; a P larger than the number of CPUs outside the system core
#: is skipped by the orchestrator with a stated reason (bench/cpus.py).
DEFAULT_PARALLELISM = (1, 2, 4, 8)
#: Defaults: control-run drift tolerance of 10%; the control task is overlap 7-0 (~1–2 s as a
#: polars-bio control run with 2 threads; the pair 1-2 took ~0.13 s and its noise exceeded the
#: threshold), executed 10 times at the start and at the end of a block.
#: explain: an extra EXPLAIN ANALYZE run of every scenario in Ballista blocks.
#: check_only: the series checks that the engines work, its times are not used: runs that are invalid only
#: because of the machine (swap, control runs) do not fail it (bench/validity.py, caused_by_machine).
#: settle_s: pause before every run, in seconds (0 = none; the reason is in orchestrator.measure).
#: result_mode: "a" (see RESULT_MODES).
#: output_dir: where the write Parquet variants write their result files, one subdirectory per
#: run, removed after it - outside the repository and not on a tmpfs (/dev/shm is memory).
DEFAULTS = {
    "repeats": 5, "warmup": 1, "timeout_s": 1200, "control_tolerance": 0.10,
    "control": {"op": "overlap", "pair": "7-0"}, "control_repeats": 10, "explain": False,
    "check_only": False,
    "expected_invalid": [], "settle_s": 0.0, "parallelism": list(DEFAULT_PARALLELISM),
    "result_mode": "a", "skip": [], "output_dir": "~/bench_output",
}
_REQUIRED = ("series", "scenarios", "variants", "seed")
#: Keys that were renamed — an error naming the new key instead of a generic "unknown keys".
_RENAMED = {"nodes": "parallelism"}
_KEYS = set(_REQUIRED) | set(DEFAULTS)
_SCENARIO_KEYS = {"op", "pair", "dataset"}
_SERIES_NAME = re.compile(r"[a-z0-9][a-z0-9_-]*")
_PAIR = re.compile(r"[0-8]-[0-8]")


class ConfigError(ValueError):
    """Series configuration error — raised before the first measurement."""


@dataclass(frozen=True)
class Scenario:
    op: str
    #: A pair "a-b" or a dataset "a" (identifiers as in polars-bio-bench).
    data: str

    @property
    def id(self) -> str:
        return f"{self.op}/{self.data}"


@dataclass(frozen=True)
class Block:
    variant: str
    parallelism: int

    @property
    def label(self) -> str:
        return f"{self.variant} P={self.parallelism}"


@dataclass(frozen=True)
class ExpectedInvalid:
    """An expected invalid run: a series containing such a run still counts as passed (e.g. a
    smoke series with a documented engine limitation)."""

    scenario: str
    variant: str
    #: P of the block; None — any.
    parallelism: int | None = None
    #: Beginning of the invalidity reason; None — any.
    reason: str | None = None

    def matches(self, row: dict) -> bool:
        return (
            row["scenario_id"] == self.scenario
            and row["variant"] == self.variant
            and (self.parallelism is None or row["parallelism"] == self.parallelism)
            and (self.reason is None or (row["invalid_reason"] or "").startswith(self.reason))
        )


@dataclass(frozen=True)
class Skip:
    """Cells of the matrix that are not run: a variant's scenarios (all of an operation, or one
    scenario) at every P or at one P. Each skipped cell gets one result row with the reason."""

    variant: str
    reason: str
    op: str | None = None
    scenario: str | None = None
    #: P of the block; None - any.
    parallelism: int | None = None

    def matches(self, scenario: Scenario, block: Block) -> bool:
        return (
            block.variant == self.variant
            and (self.parallelism is None or block.parallelism == self.parallelism)
            and (scenario.op == self.op if self.op is not None else scenario.id == self.scenario)
        )


@dataclass(frozen=True)
class SeriesConfig:
    series: str
    scenarios: tuple[Scenario, ...]
    variants: tuple[str, ...]
    parallelism: tuple[int, ...]
    repeats: int
    warmup: int
    timeout_s: float
    settle_s: float
    seed: int
    control_tolerance: float
    control: Scenario
    control_repeats: int
    explain: bool
    expected_invalid: tuple[ExpectedInvalid, ...]
    result_mode: str = "a"
    skip: tuple[Skip, ...] = ()
    output_dir: Path = Path("~/bench_output").expanduser()
    check_only: bool = False

    def skip_reason(self, scenario: Scenario, block: Block) -> str | None:
        """The reason the cell (scenario, block) is not run, or None."""
        return next((s.reason for s in self.skip if s.matches(scenario, block)), None)

    def run_mode(self, *, validating: bool) -> str:
        """The runner's --result-mode for a run: validating runs (reference, warm-up) check the
        checksum, measured and control runs count rows; a "full" series always delivers the
        whole result."""
        if self.result_mode == "full":
            return "full"
        return "checksum" if validating else "count"


def _int(raw: dict, key: str, minimum: int) -> int:
    value = raw[key]
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ConfigError(f"{key}: expected an integer ≥ {minimum}, got {value!r}")
    return value


def _positive(raw: dict, key: str) -> float:
    value = raw[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise ConfigError(f"{key}: expected a number > 0, got {value!r}")
    return float(value)


def _non_negative(raw: dict, key: str) -> float:
    value = raw[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ConfigError(f"{key}: expected a number ≥ 0, got {value!r}")
    return float(value)


def _renamed(raw: dict, where: str) -> None:
    for old, new in _RENAMED.items():
        if old in raw:
            raise ConfigError(f"{where}{old}: renamed to {new}")


def _is_parallelism(value) -> bool:
    return not isinstance(value, bool) and isinstance(value, int) and value >= 1


def _list(raw: dict, key: str) -> list:
    value = raw[key]
    if not isinstance(value, list) or not value:
        raise ConfigError(f"{key}: expected a non-empty list, got {value!r}")
    if len({repr(v) for v in value}) != len(value):
        raise ConfigError(f"{key}: repeated items in {value!r}")
    return value


def _scenario(item, where: str) -> Scenario:
    if not isinstance(item, dict):
        raise ConfigError(f"{where}: expected a mapping, got {item!r}")
    if "algorithm" in item:
        raise ConfigError(f"{where}: the algorithm parameter is not supported yet")
    unknown = set(item) - _SCENARIO_KEYS
    if unknown:
        raise ConfigError(f"{where}: unknown keys {sorted(unknown)}")
    op = item.get("op")
    if op not in OPS:
        raise ConfigError(f"{where}: unknown operation {op!r}; allowed: {', '.join(OPS)}")
    if op in UNARY_OPS:
        if "pair" in item or "dataset" not in item:
            raise ConfigError(f"{where}: {op} works on a single dataset - give dataset, not pair")
        dataset = item["dataset"]
        if isinstance(dataset, bool) or not isinstance(dataset, int) or not 0 <= dataset <= 8:
            raise ConfigError(f"{where}: dataset must be a number 0–8, got {dataset!r}")
        return Scenario(op, str(dataset))
    if "dataset" in item or "pair" not in item:
        raise ConfigError(
            f'{where}: {op} works on a pair of datasets - give pair (e.g. "1-2"), not dataset'
        )
    pair = item["pair"]
    if not isinstance(pair, str) or not _PAIR.fullmatch(pair):
        raise ConfigError(f'{where}: pair must look like "a-b", a, b ∈ 0–8, got {pair!r}')
    return Scenario(op, pair)


_EXPECTED_KEYS = {"scenario", "variant", "parallelism", "reason"}
_SKIP_KEYS = {"variant", "op", "scenario", "parallelism", "reason"}


def _expected_invalid(raw_list, scenario_ids: set[str]) -> tuple[ExpectedInvalid, ...]:
    if not isinstance(raw_list, list):
        raise ConfigError(f"expected_invalid: expected a list, got {raw_list!r}")
    out = []
    for i, item in enumerate(raw_list):
        where = f"expected_invalid[{i}]"
        if not isinstance(item, dict):
            raise ConfigError(f"{where}: expected a mapping, got {item!r}")
        _renamed(item, f"{where}: ")
        unknown = set(item) - _EXPECTED_KEYS
        if unknown:
            raise ConfigError(f"{where}: unknown keys {sorted(unknown)}")
        missing = [k for k in ("scenario", "variant") if k not in item]
        if missing:
            raise ConfigError(f"{where}: missing keys {missing}")
        if item["scenario"] not in scenario_ids:
            raise ConfigError(f"{where}: {item['scenario']!r} is not a scenario of this series")
        if item["variant"] not in VARIANTS:
            raise ConfigError(f"{where}: unknown variant {item['variant']!r}")
        parallelism = item.get("parallelism")
        if parallelism is not None and not _is_parallelism(parallelism):
            raise ConfigError(f"{where}: parallelism must be an integer ≥ 1, got {parallelism!r}")
        reason = item.get("reason")
        if reason is not None and not isinstance(reason, str):
            raise ConfigError(f"{where}: reason must be text, got {reason!r}")
        out.append(ExpectedInvalid(item["scenario"], item["variant"], parallelism, reason))
    return tuple(out)


def _skip(raw_list, scenarios: tuple[Scenario, ...]) -> tuple[Skip, ...]:
    if not isinstance(raw_list, list):
        raise ConfigError(f"skip: expected a list, got {raw_list!r}")
    ops, ids = {s.op for s in scenarios}, {s.id for s in scenarios}
    out = []
    for i, item in enumerate(raw_list):
        where = f"skip[{i}]"
        if not isinstance(item, dict):
            raise ConfigError(f"{where}: expected a mapping, got {item!r}")
        unknown = set(item) - _SKIP_KEYS
        if unknown:
            raise ConfigError(f"{where}: unknown keys {sorted(unknown)}")
        if item.get("variant") not in VARIANTS:
            raise ConfigError(f"{where}: unknown variant {item.get('variant')!r}")
        reason = item.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ConfigError(f"{where}: a reason (text) is required")
        if ("op" in item) == ("scenario" in item):
            raise ConfigError(f"{where}: give either op or scenario")
        if "op" in item and item["op"] not in ops:
            raise ConfigError(f"{where}: {item['op']!r} is not an operation of this series")
        if "scenario" in item and item["scenario"] not in ids:
            raise ConfigError(f"{where}: {item['scenario']!r} is not a scenario of this series")
        parallelism = item.get("parallelism")
        if parallelism is not None and not _is_parallelism(parallelism):
            raise ConfigError(f"{where}: parallelism must be an integer ≥ 1, got {parallelism!r}")
        out.append(Skip(item["variant"], reason, item.get("op"), item.get("scenario"), parallelism))
    return tuple(out)


def parse(raw) -> SeriesConfig:
    """YAML mapping → SeriesConfig; every error → ConfigError with the location and the reason."""
    if not isinstance(raw, dict):
        raise ConfigError("configuration: expected a mapping at the top level")
    _renamed(raw, "")
    unknown = set(raw) - _KEYS
    if unknown:
        raise ConfigError(f"unknown keys: {sorted(unknown)}")
    missing = [k for k in _REQUIRED if k not in raw]
    if missing:
        raise ConfigError(f"missing required keys: {missing}")
    raw = {**DEFAULTS, **raw}
    series = raw["series"]
    if not isinstance(series, str) or not _SERIES_NAME.fullmatch(series):
        raise ConfigError(f"series: a name of lowercase letters, digits, - and _, got {series!r}")
    scenarios = tuple(_scenario(item, f"scenarios[{i}]") for i, item in enumerate(_list(raw, "scenarios")))
    ids = [s.id for s in scenarios]
    duplicated = sorted({i for i in ids if ids.count(i) > 1})
    if duplicated:
        raise ConfigError(f"scenarios: repeated scenario {', '.join(duplicated)}")
    variants = tuple(_list(raw, "variants"))
    unknown_variants = [v for v in variants if v not in VARIANTS]
    if unknown_variants:
        raise ConfigError(f"variants: unknown {unknown_variants}; allowed: {', '.join(VARIANTS)}")
    parallelism = _list(raw, "parallelism")
    if not all(_is_parallelism(p) for p in parallelism):
        raise ConfigError(f"parallelism: expected integers ≥ 1, got {parallelism!r}")
    seed = raw["seed"]
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ConfigError(f"seed: expected an integer, got {seed!r}")
    explain = raw["explain"]
    if not isinstance(explain, bool):
        raise ConfigError(f"explain: expected true or false, got {explain!r}")
    check_only = raw["check_only"]
    if not isinstance(check_only, bool):
        raise ConfigError(f"check_only: expected true or false, got {check_only!r}")
    control = _scenario(raw["control"], "control")
    expected_invalid = _expected_invalid(raw["expected_invalid"], {*ids, control.id})
    result_mode = raw["result_mode"]
    if isinstance(result_mode, bool) or result_mode not in RESULT_MODES:
        raise ConfigError(f"result_mode: expected a or full, got {result_mode!r}")
    flight = [v for v in variants if v in VARIANT_DELIVERY]
    if result_mode == "full" and flight:
        raise ConfigError(
            f"variants {flight} deliver the result in mode stream, counted or checksummed by the "
            "receiver: they need result_mode a"
        )
    parquet = [v for v in variants if v in PARQUET_VARIANTS]
    if result_mode == "full" and parquet:
        raise ConfigError(
            f"variants {parquet} write the result to Parquet files and count its rows (checked "
            "against the files' footers): they need result_mode a"
        )
    if result_mode == "a" and raw["warmup"] == 0:
        raise ConfigError(
            "result_mode a needs warmup >= 1: the warm-up runs validate the checksum, the measured runs count rows"
        )
    return SeriesConfig(
        series=series,
        scenarios=scenarios,
        variants=variants,
        parallelism=tuple(sorted(parallelism)),
        repeats=_int(raw, "repeats", 1),
        warmup=_int(raw, "warmup", 0),
        timeout_s=_positive(raw, "timeout_s"),
        settle_s=_non_negative(raw, "settle_s"),
        seed=seed,
        control_tolerance=_positive(raw, "control_tolerance"),
        control=control,
        control_repeats=_int(raw, "control_repeats", 1),
        explain=explain,
        expected_invalid=expected_invalid,
        result_mode=result_mode,
        skip=_skip(raw["skip"], scenarios),
        output_dir=_output_dir(raw["output_dir"]),
        check_only=check_only,
    )


def _output_dir(value) -> Path:
    """`output_dir`: absolute (`~` expanded, relative to the working directory), outside the
    repository (the result files are gigabytes) and not on /dev/shm (a tmpfs is memory)."""
    if not isinstance(value, str) or not value:
        raise ConfigError(f"output_dir: expected a path, got {value!r}")
    path = Path(os.path.abspath(Path(value).expanduser()))
    if path.is_relative_to(REPO):
        raise ConfigError(f"output_dir: {path} is inside the repository")
    if path.is_relative_to(Path("/dev/shm")):
        raise ConfigError(f"output_dir: {path} is on /dev/shm (memory)")
    return path


def load(path: Path) -> SeriesConfig:
    try:
        raw = yaml.safe_load(Path(path).read_text())
    except yaml.YAMLError as e:
        raise ConfigError(f"{path}: invalid YAML: {e}") from e
    return parse(raw)


def blocks(cfg: SeriesConfig) -> list[Block]:
    """Blocks: every variant of the series for every P — variants in the fixed VARIANTS order, P
    ascending. Blocks with a P larger than the machine's CPU layout stay in the list; the
    orchestrator skips them."""
    return [Block(v, p) for v in VARIANTS if v in cfg.variants for p in cfg.parallelism]


def round_order(cfg: SeriesConfig, block: Block, label: str) -> list[Scenario]:
    """Order of the scenarios of a block (`label` "scenarios"; earlier series: of a round): random
    but reproducible from the series seed — the same for the same block and label, independent of
    the rest of the series (a repeated block gets the same order)."""
    rng = random.Random(f"{cfg.seed}/{block.variant}/{block.parallelism}/{label}")
    return rng.sample(list(cfg.scenarios), len(cfg.scenarios))


def check_data(cfg: SeriesConfig, root: Path) -> None:
    """Every dataset of the series — and of the control task — must have part-*.parquet files."""
    missing: set[str] = set()
    for scenario in (*cfg.scenarios, cfg.control):
        for path in resolve(scenario.data, root):
            if path is not None and not any(path.glob("part-*.parquet")):
                missing.add(str(path))
    if missing:
        raise ConfigError(
            "missing data (uv run python -m bench.data.download): " + ", ".join(sorted(missing))
        )
