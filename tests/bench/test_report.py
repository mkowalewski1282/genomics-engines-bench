"""Series report."""

from __future__ import annotations

import json

import polars as pl
import pytest

from bench import report
from bench.results import SCHEMA, ResultsWriter, to_parquet


def row(**kw) -> dict:
    r = dict.fromkeys(SCHEMA)
    r.update(
        op="overlap", pair="1-2", variant="polars_bio", parallelism=1, cpus="[0]", smt=False,
        rep=1, attempt=1, is_warmup=False, is_control=False, is_reference=False,
        valid=True, t_total_s=1.0,
    )
    r.update(kw)
    return r


def frame(rows):
    return pl.DataFrame(rows, schema=SCHEMA)


def cell(df, variant, p):
    return df.filter((pl.col("variant") == variant) & (pl.col("parallelism") == p)).row(0, named=True)


def test_summary_uses_only_valid_measured_runs():
    rows = [row(t_total_s=t, rep=i + 1) for i, t in enumerate([1.0, 3.0, 2.0])]
    rows += [
        row(is_warmup=True, rep=0, t_total_s=100.0),
        row(is_control=True, parallelism=2, t_total_s=100.0),
        row(is_reference=True, t_total_s=100.0),
        row(valid=False, invalid_reason="timeout", t_total_s=100.0),
    ]
    s = report.summarize(frame(rows))
    assert s.height == 1
    c = s.row(0, named=True)
    assert (c["n_valid"], c["median_s"], c["min_s"], c["max_s"]) == (3, 2.0, 1.0, 3.0)
    assert c["missing_reason"] is None


def test_speedups():
    rows = [
        row(t_total_s=2.0),
        row(variant="ballista", parallelism=1, t_total_s=4.0),
        row(variant="ballista", parallelism=2, t_total_s=1.0),
    ]
    s = report.summarize(frame(rows))
    b2 = cell(s, "ballista", 2)
    assert b2["speedup_vs_polars_bio_1"] == 2.0
    assert b2["speedup_self"] == 4.0


def test_missing_cell_shows_reason(tmp_path):
    reason = "skipped: P exceeds available CPUs"
    rows = [row(), row(variant="sail", parallelism=8, cpus="[]", smt=None, rep=0, valid=False,
                       invalid_reason=reason, t_total_s=None)]
    s = report.summarize(frame(rows))
    c = cell(s, "sail", 8)
    assert c["n_valid"] == 0 and c["missing_reason"] == reason
    _write_jsonl(tmp_path, rows)
    report.write_report(tmp_path)
    assert reason in (tmp_path / "summary.md").read_text()


def _write_jsonl(path, rows):
    w = ResultsWriter(path / "runs.jsonl")
    for r in rows:
        w.write(r)


def test_report_from_interrupted_series(tmp_path):
    _write_jsonl(tmp_path, [row(), row(parallelism=2, t_total_s=0.6)])
    assert not (tmp_path / "runs.parquet").exists()
    written = report.write_report(tmp_path)
    assert (tmp_path / "summary.md").exists() and (tmp_path / "summary.csv").exists()
    assert list((tmp_path / "plots").glob("*.png"))
    assert set(written) >= {tmp_path / "summary.md", tmp_path / "summary.csv"}


def test_engine_without_valid_runs_still_reports(tmp_path):
    rows = [row(), row(variant="sail", valid=False, invalid_reason="timeout", t_total_s=None)]
    _write_jsonl(tmp_path, rows)
    report.write_report(tmp_path)
    assert "timeout" in (tmp_path / "summary.md").read_text()


def test_smt_flag_is_carried():
    rows = [row(parallelism=8, smt=True, t_total_s=t) for t in (1.0, 1.2)]
    assert cell(report.summarize(frame(rows)), "polars_bio", 8)["smt"] is True


