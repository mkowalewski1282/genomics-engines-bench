"""The orchestrator on real engines and a test dataset in the databio-8p layout (pair 1-2,
dataset 1): all variants, P = 1 and 2, one run each, result mode A (the default: the reference
validates the checksum, measured and control runs report rows only); block CPUs from this
machine's layout (bench/cpus.py).

Reference result: polars-bio on 1 partition. With polars-bio 0.36 all runs are expected to be
valid, including polars-bio on multiple partitions, which in 0.28 computed merge and subtract
separately in each partition (bug #372, fixed in 0.29.0).

Requires the binaries of Ballista (ballista_node, bench_client) and datafusion-distributed
(dfd_worker, dfd_bench_client), debug. Swap is excluded from the criteria
(pswpout and pswpin replaced by a constant): its detection is covered by unit tests, and here an
accidental swap by another application must not cause false failures."""

from __future__ import annotations

import functools
import json
import os

import polars as pl
import pytest
import yaml

from bench import metrics, preflight
from bench import orchestrator as orch
from bench.config import DFD_OWN_HOSTS, DFD_VARIANTS, PARQUET_VARIANTS, VARIANTS, parse
from bench.cpus import control_cpus, cpus_for, read_layout, uses_smt
from bench.data.datasets import DATASETS
from bench.engines import CONTROL_VARIANT, REFERENCE_VARIANT
from bench.ops import OPS, UNARY_OPS
from tests.parquet_fixture import FIXTURE_A, FIXTURE_B, write_parts

SCENARIOS = [{"op": op, "dataset": 1} if op in UNARY_OPS else {"op": op, "pair": "1-2"} for op in OPS]


@pytest.fixture(scope="module")
def data_root(tmp_path_factory):
    root = tmp_path_factory.mktemp("data")
    write_parts(FIXTURE_A, root / "databio-8p" / DATASETS[1])
    write_parts(FIXTURE_B, root / "databio-8p" / DATASETS[2])
    return root


@pytest.fixture(scope="module")
def series(data_root, tmp_path_factory):
    cfg = parse({
        "series": "integration", "scenarios": SCENARIOS, "variants": list(VARIANTS),
        "parallelism": [1, 2], "repeats": 1, "warmup": 1, "seed": 1, "control_tolerance": 100.0,
        "control": {"op": "overlap", "pair": "1-2"}, "control_repeats": 1,
        "output_dir": str(tmp_path_factory.mktemp("output")),
    })
    summary = orch.run_series(
        cfg, data_root=data_root, results_dir=tmp_path_factory.mktemp("results"),
        profile="debug", probe=orch.Probe(pswpout=lambda: 0, pswpin=lambda: 0),
    )
    return summary, pl.read_parquet(summary.parquet)


@pytest.mark.parallelism(2)
def test_every_planned_run_is_recorded(series):
    summary, df = series
    # reference: 5 scenarios (the overlap/1-2 control is among them); blocks: every variant
    # (polars-bio, the Ballista and Sail variants, the write Parquet variants) at P = 1 and 2, each
    # with 2 control runs, a warm-up of the 5 scenarios (validating the checksum) and 5 measured runs
    assert df.height == 5 + 2 * len(VARIANTS) * (2 + 5 + 5)
    assert summary.rows == df.height and not summary.failures


@pytest.mark.parallelism(2)
def test_every_run_is_valid(series):
    _, df = series
    bad = df.filter(~pl.col("valid")).select("variant", "parallelism", "op", "invalid_reason")
    assert bad.is_empty(), bad.to_dicts()


@pytest.mark.parallelism(2)
def test_rows_record_parallelism_cpus_and_smt(series):
    """Columns in runs.parquet: the block's P, the engine CPUs from this machine's layout and the SMT flag."""
    _, df = series
    layout = read_layout()
    assert set(zip(df["variant"], df["parallelism"])) == {
        (REFERENCE_VARIANT, 1), (CONTROL_VARIANT, 2), ("polars_bio", 1), ("polars_bio", 2),
        ("ballista", 1), ("ballista", 2), ("ballista_local", 1), ("ballista_local", 2),
        ("ballista_right", 1), ("ballista_right", 2), ("ballista_flight_py", 1),
        ("ballista_flight_py", 2), ("ballista_flight_rs", 1), ("ballista_flight_rs", 2),
        ("sail", 1), ("sail", 2), ("sail_right", 1), ("sail_right", 2),
        ("sail_stream_py", 1), ("sail_stream_py", 2), ("sail_flight_py", 1), ("sail_flight_py", 2),
        ("polars_bio_parquet", 1), ("polars_bio_parquet", 2), ("ballista_parquet", 1), ("ballista_parquet", 2),
        ("sail_parquet", 1), ("sail_parquet", 2),
        ("datafusion_distributed", 1), ("datafusion_distributed", 2),
        ("datafusion_distributed_parquet", 1), ("datafusion_distributed_parquet", 2),
        ("datafusion_distributed_broadcast", 1), ("datafusion_distributed_broadcast", 2),
        ("datafusion_distributed_broadcast_hosts", 1), ("datafusion_distributed_broadcast_hosts", 2),
    }
    for row in df.iter_rows(named=True):
        if row["variant"] == CONTROL_VARIANT:
            expected = control_cpus(layout)
        else:
            expected = cpus_for(layout, row["parallelism"])
        assert json.loads(row["cpus"]) == list(expected), row
        assert row["smt"] is uses_smt(layout, expected), row


