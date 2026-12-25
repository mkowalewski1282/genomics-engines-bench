"""Series configuration (P semantics): validation before the first measurement, expansion
into blocks (variant × P) and a reproducible scenario order."""

from __future__ import annotations

from pathlib import Path

import pytest

from bench.config import (
    DEFAULT_PARALLELISM, SAIL_TRANSPORT, SAIL_VARIANTS, VARIANT_DELIVERY, VARIANT_ENDPOINT, VARIANT_ENV, VARIANTS, Block, ConfigError, Scenario, blocks,
    check_data, load, parse, round_order,
)
from bench.data.datasets import DATASETS
from bench.ops import OPS

REPO = Path(__file__).resolve().parents[2]
_DELETE = object()
FIVE = [
    {"op": "overlap", "pair": "1-2"},
    {"op": "nearest", "pair": "1-2"},
    {"op": "coverage", "pair": "1-2"},
    {"op": "merge", "dataset": 1},
    {"op": "subtract", "pair": "1-2"},
]


def raw(**overrides) -> dict:
    base = {
        "series": "test",
        "scenarios": [{"op": "overlap", "pair": "1-2"}, {"op": "merge", "dataset": 1}],
        "variants": ["polars_bio", "ballista"],
        "parallelism": [4, 1],
        "seed": 7,
    }
    for key, value in overrides.items():
        if value is _DELETE:
            base.pop(key)
        else:
            base[key] = value
    return base


def test_minimal_config_gets_default_values():
    cfg = parse(raw())
    assert cfg.scenarios == (Scenario("overlap", "1-2"), Scenario("merge", "1"))
    assert [s.id for s in cfg.scenarios] == ["overlap/1-2", "merge/1"]
    assert (cfg.repeats, cfg.warmup, cfg.timeout_s, cfg.control_tolerance) == (5, 1, 1200.0, 0.10)
    assert (cfg.parallelism, cfg.seed) == ((1, 4), 7)
    # Control run: overlap 7-0, 10 runs at each end of the block.
    assert (cfg.control, cfg.control_repeats) == (Scenario("overlap", "7-0"), 10)
    assert cfg.explain is False
    assert cfg.settle_s == 0.0
    assert cfg.expected_invalid == ()
    assert cfg.result_mode == "a"