def test_old_schema_is_rejected(tmp_path):
    (tmp_path / "runs.jsonl").write_text(json.dumps({"n_nodes": 2}) + "\n")
    with pytest.raises(ValueError, match="schema"):
        report.load_runs(tmp_path)


def test_every_variant_has_its_own_style():
    """Every series variant has its own colour and marker in the plots and an entry in the
    legend (the Ballista variants differ only in their index settings)."""
    from bench.config import VARIANTS
    from bench.report import VARIANT_STYLE

    assert set(VARIANTS) <= set(VARIANT_STYLE), set(VARIANTS) - set(VARIANT_STYLE)
    colors = [VARIANT_STYLE[v][0] for v in VARIANTS]
    markers = [VARIANT_STYLE[v][1] for v in VARIANTS]
    assert len(set(colors)) == len(VARIANTS) and len(set(markers)) == len(VARIANTS)


def test_write_parquet_variants_are_compared_with_polars_bio_writing_parquet():
    from bench.config import PARQUET_VARIANTS
    from bench.report import POLARS_BIO_OF

    assert POLARS_BIO_OF == dict.fromkeys(PARQUET_VARIANTS, "polars_bio_parquet")


def test_summary_names_the_endpoint_of_every_variant(tmp_path):
    """summary.md says where the clock of every variant stops."""
    from bench.report import _markdown

    summary = pl.DataFrame({
        "op": ["overlap", "overlap"], "pair": ["1-2", "1-2"], "variant": ["ballista", "sail_stream_py"],
        "parallelism": [2, 2], "smt": [False, False], "n_valid": [5, 5], "median_s": [0.1, 0.2],
        "min_s": [0.1, 0.2], "max_s": [0.1, 0.2], "speedup_self": [1.0, 1.0],
        "speedup_vs_polars_bio_1": [1.0, 1.0], "client_cpu_s": [0.1, None], "missing_reason": [None, None],
        "peak_rss_sum_mib": [100.0, 200.0], "peak_pss_sum_mib": [None, 150.0],
        "median_disk_s": [None, None], "output_mib": [None, None], "peak_dirty_writeback_mib": [None, None],
    })
    text = _markdown(summary)
    assert "| variant | endpoint | P |" in text
    assert "| ballista | compute | 2 |" in text and "| sail_stream_py | deliver to Python | 2 |" in text


def test_series_without_pss_columns_loads_with_them_empty(tmp_path):
    """Series measured before PSS was sampled (2026-12-11) still report: their PSS columns are null."""
    old = frame([row()]).drop(report.PSS_COLUMNS)
    old.write_parquet(tmp_path / "runs.parquet")
    df = report.load_runs(tmp_path)
    assert df.schema == pl.Schema(SCHEMA)
    assert df.select(report.PSS_COLUMNS).null_count().row(0) == (1,) * len(report.PSS_COLUMNS)


def test_summary_has_medians_of_peak_memory_of_valid_runs():
    mib = 2**20
    rows = [row(rep=i + 1, peak_rss_sum=r * mib, peak_pss_sum=p * mib, pss_samples=4)
            for i, (r, p) in enumerate([(100, 50), (300, 70), (200, 60)])]
    rows.append(row(valid=False, invalid_reason="swap: pswpout +1", peak_rss_sum=9000 * mib, peak_pss_sum=9000 * mib,
                    pss_samples=4))
    c = report.summarize(frame(rows)).row(0, named=True)
    assert (c["peak_rss_sum_mib"], c["peak_pss_sum_mib"]) == (200.0, 60.0)


def test_summary_markdown_shows_peak_memory():
    from bench.report import _markdown

    s = report.summarize(frame([row(peak_rss_sum=300 * 2**20, peak_pss_sum=None)]))
    text = _markdown(s)
    assert "| peak RSS sum [MiB] | peak PSS sum [MiB] |" in text
    assert "| 300 | - |" in text