@pytest.mark.parallelism(2)
def test_partitions_follow_variant_and_parallelism(series):
    """Partitions = P; Ballista at least 2 (the binaries reject BIO_TARGET_PARTITIONS < 2)."""
    _, df = series
    partitions = {
        key: {json.loads(e)["target_partitions"] for e in group["extra"]}
        for key, group in df.filter(~pl.col("variant").str.starts_with("sail")).group_by(["variant", "parallelism"])
    }
    assert partitions == {
        (REFERENCE_VARIANT, 1): {1}, (CONTROL_VARIANT, 2): {2}, ("polars_bio", 1): {1},
        ("polars_bio", 2): {2}, ("ballista", 1): {2}, ("ballista", 2): {2},
        ("ballista_local", 1): {2}, ("ballista_local", 2): {2},
        ("ballista_right", 1): {2}, ("ballista_right", 2): {2},
        ("ballista_flight_py", 1): {2}, ("ballista_flight_py", 2): {2},
        ("ballista_flight_rs", 1): {2}, ("ballista_flight_rs", 2): {2},
        ("polars_bio_parquet", 1): {1}, ("polars_bio_parquet", 2): {2},
        ("ballista_parquet", 1): {2}, ("ballista_parquet", 2): {2},
        ("datafusion_distributed", 1): {2}, ("datafusion_distributed", 2): {2},
        ("datafusion_distributed_parquet", 1): {2}, ("datafusion_distributed_parquet", 2): {2},
        ("datafusion_distributed_broadcast", 1): {2}, ("datafusion_distributed_broadcast", 2): {2},
        ("datafusion_distributed_broadcast_hosts", 1): {2}, ("datafusion_distributed_broadcast_hosts", 2): {2},
    }


@pytest.mark.parallelism(2)
def test_every_runner_reports_checksum_time_and_first_batch(series):
    """The checksum cost depends on the engine (Python or Rust); every runner reports it
    separately from t_total_s - in result mode A it is 0 (the checksum, if any, is computed
    inside the timing); the phase up to the first batch fits within t_total_s."""
    _, df = series
    assert all(json.loads(e)["checksum_s"] >= 0 for e in df["extra"])
    first = [json.loads(p)["first_batch_s"] for p in df["phases"]]
    assert all(0 <= f <= t for f, t in zip(first, df["t_total_s"]))


@pytest.mark.parallelism(2)
def test_memory_is_measured_per_process(series):
    _, df = series

    def processes(variant: str, p: int) -> set[frozenset]:
        rows = df.filter((pl.col("variant") == variant) & (pl.col("parallelism") == p) & ~pl.col("is_control"))
        return {frozenset(json.loads(r)) for r in rows["peak_rss"]}

    assert processes("ballista", 2) == {frozenset({"runner", "scheduler", "executor_1", "executor_2"})}
    assert processes("sail", 1) == {frozenset({"runner", "sail_server"})}
    assert processes("polars_bio", 2) == {frozenset({"runner"})}
    assert (df["peak_rss_sum"] > 10 * 2**20).all()


@pytest.mark.parallelism(2)
def test_ballista_shuffle_volume_is_measured(series):
    """The stage files of every Ballista run are measured. Subtract's only stage writes one result
    row per task (mode A); merge also exchanges its partial results, so it writes more."""
    _, df = series
    is_ballista = pl.col("variant").str.starts_with("ballista")
    ballista = df.filter(is_ballista & ~pl.col("is_reference") & ~pl.col("is_control"))
    assert (ballista["shuffle_bytes"] > 0).all()
    for (variant, p), cell in ballista.group_by(["variant", "parallelism"]):
        merge = cell.filter(pl.col("op") == "merge")["shuffle_bytes"]
        subtract = cell.filter(pl.col("op") == "subtract")["shuffle_bytes"]
        if len(merge) and len(subtract):
            assert merge.min() > subtract.max(), (variant, p, merge.to_list(), subtract.to_list())
    assert df.filter(~is_ballista)["shuffle_bytes"].is_null().all()


@pytest.mark.parallelism(1)
def test_main_resolves_relative_data_root(data_root, tmp_path, monkeypatch):
    """Python runners run in the repository directory, and Ballista ones in the Ballista project
    directory (engines.BALLISTA_DIR); a relative data path must be converted to an absolute one
    before the series starts."""
    monkeypatch.chdir(data_root.parent)
    monkeypatch.setattr(preflight, "check_cpus", lambda *args, **kwargs: [])
    monkeypatch.setattr(orch, "Probe", functools.partial(orch.Probe, pswpout=lambda: 0, pswpin=lambda: 0))
    monkeypatch.setattr(metrics, "swap_used", lambda: 0)
    cfg = tmp_path / "series.yaml"
    cfg.write_text(yaml.safe_dump({
        "series": "paths", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "variants": ["polars_bio"], "parallelism": [1], "repeats": 1, "warmup": 0, "seed": 1,
        "control_tolerance": 100.0, "result_mode": "full",
        "control": {"op": "overlap", "pair": "1-2"}, "control_repeats": 1,
    }))
    affinity = os.sched_getaffinity(0)
    try:
        code = orch.main([str(cfg), "--data-root", data_root.name, "--results-dir", str(tmp_path / "results")])
    finally:
        os.sched_setaffinity(0, affinity)
    assert code == 0