def test_smoke_config_is_the_full_matrix_on_pair_1_2():
    cfg = load(REPO / "bench" / "conf" / "smoke.yaml")
    assert cfg.series == "smoke" and (cfg.repeats, cfg.warmup) == (1, 0)
    assert {s.id for s in cfg.scenarios} == {
        "overlap/1-2", "nearest/1-2", "coverage/1-2", "merge/1", "subtract/1-2",
    }
    assert cfg.variants == ("polars_bio", "ballista", "sail") and cfg.parallelism == (1, 2)
    assert len(blocks(cfg)) == 6
    assert cfg.explain is True
    assert cfg.settle_s == 3.0


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"extra_key": 1}, "unknown keys"),
        ({"seed": _DELETE}, "missing required keys"),
        ({"seed": "x"}, "seed"),
        ({"seed": True}, "seed"),
        ({"series": "Smoke!"}, "series"),
        ({"scenarios": []}, "scenarios: expected a non-empty list"),
        ({"scenarios": ["overlap"]}, "expected a mapping"),
        ({"scenarios": [{"op": "overlap", "pair": "1-2", "algorithm": "Lapper"}]}, "algorithm parameter is not supported"),
        ({"scenarios": [{"op": "overlap", "pair": "1-2", "x": 1}]}, "unknown keys"),
        ({"scenarios": [{"op": "join", "pair": "1-2"}]}, "unknown operation"),
        ({"scenarios": [{"op": "merge", "pair": "1-2"}]}, "single dataset"),
        ({"scenarios": [{"op": "overlap", "dataset": 1}]}, "pair of datasets"),
        ({"scenarios": [{"op": "overlap", "pair": "1-9"}]}, "pair"),
        ({"scenarios": [{"op": "overlap", "pair": 12}]}, "pair"),
        ({"scenarios": [{"op": "merge", "dataset": 9}]}, "dataset"),
        ({"scenarios": [{"op": "merge", "dataset": True}]}, "dataset"),
        (
            {"scenarios": [{"op": "merge", "dataset": 1}, {"dataset": 1, "op": "merge"}]},
            "repeated scenario",
        ),
        ({"variants": ["spark"]}, "variants: unknown"),
        ({"variants": "ballista"}, "variants: expected a non-empty list"),
        ({"parallelism": [0]}, "parallelism"),
        ({"parallelism": [True]}, "parallelism"),
        ({"parallelism": [1.0]}, "parallelism"),
        ({"parallelism": ["2"]}, "parallelism"),
        ({"parallelism": []}, "parallelism: expected a non-empty list"),
        ({"parallelism": 2}, "parallelism: expected a non-empty list"),
        ({"parallelism": [1, 1]}, "repeated items"),
        ({"repeats": 0}, "repeats"),
        ({"warmup": -1}, "warmup"),
        ({"timeout_s": 0}, "timeout_s"),
        ({"control_tolerance": "10%"}, "control_tolerance"),
        ({"control": "overlap"}, "control: expected a mapping"),
        ({"control": {"op": "merge", "pair": "1-2"}}, "control: merge works on a single dataset"),
        ({"control": {"op": "overlap", "pair": "1-9"}}, "control: pair"),
        ({"control_repeats": 0}, "control_repeats"),
        ({"control_repeats": True}, "control_repeats"),
        ({"explain": "yes"}, "explain: expected true or false"),
        ({"result_mode": "count"}, "result_mode: expected a or full"),
        ({"result_mode": "a", "warmup": 0}, "result_mode a needs warmup"),
        ({"result_mode": True}, "result_mode: expected a or full"),
        ({"expected_invalid": "all"}, "expected_invalid: expected a list"),
        ({"expected_invalid": [{"scenario": "overlap/1-2"}]}, r"expected_invalid\[0\]: missing keys"),
        ({"expected_invalid": [{"scenario": "nearest/1-2", "variant": "sail"}]}, "not a scenario of this series"),
        ({"expected_invalid": [{"scenario": "merge/1", "variant": "spark"}]}, "unknown variant"),
        ({"expected_invalid": [{"scenario": "merge/1", "variant": "sail", "x": 1}]}, "unknown keys"),
        ({"expected_invalid": [{"scenario": "merge/1", "variant": "sail", "parallelism": 0}]}, "parallelism"),
        ({"expected_invalid": [{"scenario": "merge/1", "variant": "sail", "parallelism": True}]}, "parallelism"),
        (
            {"expected_invalid": [{"scenario": "merge/1", "variant": "sail", "nodes": 2}]},
            r"expected_invalid\[0\]: nodes: renamed to parallelism",
        ),
    ],
)
def test_invalid_config_is_rejected_before_any_run(overrides, message):
    with pytest.raises(ConfigError, match=message):
        parse(raw(**overrides))


def test_parallelism_defaults_to_1_2_4_8():
    cfg = parse(raw(parallelism=_DELETE))
    assert cfg.parallelism == (1, 2, 4, 8) == DEFAULT_PARALLELISM


def test_nodes_key_reports_rename():
    with pytest.raises(ConfigError, match="nodes: renamed to parallelism"):
        parse(raw(nodes=[1, 2]))


def test_blocks_are_variants_times_parallelism():
    """Every variant for every P; variant order fixed (VARIANTS), P ascending."""
    cfg = parse(raw(variants=["sail", "polars_bio", "ballista"], parallelism=_DELETE))
    assert VARIANTS == (
        "polars_bio", "ballista", "ballista_local", "ballista_right", "ballista_flight_py",
        "ballista_flight_rs", "sail", "sail_right", "sail_stream_py", "sail_flight_py",
        "polars_bio_parquet", "ballista_parquet", "sail_parquet",
        "datafusion_distributed", "datafusion_distributed_parquet", "datafusion_distributed_broadcast",
        "datafusion_distributed_broadcast_hosts",
    )
    assert blocks(cfg) == [Block(v, p) for v in ("polars_bio", "ballista", "sail") for p in (1, 2, 4, 8)]
    assert len(blocks(cfg)) == 12
    assert Block("ballista", 4).label == "ballista P=4"


