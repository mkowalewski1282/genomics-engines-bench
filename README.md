# genomics-engines-bench

A benchmark procedure for genomic interval operations (overlap, nearest, coverage, merge,
subtract) on four engines at equal CPU budgets:

- [polars-bio](https://github.com/biodatageeks/polars-bio) 0.37, one process with P threads;
- [Apache Ballista](https://datafusion.apache.org/ballista/) 55, a scheduler and P executors
  ([ballista-genomics](https://github.com/mkowalewski1282/ballista-genomics));
- [Sail](https://github.com/lakehq/sail) 0.7, one local-cluster server with P workers, driven from
  PySpark ([sail-genomics](https://github.com/mkowalewski1282/sail-genomics));
- [datafusion-distributed](https://github.com/datafusion-contrib/datafusion-distributed) 5.0, P worker
  processes, the client is the coordinator
  ([datafusion-distributed-genomics](https://github.com/mkowalewski1282/datafusion-distributed-genomics)).

Ballista, Sail and datafusion-distributed compute with the same code:
[genomics-interval-kernels](https://github.com/mkowalewski1282/genomics-interval-kernels) (the
interval algorithms of polars-bio, the index built once per query, the planning of an operation,
the row count and checksum of result mode A), pinned to the same commit in every submodule - the
preflight checks it. Ballista and datafusion-distributed run the kernels as nodes of their distributed
plans, Sail inside its `mapInArrow` tasks through the native module of sail-genomics.

The repository contains the `bench/` tool (orchestrator, runners, validity rules, report) and its
tests. The three engine repositories are git submodules under `engines/`; their own READMEs describe
how each engine runs a query:
[ballista-genomics/README.md](https://github.com/mkowalewski1282/ballista-genomics/blob/main/README.md),
[sail-genomics/README.md](https://github.com/mkowalewski1282/sail-genomics/blob/main/README.md) and
[datafusion-distributed-genomics/README.md](https://github.com/mkowalewski1282/datafusion-distributed-genomics/blob/main/README.md).

The tool runs on Linux only: it pins processes with `taskset` and reads the CPU topology from
`/sys/devices/system/cpu`.

The data is databio-8p, the interval datasets of the polars-bio benchmark (polars-bio-bench):
nine datasets with the identifiers 0-8 (for example 2 = `exons`, 7 = `ex-anno`), each stored as 8
Parquet files with the columns `contig`, `pos_start`, `pos_end` (0-based, half-open). A pair `a-b`
means df1 = dataset a and df2 = dataset b. `bench/data/download.py` downloads the `databio-8p.zip`
archive (about 1.2 GB) from the Google Drive location polars-bio-bench uses and checks the files
and the row counts.

## What it measures

The independent variable is the parallelism P: the number of CPUs an engine may use. At every P
all engines get the same CPUs, and the tool measures the wall time of one operation on one
pair of datasets (`t_total_s`, from the start of the client to the checked result).

| Engine | Processes at parallelism P | Task slots | CPUs |
|---|---|---|---|
| polars-bio | 1 process, P threads (`POLARS_MAX_THREADS = P`, `target_partitions = P`) | P threads | the P CPUs of the block |
| Ballista | scheduler + client, and P executors (`ballista_node executor`) | 1 slot per executor (`--concurrent-tasks 1`) | scheduler and client on the system core; each executor pinned to one of the P CPUs |
| Sail | 1 server process (local-cluster) with P workers; the PySpark runner is a separate process | 1 slot per worker, `DEFAULT_PARALLELISM = P` | the server pinned to the P CPUs; the runner on the system core |
| datafusion-distributed | P workers (`dfd_worker`) and the client (`dfd_bench_client`), which is the coordinator | no limit; the client sends worker k the tasks k, k + P, ... (one each, two at P = 1) | each worker pinned to one of the P CPUs; the client on the system core |

Three details of the equal-resources rule:

- Ballista runs with `BIO_TARGET_PARTITIONS = max(P, 2)`. The Ballista binaries reject fewer than
  2 partitions (a bound from the plans with a hash shuffle by chromosome; the current plans split
  the probe input into equal row ranges and would work at 1, but the bound is kept). At P = 1 the
  only executor therefore computes 2 partitions one after the other on its single CPU.
- datafusion-distributed runs with `BIO_TARGET_PARTITIONS = max(P, 2)` too: it computes a stage of a
  single task in the client, not on a worker. At P = 1 the only worker gets both tasks at once and they
  take turns on its CPU.
- The orchestrator, the Ballista scheduler and the clients (`bench_client`, `dfd_bench_client`,
  `bench.runners.sail_runner`) run on the system core, so they do not compete with the engine's CPUs.
  One of them does a part of an operation there: `dfd_bench_client` computes the last phase of merge
  ("Engine differences" below).

### CPU layout

The layout is derived from the topology and from the affinity mask of the process:

1. The first physical core (all its threads) is the system core.
2. The CPUs for P are taken from the other cores: first the first thread of every core, then the
   second threads (SMT siblings).
3. A P that needs a second thread of a core uses SMT. Such points have `smt = true` in the results,
   a trailing `*` in the P column of `summary.md` and hollow markers in the plots.
4. A P above the number of available CPUs is not an error: its rows are recorded as
   `skipped: P exceeds available CPUs` and the series continues (the 4-vCPU GitHub runners reach
   P = 2).

On the validation laptop (6 cores, 12 threads; core 0 = CPUs 0 and 1) the blocks get:

| P | CPUs | SMT |
|---|---|---|
| 1 | 2 | no |
| 2 | 2, 4 | no |
| 4 | 2, 4, 6, 8 | no |
| 8 | 2, 4, 6, 8, 10, 3, 5, 7 | yes (3, 5, 7 are siblings of 2, 4, 6) |

## Processes and CPUs at P

The diagrams show polars-bio and the three engines on the validation laptop. Every node is a real
process; the label is its binary or module name and the CPUs it is pinned to.

### P = 4

```mermaid
flowchart LR
    subgraph PB["polars-bio"]
        direction LR
        pb_o["bench.orchestrator<br/>CPUs 0,1"] --> pb_r["bench.runners.polars_bio_runner<br/>4 threads, CPUs 2,4,6,8"]
    end
    subgraph BA["Ballista"]
        direction LR
        ba_o["bench.orchestrator<br/>CPUs 0,1"] --> ba_c["bench_client<br/>CPUs 0,1"]
        ba_c --> ba_s["ballista_node scheduler<br/>CPUs 0,1"]
        ba_s --> ba_e1["ballista_node executor 1<br/>CPU 2"]
        ba_s --> ba_e2["ballista_node executor 2<br/>CPU 4"]
        ba_s --> ba_e3["ballista_node executor 3<br/>CPU 6"]
        ba_s --> ba_e4["ballista_node executor 4<br/>CPU 8"]
    end
    subgraph SA["Sail"]
        direction LR
        sa_o["bench.orchestrator<br/>CPUs 0,1"] --> sa_r["bench.runners.sail_runner<br/>CPUs 0,1"]
        sa_r -->|"Spark Connect"| sa_s["bench.runners.sail_server<br/>4 workers x 1 slot, CPUs 2,4,6,8"]
    end
    subgraph DF["datafusion-distributed"]
        direction LR
        df_o["bench.orchestrator<br/>CPUs 0,1"] --> df_c["dfd_bench_client (coordinator)<br/>CPUs 0,1"]
        df_c --> df_w1["dfd_worker 1<br/>CPU 2"]
        df_c --> df_w2["dfd_worker 2<br/>CPU 4"]
        df_c --> df_w3["dfd_worker 3<br/>CPU 6"]
        df_c --> df_w4["dfd_worker 4<br/>CPU 8"]
    end
```

### P = 8 (SMT)

```mermaid
flowchart LR
    subgraph PB["polars-bio"]
        direction LR
        pb_o["bench.orchestrator<br/>CPUs 0,1"] --> pb_r["bench.runners.polars_bio_runner<br/>8 threads, CPUs 2,4,6,8,10 and SMT 3,5,7"]
    end
    subgraph BA["Ballista"]
        direction LR
        ba_o["bench.orchestrator<br/>CPUs 0,1"] --> ba_c["bench_client<br/>CPUs 0,1"]
        ba_c --> ba_s["ballista_node scheduler<br/>CPUs 0,1"]
        ba_s --> ba_e1["ballista_node executor 1<br/>CPU 2"]
        ba_s --> ba_e2["ballista_node executor 2<br/>CPU 4"]
        ba_s --> ba_e3["ballista_node executor 3<br/>CPU 6"]
        ba_s --> ba_e4["ballista_node executor 4<br/>CPU 8"]
        ba_s --> ba_e5["ballista_node executor 5<br/>CPU 10"]
        ba_s --> ba_e6["ballista_node executor 6<br/>CPU 3 (SMT)"]
        ba_s --> ba_e7["ballista_node executor 7<br/>CPU 5 (SMT)"]
        ba_s --> ba_e8["ballista_node executor 8<br/>CPU 7 (SMT)"]
    end
    subgraph SA["Sail"]
        direction LR
        sa_o["bench.orchestrator<br/>CPUs 0,1"] --> sa_r["bench.runners.sail_runner<br/>CPUs 0,1"]
        sa_r -->|"Spark Connect"| sa_s["bench.runners.sail_server<br/>8 workers x 1 slot, CPUs 2,4,6,8,10 and SMT 3,5,7"]
    end
    subgraph DF["datafusion-distributed"]
        direction LR
        df_o["bench.orchestrator<br/>CPUs 0,1"] --> df_c["dfd_bench_client (coordinator)<br/>CPUs 0,1"]
        df_c --> df_w1["dfd_worker 1<br/>CPU 2"]
        df_c --> df_w2["dfd_worker 2<br/>CPU 4"]
        df_c --> df_w3["dfd_worker 3<br/>CPU 6"]
        df_c --> df_w4["dfd_worker 4<br/>CPU 8"]
        df_c --> df_w5["dfd_worker 5<br/>CPU 10"]
        df_c --> df_w6["dfd_worker 6<br/>CPU 3 (SMT)"]
        df_c --> df_w7["dfd_worker 7<br/>CPU 5 (SMT)"]
        df_c --> df_w8["dfd_worker 8<br/>CPU 7 (SMT)"]
    end
```

## Quick start

Requirements are listed [below](#requirements). The commands run from the repository root.

```bash
git clone --recursive https://github.com/mkowalewski1282/genomics-engines-bench
cd genomics-engines-bench
./setup.sh
```

`setup.sh` initialises the submodules, creates the Python environment (`uv sync --locked`, which
also builds the native module of sail-genomics in release mode: a cold build compiles DataFusion
and takes about 30-40 minutes on 4 cores), builds the Ballista release binaries (`ballista_node`, `bench_client`; a cold build takes from about 15
minutes to over an hour and uses one build job by default, because linking needs several GB of
RAM) and those of datafusion-distributed (`dfd_worker`, `dfd_bench_client`; about as long), and downloads the databio-8p dataset into `~/bench_data` (or `$BENCH_DATA_ROOT`).

Then, with the machine idle and its swap empty (see [Run protocol](#run-protocol)):

```bash
# The four engines on 14 scenarios at P = 1, 4, 8, only computing the result: about 1.5 hours.
./run_series.sh

# The whole comparison: 31 scenarios at P = 1, 2, 4, 8, also writing the result to Parquet: 12-14.5 hours.
./run_series.sh full
```

Both print a checklist, run a smoke series first (every variant on three scenarios, about 15 minutes),
stop if an engine failed in it or gave a wrong result, run the comparison and write its report. The times are those of the validation laptop.
The result is the directory `bench/results/engines_preview/<timestamp>/` or
`bench/results/engines_compare/<timestamp>/`; start with its `summary.md`
([How to read summary.md](#how-to-read-summarymd)). The same by hand:

```bash
uv run python -m bench.orchestrator bench/conf/engines_compare_smoke.yaml
uv run python -m bench.orchestrator bench/conf/engines_preview.yaml     # or engines_compare.yaml
uv run python -m bench.report bench/results/engines_preview/<timestamp>
```

### On another machine

The configurations are set up for the validation laptop (6 cores, 5 GB of RAM for WSL2):

- **CPUs.** A P above the number of CPUs outside the first core is recorded as skipped. For more CPUs add
  values to `parallelism` in the configuration. No series was run above P = 8 yet. Every dataset has 8
  files and Sail splits its input by whole files, so above P = 8 some of its workers would have no work.
- **Memory.** Three cells of `engines_compare.yaml` are skipped because they do not fit in 5 GB: overlap 7-8
  at P = 8 for `polars_bio`, `polars_bio_parquet` and `sail_right`. With 16 GB or more delete their entries
  from `skip` (in `engines_preview.yaml` the one of `polars_bio`); a run that still does not fit is stopped and
  recorded as invalid, and the series goes on.
- **Other users and programs.** The swap counters are those of the whole system and the control runs
  measure its load, so a series on a shared machine loses runs and blocks to other people's work.
- **What to keep.** `run_series.sh` writes the processor and the memory of the machine to `machine.txt`
  in the directory of the series. To pass the results on, send that directory without `logs/`.

### The orchestrator and the other series

Options of the orchestrator: `--data-root DIR` (the parent of `databio-8p`; default
`$BENCH_DATA_ROOT` or `~/bench_data`), `--results-dir DIR` (default `bench/results`) and
`--ballista-profile {release,debug}` (default `release`; a measurement uses release builds).
Every series writes to `<results-dir>/<series>/<YYYYmmdd-HHMMSS>/`: `runs.jsonl` and
`runs.parquet` (one row per run), `env.json`, `logs/`, `explain/` (Ballista `EXPLAIN ANALYZE`
outputs, where the configuration asks for them), and after `bench.report` also `summary.md`,
`summary.csv` and `plots/<op>_<pair>.png`.

Other series in `bench/conf/`: `smoke.yaml` (polars-bio, Ballista and Sail at P = 1 and 2 on the
smallest pair, every result delivered and checked), `scaling.yaml` (the same three at P = 1, 2, 4, 8 on
10 scenarios, about 1.5 hours: the first series, before the shared kernels), `control_noise.yaml` (the
control run measured 20 times in a row, evaluated with
`uv run python -m bench.control_noise bench/results/control-noise/<timestamp>`) and
`broadcast_check.yaml` (nearest and coverage on Ballista at P = 1, 2, 4, 8: completion under the
512 MiB gRPC message limit and peak memory; written for the in-plan broadcast of the indexed table,
which ballista-genomics no longer has - task plans carry no data, and `broadcast_bytes` stays null).

### Index-once series

`bench/conf/index_once.yaml` compares polars-bio with ballista-genomics running every operation in
one stage over P equal row ranges of the probe input, with the index of the other input built
once per query (the two-phase merge for merge). Scenarios: the operations and pairs of the
polars-bio benchmark - overlap, nearest and coverage on 1-2, 2-1, 3-7, 7-3, 7-8, 8-7, subtract on
the same pairs and 5-1, merge on datasets 5, 1, 2, 3, 7, 8 (31 scenarios); P = 1, 2, 4, 8. The
Ballista variants differ only in the environment of all their processes and of the client
(`VARIANT_ENV` in `bench/config.py`):

| Variant | `BIO_INDEX_MODE` | `BIO_OVERLAP_INDEX_SIDE` | Meaning |
|---|---|---|---|
| `ballista` | `shared` | `smaller` | one task builds the index into a file, every executor maps it; overlap indexes the input with fewer rows |
| `ballista_local` | `local` | `smaller` | every executor process builds the index itself |
| `ballista_right` | `shared` | `right` | overlap always indexes df2, as polars-bio does; run for overlap only (the `skip` entries of the configuration give the reason for the other cells) |

The series runs in result mode A: the warm-up run of every scenario in every block checks the row
count and the checksum against the polars-bio reference, the measured runs only count rows (the
result stays with the engine), and a scenario whose warm-up run is invalid has its measured runs
of the block invalidated too. Before the first run the orchestrator checks that `bench_client`
uses the COITree variant of the polars-bio wheel (`avx` on x86_64): a `RUSTFLAGS` in the build
environment would override `.cargo/config.toml` and give the slower basic variant. The variant
and the Ballista settings reported by `bench_client --version-info` are recorded in
`engine_versions`. A series measured for the thesis follows the [Run protocol](#run-protocol)
(idle machine, no swap: a run with swap is invalid).

### Preview of the engines comparison

`bench/conf/engines_preview.yaml` runs `polars_bio`, `ballista`, `sail` and `datafusion_distributed` with
the settings of the [engines comparison](#engines-comparison-series) on 14 of its scenarios (the larger
inputs) at P = 1, 4, 8, three rounds, endpoint "compute" only: about 1.5 hours for a first picture of all
engines measured together. Its results are not meant for the thesis.

### Index-broadcast series

`bench/conf/index_broadcast.yaml` measures what it costs to send the index to the tasks instead of
sharing a file, in datafusion-distributed, on overlap, nearest, coverage and subtract of the pairs 7-8,
8-7, 3-7 and 7-3 at P = 2, 4, 8 (merge has no index):

| Variant | `BIO_INDEX_MODE` | Meaning |
|---|---|---|
| `datafusion_distributed` | `shared` | the first task builds the index into a file in a directory common to all workers; the others map it |
| `datafusion_distributed_broadcast` | `broadcast` | a task of its own on worker 1 builds the index and hands it in chunks to the probe tasks; one of them writes them to a file, the others map it: one copy per machine |
| `datafusion_distributed_broadcast_hosts` | `broadcast` | the same with every worker counted as a host of its own (`dfd_worker --host`): one copy per worker, P - 1 of them over the loopback network |

The clock stops after the last summary row; the client then has the number of rows, and the result is
written nowhere (result mode A). On one machine the workers have a common directory anyway, so the
broadcast has nothing to win here: the series gives its price, and the mode is meant for a cluster whose
hosts share no file system. The first of the two variants gives the price of the mechanism alone: the
task that writes the file is the one that asks first, usually on the worker that built the index, where it
gets the chunks in memory. The second one stands for a cluster of P hosts, with the difference that the
copies share one memory and the loopback interface. All copies come from one worker on one CPU, over
connections with the flow control datafusion-distributed 5.0 sets between workers (2 MB in flight per
stream, 5 MB per connection), so its time grows with P. Neither is in the common series.

Every run records in `extra`, and `summary.md` shows per cell (section "Index sent to the tasks"):

- `index_build_s`: for `shared` building, writing and mapping the index; for `broadcast` building it and
  handing over its last chunk;
- `index_receive_s`: from the first received chunk to the checked file, partly at the same time as the
  above; with several copies the slowest one;
- `index_network_copies`: how many copies went to another worker than the one that built the index: P - 1
  in `..._hosts`; in `datafusion_distributed_broadcast` usually 0, and 1 in a run in which a task of
  another worker asked first (the report shows the range).

```bash
uv run python -m bench.orchestrator bench/conf/index_broadcast.yaml \
    --swap-reset "sudo -n /usr/local/sbin/reset-swap"
uv run python -m bench.report bench/results/index_broadcast/<timestamp>
```

### Result-delivery variants

In result mode A the `ballista` variants leave the result on the executors: the client gets one
row count per task, so their time covers the computation, not the delivery of the rows, while
the polars-bio runner takes every batch of its result into Python. Two variants deliver every
row of the `ballista` engine's result to the client (result mode stream of ballista-genomics:
every task of the last stage sends its batches over Arrow Flight while it computes, uncompressed
and without disk; `VARIANT_DELIVERY` in `bench/config.py`):

| Variant | Environment | Receiver | Command |
|---|---|---|---|
| `ballista_flight_py` | as `ballista` | a Flight server in a Python process takes the batches in a loop, as the polars-bio runner does | `python -m bench.runners.ballista_flight_runner --result-mode count\|checksum --bench-client …`, which runs `bench_client --result-mode stream-* --stream-to …` |
| `ballista_flight_rs` | as `ballista` | `bench_client`'s built-in Flight server (Rust) | `bench_client --result-mode stream-count\|stream-checksum` |

The Python receiver runs with `ARROW_DEFAULT_MEMORY_POOL=system` and `MALLOC_ARENA_MAX=2`
(`PYTHON_RECEIVER_ENV` in `bench/engines.py`, recorded with the run): with the default allocators
it kept up to 1.9 GB of freed buffers at P = 8. The contig columns arrive as `string` (offsets and
bytes): ballista-genomics sends view columns that way, a third fewer bytes than the `string_view`
the kernels produce and polars-bio hands to its runner. Both receivers run on the system core, as the client of `ballista` does (polars-bio takes its
result on the block's P CPUs). The measured runs count the received rows, the warm-up runs
checksum them on the receiver's side, and every run checks the received rows against the rows the
tasks report. Time runs from sending the query to the later of the last received batch and the
end of the Ballista query, on bench_client's monotonic clock; `phases.last_batch_s` is the last
received batch. The two receivers differ in more than the language: bench_client's server has
fixed HTTP/2 windows (8 MiB per stream, 1 MiB frames, ballista-genomics TECHNICAL.md), pyarrow's
gRPC server sizes its windows itself, so `ballista_flight_py` − `ballista_flight_rs` is not only
the cost of Python. The flight variants
need `result_mode: a` (a "full" series is a configuration error), and have no EXPLAIN ANALYZE pass
(their plan is that of `ballista` but for its top node).

### Result-delivery series

`bench/conf/result_delivery.yaml` runs the 31 scenarios of the index-once series with
`polars_bio`, `ballista` (result mode A), `ballista_flight_py` and `ballista_flight_rs` at
P = 1, 2, 4, 8 (polars-bio overlap 7-8 at P = 8 is skipped, as in index_once). `polars_bio`
against `ballista_flight_py` compares "compute and deliver every row to Python" on both sides;
`ballista_flight_rs` shows the engine and the transport without Python; a flight variant minus
`ballista` is the cost of delivery. About 3300 runs, 5-6 hours (index_once: 2808 runs in
3 h 44 min). Before it, a short run of the flight variants on the largest result and on empty
partitions (`bench/conf/result_delivery_smoke.yaml`, 10-15 minutes) checks that every run is
valid and nothing swaps. Both follow the [Run protocol](#run-protocol), with release binaries:

```bash
cd engines/ballista-genomics && CARGO_BUILD_JOBS=1 cargo build --release --bins && cd ../..
uv run python -m bench.orchestrator bench/conf/result_delivery_smoke.yaml
uv run python -m bench.orchestrator bench/conf/result_delivery.yaml
uv run python -m bench.report bench/results/result_delivery/<timestamp>
```

### Engines comparison series

`bench/conf/engines_compare.yaml` runs the 31 scenarios of the index-once series with
polars-bio, Ballista, Sail and datafusion-distributed, the three engines on the same kernels, at P = 1, 2, 4, 8 in result
mode A, with two endpoints of the measurement (since 2026-12-21): `compute` (the row count) and
`write Parquet`. The delivery endpoints are measured by `bench/conf/result_delivery.yaml` and
by series that name their variants (`VARIANT_ENDPOINT` in `bench/config.py`, the `endpoint`
column of `summary.md`):

| Endpoint | Variants | Where the clock stops | What the client has after the run |
|---|---|---|---|
| compute | `ballista`, `sail`, `sail_right`, `datafusion_distributed` | every task has computed its part of the result and returned one row `{rows, checksum}` | the row count (and in the warm-up the checksum) of the result; no row of the result left the engine (in datafusion-distributed the last phase of merge, and so its result, is in the client's process) |
| deliver to Python | `ballista_flight_py`, `sail_flight_py`, `sail_stream_py` | the last row of the result has reached the Python client process | the row count (checksum in the warm-up); every row passed through the client and was released |
| deliver to Rust | `ballista_flight_rs` | the last row has reached bench_client's Rust receiver | as above, in Rust |
| both, in-process | `polars_bio` | the last result batch has passed through the runner's Python process | as above: polars-bio computes in the client's own process, so its batches reach Python without a copy |
| write Parquet | `polars_bio_parquet`, `ballista_parquet`, `sail_parquet`, `datafusion_distributed_parquet` | every result file is closed (footer written; its pages may still be in the page cache) | Parquet files with every row of the result, in a directory of its own per run; the program holds nothing of the result; the runner reports the rows. `sync` right after the clock gives the time to the disk (`sync_s`; `to disk` in `summary.md`) |

No variant keeps the result after the run: the result of the largest scenarios (overlap 7-8 and
8-7: 307 M rows, about 10 GB) does not fit in the memory of the validation machine. The
`compute` endpoint measures the engine itself; the delivery endpoints add the transport of every
row to the user's program. Sail has no Rust client (its query holds a Python function built by
the PySpark client).

Since genomics-interval-kernels c50977d (2026-12-04) subtract reads the union of df2's intervals
(sorted, merged with the touching rule of `strict`) instead of querying a tree of the raw intervals
and sorting the hits for every probe row: the same results, subtract faster in both engines
(orientational A/B at P = 4: subtract 7-8 and 8-7 about 3-4 times, 5-1 by 24-38%, the other
subtract scenarios by 10-40%). Subtract times of series before it are not comparable with later
ones.

**Write Parquet.** Every task of Ballista, Sail and datafusion-distributed writes its part of the
result to its own file
`part-<task>-<partition>.parquet` with the node of genomics-interval-kernels (`ResultParquetExec`:
the Parquet writer of arrow-rs, fed the result batches as they come, the file closed before the
task returns its summary row); polars-bio writes through DataFusion's writer (`write_parquet` of
the DataFrame it returns), at least P files in parallel. The settings are the same in all four:
snappy, row groups of 1,048,576 rows, dictionary encoding, DataFusion's page and statistics
defaults, the Arrow schema kept in the file's metadata (settings trial of 2026-12-21: zstd(1) gave
files only 11% smaller, uncompressed 5% larger than snappy). The library is the same (`parquet`
of arrow-rs), in version 59.3.2 in the engines and 58.1.0 in polars-bio (datafusion-python 53).
One difference stays: DataFusion's writer encodes the columns of a file in parallel
(`allow_single_file_parallelism`, its default, which polars-bio's `write_parquet` does not let
the caller change), within the P CPUs of the run, while a task of the three engines encodes its
file on its own thread (for merge in datafusion-distributed that is a thread of the client, on the
system core). The files go to `output_dir` (configuration key, default
`~/bench_output`; outside the repository, never on a tmpfs - the preflight checks the mount
table): the orchestrator gives every run an
empty directory of its own (`<output_dir>/<series>-<time>/run-NNNNN`), reads the footers after
the clock in a process of its own (rows - they must equal the runner's -, files, bytes, the Parquet
schema; a file without a footer makes the run invalid; in the warm-up also the checksum of the
rows read back), and removes the directory, also after a killed run. The preflight refuses an `output_dir` with files left by a
killed series or with less than `OUTPUT_MIN_FREE_BYTES` free (`bench/preflight.py`), and warns when
`/mnt/c` (WSL's disk grows there) is short of space. Smoke: `bench/conf/endpoints_smoke.yaml`;
memory and disk trial of datafusion-distributed: `bench/conf/datafusion_distributed_memory.yaml`
(2026-12-23: every cell fits, without swap; the largest `peak_pss_sum` 0.77 GiB, and 1.78 GiB in the
smoke run of every scenario, nearest 7-8 at P = 4); of the other engines:
`bench/conf/parquet_memory.yaml` (2026-12-22: Ballista and Sail fit every
cell of the largest results at P = 1, 4, 8; 1.11 GiB of files per run at most, Dirty + Writeback
up to about 0.4 GiB; polars-bio overlap 7-8 at P = 8 does not fit in 5 GB and is skipped; at P = 4
its warm-up swapped out 0.8 MB once - the cell runs, and a warm-up that swaps leaves it without a
valid run, as for every scenario in result mode A). The size
of the files depends on the order of the result rows, which the engines and polars-bio produce
differently (overlap 7-8: polars-bio 838 MiB, the engines 1131 MiB - another indexed side;
subtract 5-1: 143 against 455 MiB - another algorithm) with the same writer settings.

The Sail variants (`SAIL_VARIANTS` and `VARIANT_DELIVERY` in `bench/config.py`) differ in
arguments of the client runner (`bench/runners/sail_runner.py`), not in an environment:

| Variant | Indexed side of overlap | Result | Counterpart |
|---|---|---|---|
| `sail` | the input with fewer rows (`--overlap-side smaller`) | result mode A: one row `{rows, checksum}` per task | `ballista` |
| `sail_right` | df2 (`--overlap-side right`), as polars-bio; overlap only | as `sail` | `ballista_right` |
| `sail_stream_py` | as `sail` | every row streamed to the runner over Spark Connect (`--stream`): counted, in the warm-up checksummed, table by table | `ballista_flight_py` |
| `sail_flight_py` | as `sail` | every row sent by the tasks over Arrow Flight to the runner's receiver (`--flight`; the transport of genomics-interval-kernels and the receiver of `ballista_flight_py`): counted, in the warm-up checksummed, batch by batch; Sail gets one summary row per task | `ballista_flight_py` |

The series has `polars_bio`, `ballista`, `sail`, `sail_right`, `datafusion_distributed`,
`polars_bio_parquet`, `ballista_parquet`, `sail_parquet` and `datafusion_distributed_parquet`:
`ballista`, `sail` and `datafusion_distributed` are three engines computing with the same kernels, the
write Parquet variants the same engines writing the whole result with the same writer. (Until 2026-12-21 the series had the delivery variants instead of the write
Parquet ones: `ballista_flight_py` against `sail_flight_py` compares "compute and deliver every
row to Python" with the same transport, and `sail_stream_py` shows Sail's own delivery over Spark
Connect.) About 6800 runs, 12-14.5 hours; `--variants a,b,...`
runs a part of a series (recorded in its `env.json`). Before it,
`bench/conf/engines_compare_smoke.yaml` (every variant, three scenarios, P = 1 and 4, about 13
minutes) checks that every engine works, and `bench/conf/datafusion_distributed_smoke.yaml` every scenario of
the newest engine. All follow the [Run protocol](#run-protocol), with release builds of every engine:

```bash
cd engines/ballista-genomics && CARGO_BUILD_JOBS=1 cargo build --release --bins && cd ../..
cd engines/datafusion-distributed-genomics && CARGO_BUILD_JOBS=1 cargo build --release --bins && cd ../..
CARGO_BUILD_JOBS=1 uv sync --locked
uv run python -m bench.orchestrator bench/conf/engines_compare_smoke.yaml
uv run python -m bench.orchestrator bench/conf/endpoints_smoke.yaml
uv run python -m bench.orchestrator bench/conf/datafusion_distributed_smoke.yaml
uv run python -m bench.orchestrator bench/conf/engines_compare.yaml
uv run python -m bench.report bench/results/engines_compare/<timestamp>
```

The Sail server (`bench/runners/sail_server.py`) preloads the task functions and the native
module of sail-genomics; neither polars-bio nor polars is loaded in it. The runner loads the
native module before the clock as well. In result mode A a Sail run reports `extra.tasks` (the
rows of the tasks; merge returns one row, from its final task); a `sail_stream_py` run reports
`phases.last_batch_s`, `extra.tables` and `extra.median_table_rows`; every Sail run reports
`extra.kernels_source`. A `sail_flight_py` run reports `extra.transport = "flight"`,
`extra.streams` and `extra.tasks`. `sail_stream_py` and `sail_flight_py` run their receiver with
the allocator settings of `ballista_flight_py` (`PYTHON_RECEIVER_ENV`).

**Parts of the input in Sail.** Ballista splits the probe input into P equal row ranges; Sail
splits it into groups of whole files by bytes. On databio-8p (8 equal files per dataset) Sail
makes P equal parts at every P except for the two smallest datasets (probe of 2026-12-03, Sail
0.7.3): dataset 1 (fBrain-DS14718, 1.7 MB) is read by 2 tasks at P = 4 and 8, dataset 2 (exons,
3.8 MB) by 4 tasks at P = 8. The scenarios that probe them - nearest, coverage and subtract on
1-2 and 2-1, merge 1 and 2, overlap 1-2 and 2-1 (overlap probes the larger input, exons; with
`sail_right` overlap 1-2 probes fBrain) - run on fewer than P tasks in Sail at those P.

**Engine differences.** The engines run the same kernels from the same commit; around them Ballista
and Sail differ in (sail-genomics TECHNICAL.md, "Differences from ballista-genomics"):

- the batches: both engines feed the kernels 8,192-row batches (Sail's 65,536-row batches are
  pushed through the kernels in slices), but in mode `rows` Sail coalesces the result to
  65,536-row tables (Sail passes the batches of a map function to Spark Connect as they are),
  while Ballista streams the kernels' batches as they come;
- chromosome strings: `Utf8` in Sail (Sail converts view types before map functions),
  `Utf8View` in Ballista;
- the parts of the probe input (above), and P = 1: one task in Sail, two partitions on one
  executor in Ballista;
- the index: built in memory by the first task in Sail, built into a file and mapped by every
  executor in Ballista (index mode `shared`); its build time is reported only for Ballista
  (`extra.index_build_s`);
- merge phase 2: a full sort of the partial results in Sail (Sail drops a sort placed before a
  map function), a k-way merge of the sorted parts in Ballista;
- planning: in every Sail task, once on the Ballista scheduler;
- delivery of the result (`sail_stream_py` vs `ballista_flight_py`): Ballista's tasks send their
  batches over Arrow Flight, whose flow control holds a task back when the receiver is slower;
  Sail passes the output of a map function to Spark Connect without such backpressure, so its
  server holds every row produced and not yet delivered, and Spark Connect delivered about
  2.5 M rows/s to the Python runner (subtract 5-1, 50.5 M rows: about 19 s in the stream against
  about 2.4 s for `ballista_flight_py`). The two overlap scenarios with 307 M result rows
  (7-8, 8-7, about 10 GB) therefore do not fit in the server's memory and are skipped for
  `sail_stream_py` (probe of 2026-12-03: the server grew by 180-800 MB/s at P = 1-8, also with
  a plain map function without the native module).
  `sail_flight_py` bypasses that path: its tasks send their batches over Arrow Flight with the
  transport `ballista_flight_py` uses (genomics-interval-kernels, `flight_stream`), with flow
  control, so it runs every scenario, overlap 7-8 and 8-7 included.

datafusion-distributed shares with Ballista the plans, the codecs, the split of the probe input, the
index file mapped by every process and the strings (`Utf8View`), and differs in:

- **the last phase of merge runs in the client's process on the system core, that is outside the P
  CPUs of the block, and may overlap in time with the first phase**; in Ballista it is a task of one
  of the P executors. There is no setting for it in datafusion-distributed 5.0. It matters most
  where the first phase leaves many rows (merge of dataset 5: 1.63 M result rows): in a trial of
  2026-12-23 the client used 0.40 s of CPU time in a query of 4.63 s at P = 1 and 0.63 s in one of
  2.37 s at P = 4, 7-9% on top of the P CPUs; for dataset 8 it was 0.05-0.06 s, about what starting the
  client takes. `summary.md` shows it as `client CPU`, with a note under every table of merge. In
  `datafusion_distributed_parquet` that phase also writes the result file of merge;
- planning runs in the client's process (in Ballista in the scheduler, on the same core). The
  connections are inside the time in both: this client connects to the workers, Ballista's to the
  scheduler and, for the rows of the result, to the executors;
- at P = 1 the two tasks are on the worker at the same time (in Ballista one after the other);
- the clock stops at the end of the result stream, which in datafusion-distributed comes after every
  worker has sent the metrics of its task;
- what tasks exchange (one row per task, the partial results of merge) goes over gRPC and is not
  written to files, so `shuffle_bytes` stays null.

## Run protocol

A series is a list of blocks, one per (engine, P). Each block follows the same protocol.

- **Reference.** Before the blocks, every scenario is run once on polars-bio with 1 partition. Its
  row count and checksum are the reference, and the result of every later run is compared with it.
  A run with a different row count or checksum is invalid.
- **An engine per scenario.** The scenarios of a block run in a random order derived from the
  seed. Each one gets a freshly started engine: a warm-up run (it checks the checksum), then its
  measured repeats one after another, then the engine stops. An engine keeps memory after a query
  (at P = 8 the executors of Ballista together 2.4-3.3 GiB, the Sail server 2.1-2.5 GiB), so a
  scenario run after others found less free memory than the same scenario run first: in the
  series of 2026-12-08, when the engine started once per block, the index build of Ballista
  nearest 7-8 at P = 8 took 5.0 s in its warm-up and 9.3-14 s in later rounds. Series before
  2026-12-11 started the engine once per block and ran the scenarios in interleaved rounds.
- **Warm-up.** The warm-up run of a scenario runs before its measured repeats. It is recorded but
  marked as warm-up and excluded from the medians.
- **Control run.** Before the block's engine starts and after it stops, the same control task runs
  (10 times by default): overlap 7-0 on polars-bio with 2 threads, pinned to both threads of the
  first non-system core (or to the first two CPUs outside the system core on a machine without
  SMT), independent of P. It measures the machine, not the engine: an engine keeps the memory of
  earlier queries (Ballista several GiB), and control runs next to it were consistently slower at
  the end of a block. If the medians of the valid control runs differ by more than the tolerance,
  the block is invalid (default tolerance 10%) and is repeated once; if the second attempt drifts
  too, it stays invalid. Fewer than half valid control runs at either end also invalidates the
  block.
- **Index directory of Ballista and datafusion-distributed.** In index modes `shared` and `broadcast` one process writes the index to a file
  that the others map (`BIO_INDEX_DIR`). The benchmark puts that directory on the tmpfs
  `/dev/shm` (in the block's temporary directory on a system without it), so the file stays in
  memory and never goes to disk. On ext4 the index file of nearest 7-8 (797 MB) was larger than
  the dirty pages the kernel lets wait for writeback, so its writing was throttled to the speed of
  the disk: 3-13 s of a query of 5-15 s on the validation laptop, for a file removed right after
  the query. Sail and polars-bio keep their index in the memory of their one process. The
  preflight refuses to start while index directories of a killed series are left on `/dev/shm`
  (they hold memory).
- **Settle time.** Every run is preceded by a pause (`settle_s`: 3 s in the shipped configurations,
  0 when a configuration leaves it out). It lets WSL2 return memory to the host. With it, the
  control-run noise was 1.8% (the control task measured 20 times in a row, 2026-10-10, validation
  laptop).
- **Swap.** A series starts only from empty swap (the preflight refuses to start otherwise). A run
  that increases `pswpout` or `pswpin` is invalid. With `--swap-reset COMMAND` the orchestrator
  empties swap with that command before the preflight and before every block (also a repeated
  one), while no engine of the series runs; on the validation laptop (WSL2)
  `--swap-reset "sudo -n /usr/local/sbin/reset-swap"`, a root-owned script allowed without a
  password that runs `swapoff` and `swapon` on the swap device. Without it, pages a block pushed to
  swap came back during the runs of later blocks and invalidated them (swap-in; 280 runs in the
  series of 2026-12-08). A failed reset is a series failure; the block still runs.
- **Smoke series** (`check_only: true` in their configurations) check the engines, not the times. Runs that are
  invalid only because of swap or the control runs keep their reason in the results and are listed at the
  end, but do not fail such a series. Many of them mean too little free memory for a measurement.
- **Memory guard and timeout.** A run is killed when available memory falls below 300 MiB or when
  it exceeds the time limit (`timeout_s`, 1200 s by default); it is recorded as invalid with the
  reason, the rest of its scenario in the block is skipped, and its engine is stopped at once.
- **Preflight.** Before the first run the tool checks that the data of every scenario is present,
  that the CPU topology can be read and leaves P = 1 and the two control-run CPUs outside the
  system core, that swap is empty, that `taskset` is installed and `pysail` can be imported (series
  with Sail), that the binaries of Ballista and datafusion-distributed exist and are newer than their
  sources (series with those engines), and that the engines run the same kernels: `bench_client
  --version-info`, `dfd_bench_client --version-info` and `sail_genomics._native.build_info()` report the same `kernels_source` = `git:<rev>` (never a
  local checkout of genomics-interval-kernels) and the same COITree variant, and the native module is a
  release build.

Only valid runs enter the medians of the report. The scaling series is 12 blocks x 80 runs = 960
runs plus 10 reference runs, about 1.5 hours; when every block repeats after control-run drift it
takes up to about 3 hours (the budget limit is 4 hours).

## Sail worker slots

Sail runs P workers with one task slot each. The choice was probed on Sail 0.7.3 (2026-11-16,
overlap 7-0, reference checksum `0x19f5668a8b28be3a`, 2761621 rows): the server pinned to P CPUs,
the runner on the system core, `DEFAULT_PARALLELISM = P`, `WORKER_INITIAL_COUNT = P`, a 300 s
limit. Single run per cell.

| P | slots | exit code | checksum ok | workers (log) | elapsed [s] |
|---|---|---|---|---|---|
| 1 | 1 | 0 | yes | 1 | 9.9 |
| 1 | 8 | 0 | yes | 1 | 7.0 |
| 2 | 1 | 0 | yes | 2 | 5.0 |
| 2 | 8 | 0 | yes | 2 | 4.8 |
| 4 | 1 | 0 | yes | 4 | 5.6 |
| 4 | 8 | 0 | yes | 4 | 3.9 |

In every cell the checksum was correct, the number of workers was exactly P and nothing hung, so
one slot per worker is honoured and the tool uses it. The probe exists because Sail 0.7.2
(early October 2026) sometimes started extra workers when the slot count was small, and a cap on
the worker count then made queries hang. The timings are from a single run and are not a result of
the procedure.

## Requirements

- Linux x86_64 (WSL2 works). The tool uses `taskset`, `/proc` and the sysfs CPU topology.
- [uv](https://docs.astral.sh/uv/) 0.12.x (CI uses 0.12.22): `pyproject.toml` sets
  `required-version = ">=0.12.22,<0.13"`. Python 3.12.15 (`.python-version`, installed by uv).
- [rustup](https://rustup.rs/): the Rust toolchain is pinned in the Ballista submodule
  (`rust-toolchain.toml`) and installed on the first `cargo` call.
- No `protoc`: the Ballista crates ship their generated protobuf code, and no build script in
  the dependency tree runs `protoc`.
- A C compiler and linker for the Rust crates (`build-essential` on Debian and Ubuntu).
- A processor with the instruction set of Intel Skylake without AVX-512 (AVX2; every AMD Zen has it): the
  engines are built for it, as the polars-bio wheel is.
- Disk: about 45 GB free. The builds, the Python environment and the dataset take up to about 25 GB, and the
  series that write Parquet start only with 20 GB free in `~/bench_output`.
- Network access for `setup.sh` (submodules, crates, the dataset).
- RAM: the validation series ran on a WSL2 laptop limited to 5 GB with editors and all other
  applications closed. Linking a Ballista binary needs several GB, hence one build job by default
  (`CARGO_BUILD_JOBS=N` raises it).

On a fresh Ubuntu (also in WSL2) the tools come from:

```bash
sudo apt install -y build-essential git curl
curl -LsSf https://astral.sh/uv/0.12.22/install.sh | sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
# then open a new terminal, so that uv and cargo are on PATH
```

Before a series: close editors and background applications, leave the machine idle, and start
from empty swap (`free -h` shows `Swap` used 0B). If it is not empty: on WSL2 run `wsl --shutdown`
in Windows (and limit memory with `memory=` in `.wslconfig`); on native Linux run
`sudo swapoff -a && sudo swapon -a`.

## How to read summary.md

`bench.report` writes one section per scenario (`## <op> <pair>`, or `## merge <dataset>`) with a
table:

| variant | endpoint | P | n valid | median [s] | min [s] | max [s] | speedup (self) | speedup vs polars-bio P=1 | client CPU [s] | peak RSS sum [MiB] | peak PSS sum [MiB] | to disk [s] | files [MiB] | Dirty+Writeback [MiB] | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| polars_bio | compute, in-process Python | 1 | 1 | 1.084 | 1.084 | 1.084 | 1.00 | 1.00 | - | 461 | 449 | - | - | - |  |
| ballista | compute | 1 | 1 | 1.068 | 1.068 | 1.068 | 1.00 | 1.01 | - | 382 | 342 | - | - | - |  |
| ballista | compute | 4 | 1 | 0.583 | 0.583 | 0.583 | 1.83 | 1.86 | - | 789 | 303 | - | - | - |  |
| sail | compute | 4 | 1 | 0.565 | 0.565 | 0.565 | - | 1.92 | - | 784 | 691 | - | - | - |  |

The rows above are abridged from a smoke series (nearest 3-7, one run per cell, 2026-12-11; the
other variants and P values are left out). They only show the shape of the table and are not
results (`client CPU` was not measured then). The memory columns of `ballista` at P = 4 show the difference between the two measures:
the scheduler and the four executors share pages (the `ballista_node` binary they all run, the
index file the executors map), which the sum of peak RSS counts once per process and the sum of
PSS once.

- `variant`: `polars_bio`, `ballista`, `ballista_local`, `ballista_right`, `ballista_flight_py`,
  `ballista_flight_rs`, `sail` or `datafusion_distributed` (the Ballista variants of the [index-once
  series](#index-once-series) differ only in their index settings, as do the two variants of the
  [index-broadcast series](#index-broadcast-series), the
  [result-delivery variants](#result-delivery-variants) in how the result reaches the client).
- `endpoint`: where the clock stops (`bench/config.py`, `VARIANT_ENDPOINT`).
- `P`: the parallelism. A trailing `*` marks a point whose CPUs include SMT siblings.
- `n valid`: the number of valid measured runs behind the median. Invalid runs are not counted.
- `median`, `min`, `max`: `t_total_s` in seconds over the valid runs.
- `speedup (self)`: the engine's median at P = 1 divided by its median at this P.
- `speedup vs polars-bio P=1`: the single-threaded polars-bio median divided by this row's median.
  Below 1.00 means slower than one polars-bio thread. The write Parquet variants are compared with
  `polars_bio_parquet` at P = 1, the others with `polars_bio`.
- `client CPU`: median over the valid runs of `extra.client_cpu_s`, the CPU time (user + system) of the
  client process and of the children it waited for, from its start to its end, start-up included. The
  clients of Ballista, Sail and datafusion-distributed run on the system core, outside the P CPUs; the
  client of polars-bio is the engine, so its value is the CPU time of the whole computation. It matters
  for merge: the client of datafusion-distributed computes the last phase, which in the other two engines
  is a task on the P CPUs. `-` for series measured before 2026-12-23.
- `to disk`, `files` (write Parquet only), `Dirty+Writeback`: medians over the valid runs of
  `t_total_s + sync_s` (the time until the files are on the disk), of the size of the result
  files in MiB, and of the peak of the system's `Dirty + Writeback` in MiB (below; sampled in
  every run, as PSS, and taken only from runs with at least 3 samples).
- `peak RSS sum`, `peak PSS sum`: medians over the valid runs of `peak_rss_sum` and
  `peak_pss_sum` in MiB (see [How to read the memory numbers](#how-to-read-the-memory-numbers)).
  The PSS median takes only runs with at least 3 samples (1 s or longer): a shorter run has only
  the sample taken as its runner starts. `-` for short runs and for series measured before PSS
  was sampled.
- `note`: filled only when a point has no valid run: the most common invalid reason, for example
  `skipped: P exceeds available CPUs`, `control drift 12%` or a checksum mismatch.

`summary.csv` has the same data in machine-readable form. `plots/<op>_<pair>.png` shows the median
time against P for every variant of the series; hollow markers are SMT points. The raw per-run data
(phases, peak memory, `shuffle_bytes`, `broadcast_bytes`, swap counters, invalid reasons) is in
`runs.parquet`.

## How to read the memory numbers

`runs.parquet` has two measures of the memory of a run, taken for the engine processes (Ballista:
the scheduler and the executors; Sail: the server; datafusion-distributed: the workers) and for the
runner.

- **Peak RSS** (`peak_rss` per process, `peak_rss_sum`, `base_rss`): the peak resident set of
  each process (`VmHWM`), reset before the run and kept exactly by the kernel. RSS counts every
  page a process has in memory, also the pages it shares with other processes, so the sum over
  processes counts a shared page once per process. All Ballista processes run the same
  `ballista_node` binary, and in index mode `shared` every executor maps the same index file
  (797 MB for nearest 7-8): at P = 8 the sum of peak RSS counts that file up to 8 times and reached
  7.4 GiB on a machine with 4.8 GiB of memory without swapping. The sum is an upper bound; the
  peaks of the processes may also fall at different moments.
- **Peak PSS** (`peak_pss` per process, `peak_pss_sum`, `peak_pss_anon_sum`, `peak_pss_file_sum`,
  `peak_pss_shmem_sum`, `base_pss`, `pss_samples`): the proportional set size from `/proc/<pid>/smaps_rollup`. A page
  shared by k processes counts 1/k in each, so the sum over processes counts the index file and
  the binary once: it is what the processes together take of the machine's memory. The
  orchestrator samples it as the runner starts and then every 0.5 s (`PSS_INTERVAL_S` in `bench/orchestrator.py`);
  `peak_pss_sum` is the largest sum within one sample. `peak_pss_anon_sum` is the anonymous part
  (heap, buffers): it can leave memory only to swap. `peak_pss_file_sum` is the file-backed part
  (the binaries, mapped input files): the kernel can drop it under pressure and read it back
  from disk. `peak_pss_shmem_sum` is the shared-memory part: the index file of Ballista and
  datafusion-distributed mapped from `/dev/shm`; like the anonymous part, it can leave memory only
  to swap. The PSS of the runner is that of its whole process group (`runner`: e.g. the Python
  flight runner and the `bench_client` it starts).
- **Limits.** PSS is sampled: a peak shorter than the interval can be missed, and a run shorter
  than the interval has one sample, taken as it starts, so compare PSS for runs of a second or
  more and use peak RSS as the exact bound. Reading `smaps_rollup` walks the page tables of a
  process (about 10 ms per GiB resident) on the system core, where the client also runs. Neither
  measure includes memory that no process maps: the page cache of the input files read and the
  part of an index file in `/dev/shm` not mapped yet use the machine's memory (`MemTotal -
  MemAvailable`) without belonging to a process.
- **Dirty + Writeback** (`peak_dirty_writeback`, `base_dirty_writeback`; every run, it matters
  for write Parquet): the
  file data written by the programs and not yet on the disk (`Dirty`), or being written
  (`Writeback`), from `/proc/meminfo`, sampled with PSS. It takes memory but belongs to no
  process, so neither RSS nor PSS shows what writing the result costs; Linux holds only a share of
  the free memory as dirty data and then makes the writers wait for the disk, so on a machine with
  more memory held by the engine the writes are held back earlier.


### How a run's memory is measured, step by step

1. Before the run (after the pause `settle_s`), for every engine process - Ballista's scheduler and
   executors, Sail's server, the workers of datafusion-distributed; polars-bio has none, it computes
   in its runner - the orchestrator writes `5` to `/proc/<pid>/clear_refs`: the kernel sets the
   process's peak (`VmHWM`) to its current RSS. It then reads `VmRSS` (`base_rss`) and
   `smaps_rollup` (`base_pss`). The engine was started for this scenario and has run its warm-up, so
   the base includes what the warm-up left behind (memory the allocators keep for reuse).
2. The runner (`bench_client`, `dfd_bench_client`, the Python runners) resets its own peak the same
   way right before it sends the query and reads its `VmHWM` when the clock stops.
3. While the runner runs, every `PSS_INTERVAL_S` (0.5 s) the orchestrator reads `smaps_rollup` of
   every engine process and of every process in the runner's process group, adds them up for that
   moment and keeps the largest sum (`peak_pss_sum`), the largest sum of each part (anonymous,
   file-backed, shared memory) and each process's largest value. In the same sample it reads
   `Dirty` and `Writeback` from `/proc/meminfo`.
4. After the run it reads `VmHWM` of every engine process: `peak_rss` per process and their sum
   `peak_rss_sum`. The kernel updates `VmHWM` before a process's RSS goes down, so it is the exact
   peak, also of a peak that lasted milliseconds. `pswpout` and `pswpin` from `/proc/vmstat`, read
   before and after, tell whether the run touched swap.

The runners of Ballista and Sail compute nothing of their own besides the row count (and the
checksum in the warm-up) that the engine hands them; `dfd_bench_client` also computes the last phase
of merge and in `datafusion_distributed_parquet` writes its file, so its memory is a part of the
engine's; the orchestrator reads the result files of the write Parquet variants after the run, in a
process of its own that is not sampled.

### What the memory of a run is made of

An example, Ballista at P = 4, overlap 7-8 written to Parquet (307 M result rows, about 15 GB as
Arrow; memory and disk trial of 2026-12-22), in MiB:

| Process | RSS before the query | Peak RSS | PSS before the query | Peak PSS |
|---|---|---|---|---|
| 4 executors (each) | 145-164 | 172-213 | 69-89 | 95-124 |
| scheduler | 84 | 89 | 50 | 54 |
| runner (`bench_client`) | - | 59 | - | 58 |
| **sum** | | **889** | | **524** |

Each executor took 30-50 MiB more RSS than before the query while 15 GB of result passed through it:
the result is streamed, and most of the sum is what the processes hold anyway. The difference
between the sums (889 against 524 MiB) is mostly the pages the processes share - the
`ballista_node` binary (195 MiB) and the index file in `/dev/shm` - which RSS counts once per
process. The parts of a run's memory:

- **Code and libraries** (file-backed, `peak_pss_file_sum`): a Python process with pyarrow and
  polars-bio imported takes 178 MiB RSS before it computes anything (84 MiB of it anonymous,
  measured 2026-12-22); the `ballista_node` binary is 195 MiB, the native module of
  sail-genomics 158 MiB, polars-bio's 284 MiB (on disk; a process keeps in memory the pages it
  uses).
- **What a process keeps between queries**: its runtime, sessions, worker threads and the memory
  its allocator keeps after the warm-up. Sail's server at P = 4 has about 615 MiB PSS before the
  measured query of overlap 7-8 and grows by about 180 MiB during it; its client (PySpark) takes
  150-200 MiB.
- **The index**, built once from the indexed input (next section): for overlap 7-8 in Ballista and
  Sail the index of ex-anno (1.19 M intervals), about 50 MiB in `/dev/shm` (`peak_pss_shmem_sum`);
  an index of ex-rna (9.94 M intervals) is an order of magnitude larger (nearest 7-8: an index file
  of 797 MB).
- **Batches in flight**: a batch of the probe input (8,192 rows in the kernels) becomes one
  result batch, whose size is the number of matches. polars-bio's overlap 7-8 probes ex-anno against
  an index of ex-rna, about 257 matches per probe row: 152 result batches with a median of 2.19 M
  rows, 101 MiB (at most 140 MiB; measured at P = 1). Ballista and Sail probe ex-rna against the
  index of ex-anno, about 31 matches per row: about 253,000 rows per batch (computed from the
  rows, not measured). Each of the P partitions has such batches in flight, plus the buffers
  between the operators.
- **Writing the result** (write Parquet): a task holds the encoded pages of at most one row group
  (1,048,576 rows), briefly twice that when the group is flushed; the data written and not yet on
  the disk (`Dirty` + `Writeback`) reached about 0.4 GiB in the trial. It belongs to no process.

### Where data is held whole

No measured run holds its result whole: in result mode A every task reduces its result to one row,
the write Parquet variants write the batches as they come, and the polars-bio runner releases
every batch once it is counted. Only result mode `full`, which is not in the series, keeps it.
Inputs are held whole where the algorithm needs them:

| Operation | Ballista, Sail, datafusion-distributed (the kernels) | polars-bio (its physical plan) |
|---|---|---|
| overlap | the indexed input is collected and indexed once - the smaller one (`ballista_right`, `sail_right`: df2); the other is streamed | `IntervalJoinExec mode=CollectLeft`: df2 is collected and indexed; df1 is streamed |
| nearest | df2 collected (into one batch) and indexed; df1 streamed | `NearestExec`: df2 indexed; df1 streamed |
| coverage | df2 collected and indexed; df1 streamed | `CountOverlapsExec`: df2 indexed; df1 streamed |
| subtract | df2 collected and merged into the union of its intervals; df1 streamed | both inputs repartitioned by chromosome (`RepartitionExec Hash(contig)`) before `SubtractExec` |
| merge | each task collects and sorts its part of the input; Ballista and datafusion-distributed merge the sorted parts in one streaming pass, Sail's final task sorts the partial results | the input repartitioned by chromosome before `MergeExec` |

### Why the largest runs fail on the validation machine

The validation machine is a WSL2 virtual machine with 4.8 GiB of memory, of which the system and
the orchestrator take part (an open VS Code about 0.9 GiB more). A run is invalid when the memory
guard stops it (`MemAvailable` below 300 MiB) or when it touches swap at all (any `pswpout` or
`pswpin`); swap is emptied before every block. The runs that fail:

- **polars-bio overlap 7-8 at P = 8** (both endpoints): an index of ex-rna (several hundred MiB)
  plus eight partitions of result batches of about 100 MiB each in flight and the buffers that
  bring them to one consumer - 4.2 GiB of peak PSS at P = 8 against 1.5 GiB at P = 1. The memory
  guard stops it, and the swap it causes spills into the next runs of the block. Skipped.
- **`ballista_right` and `sail_right` overlap 7-8 at P = 8**: the same choice of the indexed side as
  polars-bio, and the same mechanism (`sail_right` added 3.2 GB to the server). Skipped. The
  default variants index the smaller input and fit at every P.
- **polars-bio writing overlap 7-8 at P = 4**: its warm-up swapped out 0.8 MB and 27 MB in two runs
  of 2026-12-22 (VS Code closed); in result mode A a warm-up that is invalid invalidates the
  measured runs of its scenario.
- **Small swaps while writing files**: with about 1 GB of result being written, the page cache
  grows and Linux (`vm.swappiness` 60, the default) may move a few hundred pages of idle
  processes to swap instead of dropping cached file data. That is not the run lacking memory, but
  the rule above makes the run invalid. A lower `vm.swappiness` during a series would make it rarer.
- **`sail_stream_py` overlap 7-8 and 8-7** (delivery series): Sail's server holds every row not yet
  delivered over Spark Connect (no flow control), about 10 GB. Skipped.

On a machine with more memory these cells fit; the rule (any swap invalidates a run) stays.

### Compared with the memory measurement of polars-bio-bench

[polars-bio-bench](https://github.com/biodatageeks/polars-bio-bench) measures memory differently,
so its numbers and ours are not directly comparable:

| | polars-bio-bench (`src/run-memory-profiler.py`) | this benchmark |
|---|---|---|
| Tool | `memory_profiler` (`mprof run`): RSS of the Python process sampled every 0.1 s, the peak is the largest sample | `VmHWM` (the exact peak of RSS) and PSS sampled every 0.5 s |
| Processes | the one Python process (children not included) | every engine process and the client's process group, added up |
| End of the operation | end to end: read Parquet, compute, write CSV - `polars_bio` with `.collect()` (the whole result in memory before the CSV), `polars_bio_streaming` with `sink_csv` | the row count (result mode A) or Parquet files, always streamed; no variant holds the result |
| Pairs in the memory benchmarks | 1-2 and 8-7, synthetic data | the 31 scenarios, overlap 7-8 among them |

In 8-7 polars-bio indexes ex-anno, the smaller input: our polars-bio overlap 8-7 at P = 1 takes about
0.55-0.6 GiB of PSS, in line with the streaming figure of the polars-bio paper (about 560 MB). The
large numbers come from cases polars-bio-bench does not measure for memory: overlap 7-8 (the index of
the larger input and result batches of about 100 MiB), P above 1, and engines of several processes.
A one-to-one check is to run this benchmark's polars-bio runner under the same `mprof` on 1-2 and
8-7 (not done yet).

**Open: memory needs further attention.** The split between the engine, our code and the scenario
(below), the cross-check with `mprof` and the cells that do not fit on the validation machine are
still to be studied.

### Not measured yet: the engine, our code and the scenario

The numbers above are measured per process, not per component. How much of a run's memory is the
engine itself, how much our code (the kernels, the Sail module, the runners) and how much the
data of the scenario can be estimated later, outside the series:

- the engine and its client started and idle, without a query (PSS of each process);
- the same after a query on a few rows (our code and the session loaded, the allocators warm);
- the scenario: the peak during it minus that baseline;
- the file-backed part by mapping (`/proc/<pid>/smaps`: the engine's binary, our module, the
  libraries); the heap by component only with an allocation profiler (e.g. heaptrack), as a
  separate diagnostic.

## Known limitations

- **DataFusion versions differ during the transition.** polars-bio 0.37 runs its interval
  algorithms on DataFusion 53 with `datafusion-bio-function-ranges` v0.24.0. The three engines
  (through genomics-interval-kernels) run on DataFusion 55.2 with v0.25.0. The crate logic is
  identical; the difference is the port to DataFusion 55. The asymmetry disappears once polars-bio
  ships DataFusion 55.
- **Different clients.** The clients of Ballista (`bench_client`) and datafusion-distributed
  (`dfd_bench_client`) are Rust, Sail's is Python (PySpark over Spark Connect), polars-bio runs in a
  Python process. The start of the client process, its imports and the Spark Connect session (Sail's
  warm-up query) are before the clock; the query itself and the result transfer differ between the
  clients, and `t_total_s` includes them.
- **Local mode only.** Everything runs on one machine; there is no network between nodes.
- **SMT at P = 8 on a 6-core laptop.** Three of the eight CPUs are second threads of cores that
  already run another CPU of the block. Such points are marked in the tables and plots.
- **Ballista builds the index in the measured time.** Every Ballista query builds its index (one
  build per query in `ballista`, one per executor in `ballista_local`); `extra.index_build_s` is
  the longest build of the run, in mode `shared` including writing and mapping the index file.
  See "Index once" in
  [ballista-genomics/TECHNICAL.md](https://github.com/mkowalewski1282/ballista-genomics/blob/main/TECHNICAL.md#index-once).
- **Byte counters.** `shuffle_bytes` follows Ballista 55's per-task encoding of the plan, so it is
  not comparable with counters of older Ballista versions; `broadcast_bytes` is null since
  task plans carry no data.
- **Two partitions at P = 1 in Ballista and datafusion-distributed.** Both need at least 2, so P = 1
  is "2 partitions on one CPU" (one after the other in Ballista, at once in datafusion-distributed),
  see [What it measures](#what-it-measures).

## Tests and CI

The tests run the debug binaries of Ballista and datafusion-distributed (`setup.sh` builds only the
release ones), so build them first; `uv sync` builds the native module of sail-genomics. Then run
the tests without the real dataset:

```bash
(cd engines/ballista-genomics && cargo build --bins --locked)
(cd engines/datafusion-distributed-genomics && cargo build --bins --locked)
uv run pytest -m "not real_data" -ra
```

The GitHub Actions workflow does the same on a 4-vCPU runner: it checks correctness, never
performance, and the tests that need a given P are skipped when the runner has fewer CPUs outside
the system core (P up to 2 there).

## Results

There is no committed series with datafusion-distributed or with the write Parquet variants yet; it will be
the full `engines_compare.yaml`. The newest one with polars-bio, Ballista and Sail on the shared kernels is
of 2026-12-12 (31 scenarios, P = 1, 2, 4, 8; computing the result and delivering it to a client; 5957 of
6074 runs valid):
[summary.md](bench/results/engines_compare/20261212-035828/summary.md).

### The first scaling series (2026-11-18)

It measured the earlier Sail path (grouping by chromosome with `applyInArrow` and the polars-bio library
inside the tasks), not the current one on the shared kernels, so its numbers do not describe the current
engines:
[summary.md](bench/results/scaling/20261118-213559/summary.md), the raw runs in `runs.parquet` and
one plot per scenario in [plots/](bench/results/scaling/20261118-213559/plots/).

The machine is a laptop: AMD Ryzen 5 4600H (6 cores, 12 threads), WSL2 with 5 GB of RAM and 4 GB
of swap; P = 8 uses SMT siblings. These are validation results of the procedure on a small
machine, not final results. The data are the small pairs of databio-8p (at most 2.35 M intervals
per side), so most queries take under a second and the times mostly show the fixed cost of each
engine.

938 of 970 runs are valid, and every valid run has the reference row count and checksum. All 32
invalid runs touched swap or hit the memory guard; 28 of them are Ballista runs (Ballista keeps
several GiB after its queries, and at P = 8 `nearest 7-0` has no valid run). The control-run drift
stayed within 4.2% in all 12 blocks.

![subtract 7-0: median time against P](bench/results/scaling/20261118-213559/plots/subtract_7-0.png)

- On the short queries polars-bio is the fastest: the best Ballista and Sail times are 1.2 to 5.5
  times slower.
- On subtract 7-0, the heaviest scenario, the distributed engines catch up: Sail takes 4.8 s at
  P = 4, polars-bio 5.5 s at best (P = 8), Ballista 6.3 s at P = 4.
- Ballista is the fastest at P = 2 in 6 of the 10 scenarios and slower at larger P. P = 8, which
  uses SMT siblings, gives little over P = 4 for Sail and, apart from subtract 7-0, for polars-bio.

## License

Apache-2.0, see [LICENSE](LICENSE).