def test_series_without_the_shmem_column_loads_with_it_empty(tmp_path):
    """Series of 2026-12-11 had PSS without its shared-memory part."""
    frame([row(peak_pss_sum=5)]).drop("peak_pss_shmem_sum").write_parquet(tmp_path / "runs.parquet")
    df = report.load_runs(tmp_path)
    assert df.schema == pl.Schema(SCHEMA)
    assert df["peak_pss_sum"].to_list() == [5] and df["peak_pss_shmem_sum"].to_list() == [None]


def test_pss_median_uses_only_runs_long_enough_to_be_sampled():
    """A run shorter than a few sampling intervals has one PSS sample, taken as the runner starts
    (an empty process): its PSS says nothing of the run, so the median leaves it out."""
    mib = 2**20
    rows = [row(rep=1, peak_pss_sum=900 * mib, pss_samples=5),
            row(rep=2, peak_pss_sum=1 * mib, pss_samples=1),
            row(rep=3, peak_pss_sum=1100 * mib, pss_samples=report.MIN_PSS_SAMPLES)]
    assert report.summarize(frame(rows)).row(0, named=True)["peak_pss_sum_mib"] == 1000.0
    short = [row(rep=i + 1, peak_pss_sum=1 * mib, pss_samples=1) for i in range(3)]
    assert report.summarize(frame(short)).row(0, named=True)["peak_pss_sum_mib"] is None


def test_parquet_variants_are_compared_with_polars_bio_parquet():
    """The write Parquet variants are compared within their endpoint: with polars_bio_parquet at
    P = 1, not with polars_bio (which only counts rows)."""
    rows = [
        row(t_total_s=1.0),
        row(variant="polars_bio_parquet", t_total_s=4.0),
        row(variant="ballista_parquet", parallelism=2, t_total_s=2.0),
        row(variant="ballista", parallelism=2, t_total_s=0.5),
    ]
    s = report.summarize(frame(rows))
    assert cell(s, "ballista_parquet", 2)["speedup_vs_polars_bio_1"] == 2.0
    assert cell(s, "ballista", 2)["speedup_vs_polars_bio_1"] == 2.0
    assert cell(s, "polars_bio_parquet", 1)["speedup_vs_polars_bio_1"] == 1.0


def test_disk_time_is_close_time_plus_sync():
    rows = [
        row(variant="sail_parquet", rep=i + 1, t_total_s=t, sync_s=s_, output_bytes=b, peak_dirty_writeback=d,
            pss_samples=4)
        for i, (t, s_, b, d) in enumerate([(1.0, 0.5, 2**20, 2**21), (2.0, 1.0, 3 * 2**20, 2**21), (3.0, 0.0, 2**20, 2**22)])
    ]
    c = cell(report.summarize(frame(rows)), "sail_parquet", 1)
    assert c["median_s"] == 2.0
    assert c["median_disk_s"] == 3.0
    assert c["output_mib"] == 1.0
    assert c["peak_dirty_writeback_mib"] == 2.0
    md = report._markdown(report.summarize(frame(rows)))
    assert "to disk [s]" in md and "| 3.000 |" in md


def test_series_without_parquet_columns_still_reports(tmp_path):
    """Series measured before the write Parquet variants load with the new columns null."""
    old = frame([row()]).drop(report.PARQUET_COLUMNS)
    old.write_parquet(tmp_path / "runs.parquet")
    df = report.load_runs(tmp_path)
    assert df.schema == pl.Schema(SCHEMA)
    c = cell(report.summarize(df), "polars_bio", 1)
    assert c["median_disk_s"] is None and c["output_mib"] is None


def test_dirty_writeback_median_uses_only_runs_long_enough_to_be_sampled():
    """As PSS: a run with one sample (taken as its runner starts) shows the state before it wrote."""
    rows = [
        row(variant="sail_parquet", rep=1, t_total_s=0.3, sync_s=0.1, peak_dirty_writeback=0, pss_samples=1),
        row(variant="sail_parquet", rep=2, t_total_s=2.0, sync_s=0.1, peak_dirty_writeback=3 * 2**20, pss_samples=4),
    ]
    assert cell(report.summarize(frame(rows)), "sail_parquet", 1)["peak_dirty_writeback_mib"] == 3.0