def test_ballista_variants_differ_only_by_environment():
    """Index mode local and the index side "always df2" (polars-bio's choice) are environment
    variables of the same Ballista engine."""
    assert VARIANT_ENV == {
        "ballista": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
        "ballista_local": {"BIO_INDEX_MODE": "local", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
        "ballista_right": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "right"},
        "ballista_flight_py": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
        "ballista_flight_rs": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
        "ballista_parquet": {"BIO_INDEX_MODE": "shared", "BIO_OVERLAP_INDEX_SIDE": "smaller"},
    }
    cfg = parse(raw(variants=["ballista_right", "ballista_local"], parallelism=[2]))
    assert blocks(cfg) == [Block("ballista_local", 2), Block("ballista_right", 2)]


def test_unknown_variant_rejected():
    with pytest.raises(ConfigError, match="variants: unknown"):
        parse(raw(variants=["ballista_shared"]))


def test_result_mode_full_keeps_the_old_measurement():
    assert parse(raw(result_mode="full")).result_mode == "full"
    assert parse(raw(result_mode="a")).result_mode == "a"


@pytest.mark.parametrize("variant", ["polars_bio_a", "polars_bio_b", "sail_lock", "sail_udtf"])
def test_removed_variants_are_rejected(variant):
    with pytest.raises(ConfigError, match="variants: unknown"):
        parse(raw(variants=[variant]))


def test_round_order_is_a_reproducible_permutation():
    cfg = parse(raw(scenarios=FIVE))
    block = Block("ballista", 3)
    orders = [round_order(cfg, block, str(r)) for r in range(1, 6)]
    for order in orders:
        assert sorted(order, key=lambda s: s.id) == sorted(cfg.scenarios, key=lambda s: s.id)
    assert orders == [round_order(cfg, block, str(r)) for r in range(1, 6)]
    assert len({tuple(o) for o in orders}) > 1


def test_round_order_depends_on_seed_and_block():
    a, b = parse(raw(scenarios=FIVE, seed=7)), parse(raw(scenarios=FIVE, seed=8))
    rounds = [str(r) for r in range(1, 6)]
    block = Block("ballista", 3)
    assert [round_order(a, block, r) for r in rounds] != [round_order(b, block, r) for r in rounds]
    assert [round_order(a, block, r) for r in rounds] != [
        round_order(a, Block("sail", 3), r) for r in rounds
    ]


def test_control_can_be_overridden():
    cfg = parse(raw(control={"op": "merge", "dataset": 1}, control_repeats=3))
    assert (cfg.control, cfg.control_repeats) == (Scenario("merge", "1"), 3)


def test_check_data_requires_parts_for_scenarios_and_control_pair(tmp_path):
    cfg = parse(raw(scenarios=[{"op": "merge", "dataset": 1}]))
    with pytest.raises(ConfigError, match="chainRn4"):  # dataset 0, from the 7-0 control pair
        check_data(cfg, tmp_path)
    for idx in (1, 7, 0):
        d = tmp_path / "databio-8p" / DATASETS[idx]
        d.mkdir(parents=True)
        (d / "part-00000.parquet").write_bytes(b"")
    check_data(cfg, tmp_path)


def test_check_data_ignores_files_that_are_not_parts(tmp_path):
    for idx in (1, 2):
        d = tmp_path / "databio-8p" / DATASETS[idx]
        d.mkdir(parents=True)
        (d / "_SUCCESS").write_bytes(b"")
    with pytest.raises(ConfigError, match="python -m bench.data.download"):
        check_data(parse(raw()), tmp_path)


def test_load_reports_invalid_yaml(tmp_path):
    path = tmp_path / "broken.yaml"
    path.write_text("series: [unclosed\n")
    with pytest.raises(ConfigError, match="invalid YAML"):
        load(path)


def test_load_rejects_non_mapping(tmp_path):
    path = tmp_path / "list.yaml"
    path.write_text("- 1\n- 2\n")
    with pytest.raises(ConfigError, match="expected a mapping"):
        load(path)


def test_expected_invalid_entries_match_rows():
    cfg = parse(raw(expected_invalid=[
        {"scenario": "merge/1", "variant": "ballista", "parallelism": 4, "reason": "timeout"},
    ]))
    (entry,) = cfg.expected_invalid
    row = {"scenario_id": "merge/1", "variant": "ballista", "parallelism": 4, "invalid_reason": "timeout"}
    assert entry.matches(row)
    assert not entry.matches({**row, "parallelism": 1})
    assert not entry.matches({**row, "invalid_reason": "skipped: timeout"})
    assert not entry.matches({**row, "variant": "sail"})