@pytest.mark.parallelism(2)
def test_sail_reports_workers_tasks_and_side(series):
    """Every Sail session has P workers (Sail 0.7.3, 1 slot per worker); in result mode A every
    task returns one row; sail_right indexes df2 in overlap."""
    _, df = series
    sail = df.filter(pl.col("variant").str.starts_with("sail") & ~pl.col("is_control"))
    assert set(sail["variant"]) == {"sail", "sail_right", "sail_stream_py", "sail_flight_py", "sail_parquet"}
    for row in sail.iter_rows(named=True):
        extra = json.loads(row["extra"])
        assert extra["sail_workers"] == row["parallelism"], row
        assert extra["overlap_side"] == ("right" if row["variant"] == "sail_right" else "smaller")
        if row["variant"] != "sail_stream_py":
            # One row per task; merge returns one row, from its final task.
            assert 1 <= extra["tasks"] <= row["parallelism"], row


@pytest.mark.parallelism(2)
def test_ballista_index_build_is_measured(series):
    """Ballista builds an index in every run of overlap, nearest and coverage (a new query) and
    logs its build time (`extra.index_build_s`). No table travels in a task plan any more, so
    nothing measures a broadcast (`broadcast_bytes` stays null)."""
    _, df = series
    is_ballista = pl.col("variant").str.starts_with("ballista")
    ballista = df.filter(is_ballista & ~pl.col("is_reference") & ~pl.col("is_control"))
    indexed = ballista.filter(pl.col("op").is_in(["overlap", "nearest", "coverage"]))
    assert all(json.loads(e)["index_build_s"] >= 0 for e in indexed["extra"])
    assert df["broadcast_bytes"].is_null().all()


@pytest.mark.parallelism(2)
def test_result_mode_a_keeps_the_result_with_the_engine(series):
    """The reference carries the checksum; the measured and control runs of the engines with
    result mode A carry only the row count; the flight variants deliver every row to their
    receiver, which counts them (stream-count) or, in the warm-up, checksums them."""
    _, df = series
    assert df.filter(pl.col("is_reference"))["checksum"].is_not_null().all()
    engines = df.filter(~pl.col("is_reference"))
    assert engines.filter(pl.col("is_warmup"))["checksum"].is_not_null().all()
    measured = engines.filter(~pl.col("is_warmup"))
    assert measured["checksum"].is_null().all()
    modes = {
        (variant, json.loads(e)["result_mode"]) for variant, e in zip(measured["variant"], measured["extra"])
    }
    stream = {"ballista_flight_py", "ballista_flight_rs", "sail_stream_py", "sail_flight_py"}
    assert {mode for variant, mode in modes if variant in stream} == {"stream-count"}
    # The write Parquet variants write in every run; their warm-up checksum is read from the files.
    assert {mode for variant, mode in modes if variant in PARQUET_VARIANTS} == {"parquet"}
    assert {mode for variant, mode in modes if variant not in stream | PARQUET_VARIANTS} == {"count"}
    receivers = {
        (variant, json.loads(e)["receiver"]) for variant, e in zip(measured["variant"], measured["extra"])
        if variant in stream
    }
    assert receivers == {
        ("ballista_flight_py", "python"), ("ballista_flight_rs", "rust"), ("sail_stream_py", "python"),
        ("sail_flight_py", "python"),
    }
    # Sail's own path (its driver and Spark Connect) against the kernels' Flight transport.
    transports = {
        (variant, json.loads(e)["transport"]) for variant, e in zip(measured["variant"], measured["extra"])
        if variant.startswith("sail_") and variant in stream
    }
    assert transports == {("sail_stream_py", "spark_connect"), ("sail_flight_py", "flight")}


def test_datafusion_distributed_workers_are_measured(series):
    """The memory of every worker and of the client, the index build time from the workers' logs; no
    shuffle files (what the tasks exchange stays in memory)."""
    _, df = series
    rows = df.filter(pl.col("variant").str.starts_with("datafusion_distributed") & ~pl.col("is_control"))
    assert set(rows["variant"]) == set(DFD_VARIANTS)
    for row in rows.iter_rows(named=True):
        workers = {f"worker_{k}" for k in range(1, row["parallelism"] + 1)}
        assert set(json.loads(row["peak_rss"])) == {"runner", *workers}, row
        assert row["shuffle_bytes"] is None
        extra = json.loads(row["extra"])
        assert ("index_build_s" in extra) == (row["op"] != "merge"), row
        if row["variant"] in DFD_OWN_HOSTS and row["op"] != "merge":
            assert extra["index_network_copies"] == row["parallelism"] - 1, row
