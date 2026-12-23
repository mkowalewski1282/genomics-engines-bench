"""Series report: a table of medians and plots of time against P.

Usage: python -m bench.report <series directory>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display; must come before importing pyplot
import matplotlib.pyplot as plt  # noqa: E402
import polars as pl  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from bench.config import VARIANT_ENDPOINT  # noqa: E402
from bench.results import SCHEMA, to_parquet  # noqa: E402

#: A fixed colour and marker shape per variant (the colour follows the entity).
VARIANT_STYLE = {
    "polars_bio": ("#2a78d6", "o"),
    "ballista": ("#eb6834", "s"),
    "ballista_local": ("#b8327a", "D"),
    "ballista_right": ("#8a6a00", "v"),
    "ballista_flight_py": ("#6250d6", "P"),
    "ballista_flight_rs": ("#d43d51", "X"),
    "sail": ("#1baf7a", "^"),
    "sail_right": ("#0f7d8c", "<"),
    "sail_stream_py": ("#7a9a1f", ">"),
    "sail_flight_py": ("#3f8f3f", "*"),
    "datafusion_distributed": ("#b83dba", "8"),
    # Only in the series index_broadcast, next to the one above (stars with six and four points).
    "datafusion_distributed_broadcast": ("#4a3b00", (6, 1, 0)),
    "datafusion_distributed_broadcast_hosts": ("#b08d00", (4, 1, 0)),
    # Write Parquet: a darker shade of the engine's colour, a marker of its own.
    "polars_bio_parquet": ("#1a4f99", "h"),
    "ballista_parquet": ("#a8471d", "p"),
    "sail_parquet": ("#0d6b47", "d"),
    "datafusion_distributed_parquet": ("#7a1f5c", "H"),
}
VARIANT_ORDER = list(VARIANT_STYLE)
#: Columns of the sampled PSS (orchestrator.PssSampler), added on 2026-12-11 (the shared-memory
#: part a little later): a series without some of them loads with them null.
#: The PSS median of a cell takes only runs with at least this many samples (at least 1 s at the
#: orchestrator's 0.5 s interval): the first sample is taken as the runner starts, so a shorter
#: run's PSS is that of a process that has not done anything yet.
MIN_PSS_SAMPLES = 3
PSS_COLUMNS = ["peak_pss", "peak_pss_sum", "peak_pss_anon_sum", "peak_pss_file_sum", "peak_pss_shmem_sum",
               "base_pss", "pss_samples"]
#: Columns of the write Parquet variants (2026-12-21): a series without them loads with them null.
PARQUET_COLUMNS = ["sync_s", "output_files", "output_bytes", "output_schema", "peak_dirty_writeback",
                   "base_dirty_writeback"]
#: The polars-bio variant a variant's speedup is measured against at P = 1: that of its endpoint.
POLARS_BIO_OF = {"polars_bio_parquet": "polars_bio_parquet", "ballista_parquet": "polars_bio_parquet",
                 "sail_parquet": "polars_bio_parquet", "datafusion_distributed_parquet": "polars_bio_parquet"}
SURFACE, INK, INK_MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"


def load_runs(series_dir: Path) -> pl.DataFrame:
    """Load runs.parquet; for an interrupted series (runs.jsonl only) convert it using the results schema."""
    parquet = series_dir / "runs.parquet"
    jsonl = series_dir / "runs.jsonl"
    if not parquet.exists():
        if not jsonl.exists():
            raise FileNotFoundError(f"no runs.parquet or runs.jsonl in {series_dir}")
        # Polars silently drops unknown fields, so we check for the old schema (n_nodes) ourselves.
        for line in jsonl.read_text(encoding="utf-8").splitlines():
            unknown = set(json.loads(line)) - set(SCHEMA) if line.strip() else set()
            if unknown:
                raise ValueError(
                    f"{jsonl}: does not match the current results schema (unknown fields {sorted(unknown)})"
                )
        to_parquet(jsonl, parquet)
    df = pl.read_parquet(parquet)
    missing = [c for c in [*PSS_COLUMNS, *PARQUET_COLUMNS] if c not in df.columns]
    if missing:
        df = df.with_columns(pl.lit(None, dtype=SCHEMA[c]).alias(c) for c in missing)
        if set(df.columns) == set(SCHEMA):
            df = df.select(list(SCHEMA))
    if df.schema != pl.Schema(SCHEMA):
        raise ValueError(f"{parquet}: does not match the current results schema (old series?)")
    return df


def summarize(runs: pl.DataFrame) -> pl.DataFrame:
    """Medians of the valid measured runs per cell (op, pair, variant, P): time, and the peak
    memory of the run - the sum of the processes' peak RSS and the peak sum of their sampled PSS,
    in MiB (README, How to read the memory numbers); the PSS median only over runs long enough to
    be sampled (MIN_PSS_SAMPLES)."""
    measured = runs.filter(~pl.col("is_warmup") & ~pl.col("is_control") & ~pl.col("is_reference"))
    keys = ["op", "pair", "variant", "parallelism"]
    valid_t = pl.col("t_total_s").filter(pl.col("valid"))
    reasons = (
        measured.filter(~pl.col("valid") & pl.col("invalid_reason").is_not_null())
        .group_by(keys)
        .agg(pl.col("invalid_reason").mode().sort().first().alias("top_reason"))
    )
    cells = (
        measured.group_by(keys)
        .agg(
            pl.col("smt").drop_nulls().any().alias("smt"),
            pl.col("valid").sum().cast(pl.Int64).alias("n_valid"),
            valid_t.median().alias("median_s"),
            valid_t.min().alias("min_s"),
            valid_t.max().alias("max_s"),
            (pl.col("extra").str.json_path_match("$.client_cpu_s").cast(pl.Float64).filter(pl.col("valid")).median()
             .alias("client_cpu_s")),
            (pl.col("peak_rss_sum").filter(pl.col("valid")).median() / 2**20).alias("peak_rss_sum_mib"),
            (pl.col("peak_pss_sum").filter(pl.col("valid") & (pl.col("pss_samples") >= MIN_PSS_SAMPLES)).median()
             / 2**20).alias("peak_pss_sum_mib"),
            # The write Parquet variants: the time to the disk (close + sync after the clock), the
            # size of the result files and the file data waiting for the disk (Dirty + Writeback).
            (pl.col("t_total_s") + pl.col("sync_s")).filter(pl.col("valid")).median().alias("median_disk_s"),
            (pl.col("output_bytes").filter(pl.col("valid")).median() / 2**20).alias("output_mib"),
            (pl.col("peak_dirty_writeback").filter(pl.col("valid") & (pl.col("pss_samples") >= MIN_PSS_SAMPLES)).median()
             / 2**20).alias("peak_dirty_writeback_mib"),
        )
        .join(reasons, on=keys, how="left")
        .with_columns(
            pl.when(pl.col("n_valid") == 0).then(pl.col("top_reason")).otherwise(None).alias("missing_reason")
        )
        .drop("top_reason")
    )
    base_self = (
        cells.filter(pl.col("parallelism") == 1)
        .select("op", "pair", "variant", pl.col("median_s").alias("_base_self"))
    )
    base_pb = (
        cells.filter(pl.col("variant").is_in(["polars_bio", *POLARS_BIO_OF.values()]) & (pl.col("parallelism") == 1))
        .select("op", "pair", pl.col("variant").alias("_pb"), pl.col("median_s").alias("_base_pb"))
    )
    return (
        cells.join(base_self, on=["op", "pair", "variant"], how="left")
        .with_columns(pl.col("variant").replace_strict(POLARS_BIO_OF, default="polars_bio").alias("_pb"))
        .join(base_pb, on=["op", "pair", "_pb"], how="left")
        .with_columns(
            (pl.col("_base_self") / pl.col("median_s")).alias("speedup_self"),
            (pl.col("_base_pb") / pl.col("median_s")).alias("speedup_vs_polars_bio_1"),
        )
        .select(
            "op", "pair", "variant", "parallelism", "smt", "n_valid", "median_s", "min_s", "max_s",
            "speedup_self", "speedup_vs_polars_bio_1", "client_cpu_s", "peak_rss_sum_mib", "peak_pss_sum_mib", "median_disk_s",
            "output_mib", "peak_dirty_writeback_mib", "missing_reason",
        )
        .sort(
            "op", "pair",
            pl.col("variant").replace_strict({v: i for i, v in enumerate(VARIANT_ORDER)}, default=99),
            "parallelism",
        )
    )


def _fmt(x: float | None, fmt_spec: str) -> str:
    return "-" if x is None else format(x, fmt_spec)


def _markdown(summary: pl.DataFrame) -> str:
    out = ["# Series summary", ""]
    out.append(
        "Times are medians of valid measured runs (`t_total_s`, seconds). "
        "A trailing `*` in the P column marks a point whose CPUs include SMT siblings "
        "(hollow marker in the plots). polars-bio at P = 1 is the single-threaded reference point."
    )
    out += [
        "",
        "Endpoint - where the clock stops (bench/config.py, VARIANT_ENDPOINT): `compute` - the "
        "result is computed and stays in the engine, the client gets only the row counts of the "
        "tasks; `deliver to Python` / `deliver to Rust` - every row of the result reaches a client "
        "process in that language and is counted there; polars-bio computes in the client's own "
        "Python process, its batches pass through Python and are counted (both at once); `write "
        "Parquet` - every row is written to Parquet files, the clock stops when the files are "
        "closed, and `to disk` adds the time of `sync` after it. No variant keeps the result after "
        "the run. The speedup vs polars-bio compares a write Parquet variant with "
        "polars_bio_parquet, the others with polars_bio.",
        "",
        "`client CPU` - the CPU time of the client process of a run, from its start to its end (so with "
        "its start-up). The client of Ballista, Sail and datafusion-distributed runs outside the P CPUs "
        "of the row; that of polars-bio is the engine itself. In merge the client of "
        "datafusion-distributed also computes the last phase, which in Ballista and Sail runs on the P "
        "CPUs: there its CPU time is work the other engines do within P.",
    ]
    for (op, pair), part in summary.group_by(["op", "pair"], maintain_order=True):
        out += ["", f"## {op} {pair}", ""]
        out.append("| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | "
                   "speedup vs polars-bio P=1 | client CPU [s] | peak RSS sum [MiB] | peak PSS sum [MiB] | to disk [s] | "
                   "files [MiB] | Dirty+Writeback [MiB] | note |")
        out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in part.iter_rows(named=True):
            p = f"{r['parallelism']}{'*' if r['smt'] else ''}"
            out.append(
                f"| {r['variant']} | {VARIANT_ENDPOINT.get(r['variant'], '-')} | {p} | {r['n_valid']} | {_fmt(r['median_s'], '.3f')} | "
                f"{_fmt(r['min_s'], '.3f')} | {_fmt(r['max_s'], '.3f')} | "
                f"{_fmt(r['speedup_self'], '.2f')} | {_fmt(r['speedup_vs_polars_bio_1'], '.2f')} | "
                f"{_fmt(r['client_cpu_s'], '.2f')} | "
                f"{_fmt(r['peak_rss_sum_mib'], '.0f')} | {_fmt(r['peak_pss_sum_mib'], '.0f')} | "
                f"{_fmt(r['median_disk_s'], '.3f')} | {_fmt(r['output_mib'], '.0f')} | "
                f"{_fmt(r['peak_dirty_writeback_mib'], '.0f')} | {r['missing_reason'] or ''} |"
            )
        if op == "merge" and part["variant"].str.starts_with("datafusion_distributed").any():
            out += ["", "Merge has two phases: every worker merges its part, then one process joins the parts. "
                        "In datafusion-distributed that process is the client, so this engine uses one CPU more "
                        "than P here; in the other engines the last phase is one of the tasks on the P CPUs. The "
                        "`client CPU` of its rows is the upper bound of that extra work."]
    return "\n".join(out) + "\n"


def index_section(runs: pl.DataFrame) -> str:
    """The index in a series in which it was sent to the tasks (index mode broadcast): medians over the
    valid measured runs of every cell with an index, and how many copies crossed the network - a range
    when the runs of a cell differ. Empty for other series."""
    cells: dict[tuple, list[dict]] = {}
    for r in runs.filter(pl.col("valid") & ~pl.col("is_warmup") & ~pl.col("is_control") & ~pl.col("is_reference")).iter_rows(named=True):
        index = json.loads(r["extra"] or "{}")
        if "index_build_s" in index:
            cells.setdefault((r["op"], r["pair"], r["variant"], r["parallelism"]), []).append(index)
    if not any("index_receive_s" in index for cell in cells.values() for index in cell):
        return ""
    out = [
        "", "## Index sent to the tasks", "",
        "`build`: building the index, with the common file also writing and mapping it, otherwise handing "
        "over its last chunk; `receive`: from the first received chunk to the checked file, of the slowest "
        "receiver; the two overlap. `copies`: copies of the index that left the worker that built it.",
        "",
        "| scenario | variant | P | build [s] | receive [s] | copies |", "|---|---|---|---|---|---|",
    ]
    order = {v: i for i, v in enumerate(VARIANT_ORDER)}
    for (op, pair, variant, p), cell in sorted(cells.items(), key=lambda c: (c[0][:2], order.get(c[0][2], 99), c[0][3])):
        def median(name: str) -> float | None:
            return pl.Series([index[name] for index in cell if name in index], dtype=pl.Float64).median()

        copies = sorted({index["index_network_copies"] for index in cell if "index_network_copies" in index})
        text = "-" if not copies else str(copies[0]) if len(copies) == 1 else f"{copies[0]}-{copies[-1]}"
        out.append(f"| {op} {pair} | {variant} | {p} | {_fmt(median('index_build_s'), '.3f')} | "
                   f"{_fmt(median('index_receive_s'), '.3f')} | {text} |")
    return "\n".join(out) + "\n"


def _plot(part: pl.DataFrame, op: str, pair: str, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6, 4), dpi=150, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    for variant, vpart in part.group_by("variant", maintain_order=True):
        variant = variant[0]
        color, marker = VARIANT_STYLE.get(variant, ("#6250d6", "D"))
        pts = vpart.filter(pl.col("median_s").is_not_null()).sort("parallelism")
        if pts.is_empty():
            continue
        xs, ys = pts["parallelism"].to_list(), pts["median_s"].to_list()
        ax.plot(xs, ys, color=color, linewidth=2, zorder=2)
        for x, y, smt in zip(xs, ys, pts["smt"].to_list()):
            ax.plot(
                [x], [y], marker=marker, markersize=8, color=color, linestyle="none", zorder=3,
                markerfacecolor=SURFACE if smt else color, markeredgewidth=1.8,
            )
    handles = [
        Line2D([], [], color=c, marker=m, markersize=8, linewidth=2, label=v)
        for v, (c, m) in VARIANT_STYLE.items()
        if v in part["variant"].to_list()
    ]
    handles.append(
        Line2D([], [], color=INK_MUTED, marker="o", markersize=8, linestyle="none",
               markerfacecolor=SURFACE, label="SMT siblings used")
    )
    ax.legend(handles=handles, frameon=False, labelcolor=INK_MUTED, fontsize=9)
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8], labels=["1", "2", "4", "8"])
    ax.minorticks_off()
    ax.set_ylim(bottom=0)
    ax.set_xlabel("parallelism P", color=INK_MUTED)
    ax.set_ylabel("median t_total [s]", color=INK_MUTED)
    ax.set_title(f"{op} {pair}", color=INK, loc="left", fontsize=11)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK_MUTED)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def write_report(series_dir: Path) -> list[Path]:
    """Write summary.md, summary.csv and plots/<op>_<pair>.png; return the list of files."""
    runs = load_runs(series_dir)
    summary = summarize(runs)
    md, csv = series_dir / "summary.md", series_dir / "summary.csv"
    md.write_text(_markdown(summary) + index_section(runs), encoding="utf-8")
    summary.write_csv(csv)
    plots = series_dir / "plots"
    plots.mkdir(exist_ok=True)
    written = [md, csv]
    for (op, pair), part in summary.group_by(["op", "pair"], maintain_order=True):
        path = plots / f"{op}_{pair}.png"
        _plot(part, op, pair, path)
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bench.report", description="Median table and time-vs-P plots for a series.")
    ap.add_argument("series_dir", type=Path, help="series directory (with runs.parquet or runs.jsonl)")
    args = ap.parse_args(argv)
    for path in write_report(args.series_dir):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