def test_broadcast_check_config_covers_the_broadcast_cells():
    cfg = load(REPO / "bench" / "conf" / "broadcast_check.yaml")
    assert cfg.variants == ("ballista",) and cfg.parallelism == (1, 2, 4, 8)
    assert {s.id for s in cfg.scenarios} == {"nearest/2-7", "coverage/2-7", "nearest/7-0", "coverage/7-0"}
    assert cfg.explain is True
    assert cfg.control_tolerance == 100.0 and cfg.timeout_s == 600
    assert cfg.repeats == 1 and cfg.warmup == 0
    assert cfg.settle_s == 3.0


@pytest.mark.parametrize("value", [3, 3.0, 0, 0.5])
def test_settle_s_accepts_non_negative_numbers(value):
    assert parse(raw(settle_s=value)).settle_s == float(value)


@pytest.mark.parametrize("value", [-1, True, "3"])
def test_settle_s_rejects_negative_boolean_and_text(value):
    with pytest.raises(ConfigError, match="settle_s"):
        parse(raw(settle_s=value))


def test_skip_entries_exclude_cells_of_a_variant():
    cfg = parse(raw(skip=[
        {"variant": "ballista", "op": "merge", "reason": "overlap only"},
        {"variant": "polars_bio", "scenario": "overlap/1-2", "parallelism": 4, "reason": "memory"},
    ]))
    merge, overlap = Scenario("merge", "1"), Scenario("overlap", "1-2")
    assert cfg.skip_reason(merge, Block("ballista", 1)) == "overlap only"
    assert cfg.skip_reason(overlap, Block("ballista", 1)) is None
    assert cfg.skip_reason(merge, Block("polars_bio", 1)) is None
    assert cfg.skip_reason(overlap, Block("polars_bio", 4)) == "memory"
    assert cfg.skip_reason(overlap, Block("polars_bio", 1)) is None


@pytest.mark.parametrize("entry, message", [
    ({"variant": "ballista", "op": "merge"}, "reason"),
    ({"variant": "ballista", "op": "merge", "reason": ""}, "reason"),
    ({"variant": "spark", "op": "merge", "reason": "x"}, "unknown variant"),
    ({"variant": "ballista", "op": "nearest", "reason": "x"}, "not an operation of this series"),
    ({"variant": "ballista", "scenario": "merge/9", "reason": "x"}, "not a scenario of this series"),
    ({"variant": "ballista", "reason": "x"}, "op or scenario"),
    ({"variant": "ballista", "op": "merge", "scenario": "merge/1", "reason": "x"}, "op or scenario"),
    ({"variant": "ballista", "op": "merge", "reason": "x", "parallelism": 0}, "parallelism"),
    ({"variant": "ballista", "op": "merge", "reason": "x", "when": 1}, "unknown keys"),
])
def test_invalid_skip_entries_are_rejected(entry, message):
    with pytest.raises(ConfigError, match=message):
        parse(raw(skip=[entry]))


def test_index_once_config_loads():
    """The index-once series: 31 scenarios of the polars-bio benchmark, the four variants at
    P = 1, 2, 4, 8 in result mode A; ballista_right (overlap indexes df2) only for overlap - its
    other cells are skipped with a reason."""
    cfg = load(REPO / "bench" / "conf" / "index_once.yaml")
    pairs = ["1-2", "2-1", "3-7", "7-3", "7-8", "8-7"]
    want = {f"{op}/{p}" for op in ("overlap", "nearest", "coverage") for p in pairs}
    want |= {f"subtract/{p}" for p in [*pairs, "5-1"]} | {f"merge/{d}" for d in ("5", "1", "2", "3", "7", "8")}
    assert len(cfg.scenarios) == 31 and {s.id for s in cfg.scenarios} == want
    assert cfg.variants == ("polars_bio", "ballista", "ballista_local", "ballista_right")
    assert cfg.parallelism == (1, 2, 4, 8)
    assert cfg.result_mode == "a" and cfg.warmup >= 1
    for p in cfg.parallelism:
        for s in cfg.scenarios:
            if s.op != "overlap":
                assert cfg.skip_reason(s, Block("ballista_right", p)), (s.id, p)