def broadcast_rows():
    """Three measured runs of a cell with the index sent to the tasks, one of them invalid, and the
    variant with the common index file."""
    base = dict(op="nearest", pair="3-7", parallelism=4)
    sent = dict(base, variant="datafusion_distributed_broadcast")
    extras = [(0.4, 0.2, 0, True), (0.6, 0.4, 1, True), (9.0, 9.0, 3, False)]
    return [
        row(**base, variant="datafusion_distributed", extra=json.dumps({"index_build_s": 0.3})),
        *(row(**sent, rep=i, valid=valid, extra=json.dumps(
            {"index_build_s": build, "index_receive_s": receive, "index_network_copies": copies}))
          for i, (build, receive, copies, valid) in enumerate(extras)),
        row(**sent, is_warmup=True, rep=0, extra=json.dumps({"index_build_s": 7.0, "index_receive_s": 7.0, "index_network_copies": 3})),
    ]


def test_summary_shows_the_times_and_copies_of_a_broadcast_index(tmp_path):
    _write_jsonl(tmp_path, broadcast_rows())
    report.write_report(tmp_path)
    text = (tmp_path / "summary.md").read_text()
    section = text[text.index("## Index sent to the tasks"):]
    assert "| nearest 3-7 | datafusion_distributed | 4 | 0.300 | - | - |" in section
    # The range of the copies: a cell whose runs differ in what crossed the network is visible.
    assert "| nearest 3-7 | datafusion_distributed_broadcast | 4 | 0.500 | 0.300 | 0-1 |" in section


def test_series_without_a_broadcast_index_has_no_such_section():
    runs = frame([row(extra=json.dumps({"index_build_s": 0.3})), row(extra=None)])
    assert report.index_section(runs) == ""


def test_summary_shows_the_cpu_time_of_the_client(tmp_path):
    """The median over the valid measured runs; a run of an older series has none."""
    dfd = dict(op="merge", pair="5", variant="datafusion_distributed", parallelism=4)
    rows = [
        *(row(**dfd, rep=i, t_total_s=2.0, extra=json.dumps({"client_cpu_s": s})) for i, s in enumerate((0.4, 0.6, 0.5), 1)),
        row(**dfd, rep=4, valid=False, extra=json.dumps({"client_cpu_s": 9.0})),
        row(op="merge", pair="5", variant="ballista", parallelism=4, extra=json.dumps({"index_build_s": 1.0})),
    ]
    summary = report.summarize(frame(rows))
    assert cell(summary, "datafusion_distributed", 4)["client_cpu_s"] == 0.5
    assert cell(summary, "ballista", 4)["client_cpu_s"] is None
    _write_jsonl(tmp_path, rows)
    report.write_report(tmp_path)
    text = (tmp_path / "summary.md").read_text()
    assert "| client CPU [s] |" in text
    assert "merge" in text[text.index("`client CPU`"):text.index("## merge 5")]


def test_merge_tables_say_who_computes_the_last_phase(tmp_path):
    """Under every table of merge with datafusion-distributed in it, and nowhere else."""
    dfd = dict(variant="datafusion_distributed", parallelism=4)
    _write_jsonl(tmp_path, [
        row(op="merge", pair="5", **dfd), row(op="merge", pair="8", variant="ballista", parallelism=4),
        row(op="overlap", pair="1-2", **dfd),
    ])
    report.write_report(tmp_path)
    sections = (tmp_path / "summary.md").read_text().split("\n## ")
    noted = [s.split("\n")[0] for s in sections[1:] if "one CPU more than P" in s]
    assert noted == ["merge 5"]