def test_flight_variants_share_the_ballista_environment():
    """The flight variants run the `ballista` engine (index shared, overlap indexes the smaller
    input) and differ only in how the result reaches the client."""
    assert {"ballista_flight_py", "ballista_flight_rs"} <= set(VARIANTS)
    assert VARIANT_ENV["ballista_flight_py"] == VARIANT_ENV["ballista_flight_rs"] == VARIANT_ENV["ballista"]
    assert VARIANT_DELIVERY == {
        "ballista_flight_py": "python", "ballista_flight_rs": "rust", "sail_stream_py": "python",
        "sail_flight_py": "python",
    }


@pytest.mark.parametrize("variant", ["ballista_flight_py", "ballista_flight_rs"])
def test_flight_variant_in_a_full_series_is_a_config_error(variant):
    """Mode stream replaces result mode A's summary with delivered rows; a "full" series has
    no stream mode."""
    with pytest.raises(ConfigError, match="result_mode a"):
        parse(raw(variants=["polars_bio", variant], result_mode="full"))
    assert parse(raw(variants=["polars_bio", variant])).variants == ("polars_bio", variant)


def test_result_delivery_config_loads():
    """The result-delivery series: the 31 scenarios of the index-once series in the same order,
    polars-bio, ballista (result mode A) and the two flight variants at P = 1, 2, 4, 8 in result
    mode A; polars-bio overlap 7-8 at P = 8 skipped as in index_once (memory)."""
    cfg = load(REPO / "bench" / "conf" / "result_delivery.yaml")
    index_once = load(REPO / "bench" / "conf" / "index_once.yaml")
    assert [s.id for s in cfg.scenarios] == [s.id for s in index_once.scenarios]
    assert len(cfg.scenarios) == 31
    assert cfg.variants == ("polars_bio", "ballista", "ballista_flight_py", "ballista_flight_rs")
    assert cfg.parallelism == (1, 2, 4, 8)
    assert cfg.result_mode == "a" and cfg.warmup >= 1 and cfg.repeats == 5
    assert cfg.seed == 20261130 and cfg.settle_s == 3.0
    overlap_7_8 = next(s for s in cfg.scenarios if s.id == "overlap/7-8")
    assert cfg.skip_reason(overlap_7_8, Block("polars_bio", 8))
    assert not cfg.skip_reason(overlap_7_8, Block("ballista_flight_py", 8))


def test_result_delivery_smoke_config_loads():
    """The short run before the series: both flight variants at P = 1 and 8 on the largest
    result (overlap 7-8), a result with empty partitions at P = 8 (overlap 1-2) and a single
    stream (merge 5)."""
    cfg = load(REPO / "bench" / "conf" / "result_delivery_smoke.yaml")
    assert [s.id for s in cfg.scenarios] == ["overlap/7-8", "overlap/1-2", "merge/5"]
    assert cfg.variants == ("ballista_flight_py", "ballista_flight_rs")
    assert cfg.parallelism == (1, 8)
    assert cfg.result_mode == "a" and cfg.warmup == 1 and cfg.repeats == 1


def test_sail_stream_py_uses_stream_delivery():
    """sail_stream_py is the sail engine with every row streamed to the Python runner, the
    counterpart of ballista_flight_py: a delivery variant, so it needs result mode A."""
    assert VARIANT_DELIVERY["sail_stream_py"] == VARIANT_DELIVERY["ballista_flight_py"] == "python"
    assert SAIL_VARIANTS["sail_stream_py"] == SAIL_VARIANTS["sail"] == "smaller"
    with pytest.raises(ConfigError, match="result_mode a"):
        parse(raw(variants=["polars_bio", "sail_stream_py"], result_mode="full"))


def test_sail_variants_choose_the_indexed_side_in_the_client():
    """sail_right indexes df2 in overlap; the side is the client's argument, not a Ballista
    environment variable."""
    assert SAIL_VARIANTS == {
        "sail": "smaller", "sail_right": "right", "sail_stream_py": "smaller", "sail_flight_py": "smaller",
        "sail_parquet": "smaller",
    }
    assert not set(SAIL_VARIANTS) & set(VARIANT_ENV)


def test_engines_compare_config_loads():
    """The engines comparison series: the 31 scenarios of result_delivery in the same order, two
    endpoints - the row count (result mode A) and the result written to Parquet files - at P = 1,
    2, 4, 8; the delivery variants are left to result_delivery.yaml; polars-bio overlap 7-8 at
    P = 8 skipped (memory) in both endpoints."""
    cfg = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    delivery = load(REPO / "bench" / "conf" / "result_delivery.yaml")
    assert [s.id for s in cfg.scenarios] == [s.id for s in delivery.scenarios] and len(cfg.scenarios) == 31
    assert cfg.variants == (
        "polars_bio", "ballista", "sail", "sail_right", "polars_bio_parquet", "ballista_parquet", "sail_parquet",
        "datafusion_distributed", "datafusion_distributed_parquet",
    )
    assert {VARIANT_ENDPOINT[v] for v in cfg.variants} == {"compute, in-process Python", "compute", "write Parquet"}
    assert cfg.parallelism == (1, 2, 4, 8)
    assert cfg.result_mode == "a" and cfg.warmup >= 1 and cfg.repeats == 5 and cfg.settle_s == 3.0
    overlap_7_8 = next(s for s in cfg.scenarios if s.id == "overlap/7-8")
    assert cfg.skip_reason(overlap_7_8, Block("polars_bio", 8))
    assert cfg.skip_reason(overlap_7_8, Block("polars_bio_parquet", 8))
    assert not cfg.skip_reason(overlap_7_8, Block("sail", 8))


@pytest.mark.parametrize("name", ["endpoints_smoke.yaml", "parquet_memory.yaml"])
def test_write_parquet_trial_configs_load(name):
    """The smoke series of the write Parquet variants (every scenario, P = 1 and 4) and their
    memory and disk trial (the largest results, P = 1, 4, 8)."""
    cfg = load(REPO / "bench" / "conf" / name)
    assert set(cfg.variants) == {"polars_bio_parquet", "ballista_parquet", "sail_parquet"}
    assert cfg.result_mode == "a" and cfg.warmup == 1 and cfg.repeats == 1
    # Not timing series: one control run per end, whose noise must not invalidate whole blocks.
    assert cfg.control_repeats == 1 and cfg.control_tolerance >= 0.5
    if name == "endpoints_smoke.yaml":
        engines = load(REPO / "bench" / "conf" / "engines_compare.yaml")
        assert [s.id for s in cfg.scenarios] == [s.id for s in engines.scenarios]
        assert cfg.parallelism == (1, 4)
    else:
        assert [s.id for s in cfg.scenarios] == ["overlap/7-8", "overlap/8-7", "nearest/8-7", "subtract/5-1"]
        assert cfg.parallelism == (1, 4, 8)
        overlap_7_8 = cfg.scenarios[0]
        assert cfg.skip_reason(overlap_7_8, Block("polars_bio_parquet", 8))
        assert not cfg.skip_reason(overlap_7_8, Block("polars_bio_parquet", 4))


@pytest.mark.parametrize("name", ["engines_compare.yaml", "engines_compare_smoke.yaml", "engines_compare_memory.yaml"])
def test_sail_right_only_for_overlap(name):
    """sail_right runs overlap only; of overlap only 7-8 at P = 8 is skipped (memory, as
    ballista_right in index_once)."""
    cfg = load(REPO / "bench" / "conf" / name)
    for p in cfg.parallelism:
        for s in cfg.scenarios:
            reason = cfg.skip_reason(s, Block("sail_right", p))
            assert bool(reason) == (s.op != "overlap" or (s.id, p) == ("overlap/7-8", 8)), (s.id, p)


def test_sail_stream_py_skips_the_results_sail_cannot_buffer():
    """overlap 7-8 and 8-7 (307 M rows) are not streamed through Sail at any P; every other cell
    of sail_stream_py runs."""
    cfg = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    for p in cfg.parallelism:
        for s in cfg.scenarios:
            reason = cfg.skip_reason(s, Block("sail_stream_py", p))
            assert bool(reason) == (s.id in ("overlap/7-8", "overlap/8-7")), (s.id, p)
            if reason:
                assert "backpressure" in reason


def test_sail_flight_py_delivers_over_flight():
    """sail_flight_py: sail's computation, every row delivered to the Python runner over Arrow
    Flight (the kernels' transport, as ballista_flight_py) instead of Spark Connect."""
    assert VARIANT_DELIVERY["sail_flight_py"] == VARIANT_DELIVERY["ballista_flight_py"] == "python"
    assert VARIANT_ENDPOINT["sail_flight_py"] == "deliver to Python"
    assert SAIL_VARIANTS["sail_flight_py"] == SAIL_VARIANTS["sail"] == "smaller"
    assert SAIL_TRANSPORT == {"sail_stream_py": "spark_connect", "sail_flight_py": "flight"}


def test_sail_flight_py_skips_nothing():
    """With flow control every cell of sail_flight_py runs, overlap 7-8 and 8-7 included."""
    cfg = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    for p in cfg.parallelism:
        for s in cfg.scenarios:
            assert not cfg.skip_reason(s, Block("sail_flight_py", p)), (s.id, p)


def test_engines_compare_smoke_config_loads():
    """Three scenarios (overlap with empty partitions, nearest, two-phase merge), every variant of
    the series, P = 1 and 4."""
    cfg = load(REPO / "bench" / "conf" / "engines_compare_smoke.yaml")
    series = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    assert [s.id for s in cfg.scenarios] == ["overlap/1-2", "nearest/3-7", "merge/5"]
    assert cfg.variants == series.variants and cfg.parallelism == (1, 4) and cfg.result_mode == "a"


def test_every_variant_names_its_endpoint():
    """Where the clock stops is part of every variant: compute, or delivery to a client language;
    the delivery variants are exactly those with a delivery."""
    assert set(VARIANT_ENDPOINT) == set(VARIANTS)
    delivering = {v for v, e in VARIANT_ENDPOINT.items() if e.startswith("deliver")}
    assert delivering == set(VARIANT_DELIVERY)
    assert {VARIANT_ENDPOINT[v] for v, d in VARIANT_DELIVERY.items() if d == "rust"} == {"deliver to Rust"}


def test_parquet_variants_have_the_write_parquet_endpoint():
    from bench.config import PARQUET_VARIANTS

    assert PARQUET_VARIANTS == {
        "polars_bio_parquet", "ballista_parquet", "sail_parquet", "datafusion_distributed_parquet",
    }
    assert all(v in VARIANTS and VARIANT_ENDPOINT[v] == "write Parquet" for v in PARQUET_VARIANTS)
    assert VARIANT_ENV["ballista_parquet"] == VARIANT_ENV["ballista"]
    assert SAIL_VARIANTS["sail_parquet"] == "smaller"


def test_dfd_variants_use_the_index_settings_of_ballista():
    """The third engine with the same index as `ballista`: built once, overlap indexing the smaller input."""
    from bench.config import DFD_OWN_HOSTS, DFD_VARIANTS

    shared = ("datafusion_distributed", "datafusion_distributed_parquet")
    broadcast = ("datafusion_distributed_broadcast", "datafusion_distributed_broadcast_hosts")
    assert tuple(DFD_VARIANTS) == (*shared, *broadcast) == VARIANTS[-4:]
    assert all(DFD_VARIANTS[v] == VARIANT_ENV["ballista"] for v in shared)
    # The same engine with the index sent to the tasks instead of read from a common directory.
    sent = {**DFD_VARIANTS["datafusion_distributed"], "BIO_INDEX_MODE": "broadcast"}
    assert all(DFD_VARIANTS[v] == sent for v in broadcast) and DFD_OWN_HOSTS == {broadcast[1]}
    assert {VARIANT_ENDPOINT[v] for v in ("datafusion_distributed", *broadcast)} == {"compute"}


def test_datafusion_distributed_configs_load():
    """The smoke run covers every scenario of the series for both variants at every P; the memory
    trial its largest ones."""
    series = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    smoke = load(REPO / "bench" / "conf" / "datafusion_distributed_smoke.yaml")
    assert smoke.scenarios == series.scenarios and smoke.parallelism == (1, 2, 4, 8)
    assert (smoke.warmup, smoke.repeats, smoke.result_mode) == (1, 1, "a") and smoke.skip == ()
    memory = load(REPO / "bench" / "conf" / "datafusion_distributed_memory.yaml")
    trial = load(REPO / "bench" / "conf" / "parquet_memory.yaml")
    assert memory.scenarios == trial.scenarios and memory.parallelism == trial.parallelism
    assert smoke.variants == memory.variants == ("datafusion_distributed", "datafusion_distributed_parquet")


def test_engines_preview_config_loads():
    """A short comparison of the four engines before the full series: its settings and skips, fewer
    scenarios and rounds."""
    cfg = load(REPO / "bench" / "conf" / "engines_preview.yaml")
    series = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    assert cfg.variants == ("polars_bio", "ballista", "sail", "datafusion_distributed")
    assert set(cfg.scenarios) < set(series.scenarios) and {s.op for s in cfg.scenarios} == set(OPS)
    assert cfg.parallelism == (1, 4, 8) and (cfg.warmup, cfg.repeats, cfg.result_mode) == (1, 3, "a")
    assert (cfg.settle_s, cfg.control_tolerance) == (series.settle_s, series.control_tolerance)
    for block in blocks(cfg):
        for s in cfg.scenarios:
            assert bool(cfg.skip_reason(s, block)) == bool(series.skip_reason(s, block)), (s.id, block)


def test_index_broadcast_config_loads():
    """The cost of sending the index: the operations with an index on the pairs with the largest inputs,
    with a common file, one copy per machine and one copy per worker; not a part of the common series."""
    cfg = load(REPO / "bench" / "conf" / "index_broadcast.yaml")
    assert cfg.variants == (
        "datafusion_distributed", "datafusion_distributed_broadcast", "datafusion_distributed_broadcast_hosts",
    )
    assert [s.id for s in cfg.scenarios] == [
        f"{op}/{pair}" for op in ("overlap", "nearest", "coverage", "subtract") for pair in ("7-8", "8-7", "3-7", "7-3")
    ]
    assert cfg.parallelism == (2, 4, 8) and (cfg.warmup, cfg.repeats, cfg.result_mode) == (1, 5, "a")
    # The copies of the largest index do not fit in memory, one per worker.
    skipped = {(s.id, b.variant, b.parallelism) for b in blocks(cfg) for s in cfg.scenarios if cfg.skip_reason(s, b)}
    assert skipped == {("nearest/7-8", "datafusion_distributed_broadcast_hosts", p) for p in (4, 8)}
    series = load(REPO / "bench" / "conf" / "engines_compare.yaml")
    assert not set(cfg.variants[1:]) & set(series.variants)
    assert (cfg.settle_s, cfg.control_tolerance, cfg.control_repeats) == (
        series.settle_s, series.control_tolerance, series.control_repeats)


def test_output_dir_defaults_to_bench_output_in_home():
    assert parse(raw()).output_dir == Path("~/bench_output").expanduser()


def test_relative_output_dir_is_made_absolute(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert parse(raw(output_dir="out")).output_dir == tmp_path / "out"


@pytest.mark.parametrize("where", [REPO / "bench_output", Path("/dev/shm/bench_output")])
def test_output_dir_inside_repo_or_on_dev_shm_is_rejected(where):
    with pytest.raises(ConfigError, match="output_dir: .* (is inside the repository|is on /dev/shm)"):
        parse(raw(output_dir=str(where)))


def test_parquet_variant_needs_result_mode_a():
    with pytest.raises(ConfigError, match="need result_mode a"):
        parse(raw(variants=["polars_bio_parquet"], result_mode="full"))


@pytest.mark.parametrize("path", sorted((REPO / "bench" / "conf").glob("*.yaml")), ids=lambda p: p.name)
def test_a_single_control_run_does_not_decide_about_drift(path):
    """One control run at each end of a block differs by 10-44% on the validation laptop (smoke series of
    December 2026): with the default tolerance such a series fails although every engine works."""
    cfg = load(path)
    assert cfg.control_repeats > 1 or cfg.control_tolerance >= 0.5


def test_the_smoke_series_only_check_the_engines():
    """They stop run_series.sh when an engine does not work, not when the machine swaps; every other
    series measures."""
    configs = {p.name: load(p) for p in (REPO / "bench" / "conf").glob("*.yaml")}
    assert {name for name, cfg in configs.items() if cfg.check_only} == {
        name for name in configs if name.endswith("smoke.yaml")}


def test_check_only_is_a_boolean():
    assert parse(raw()).check_only is False
    with pytest.raises(ConfigError, match="check_only"):
        parse(raw(check_only="yes"))
