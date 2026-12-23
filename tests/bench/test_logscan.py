"""Counters from the engine process logs over the duration of a single run."""

from __future__ import annotations

from bench import logscan

SAIL_LOG = """INFO creating session abc
INFO worker 1 server is ready
INFO worker 2 server is ready
INFO worker 1 server is ready
"""


def test_sail_workers_counts_distinct_ids():
    assert logscan.sail_workers(SAIL_LOG) == 2
    assert logscan.sail_workers("") == 0


def test_text_since_reads_only_new_lines(tmp_path):
    log = tmp_path / "engine.log"
    log.write_text("before\n")
    missing = tmp_path / "later.log"
    mark = logscan.mark([log, missing])
    assert mark == {log: 7, missing: 0}
    with log.open("a") as f:
        f.write("after\n")
    missing.write_text("created\n")
    assert logscan.text_since(mark) == "after\ncreated\n"


def test_text_since_rereads_a_file_shorter_than_the_mark(tmp_path):
    """File replaced or truncated (e.g. after an engine restart): read from the start."""
    log = tmp_path / "engine.log"
    log.write_text("a long line written before the mark\n")
    mark = logscan.mark([log])
    log.write_text("new\n")
    assert logscan.text_since(mark) == "new\n"


def test_logscan_reads_index_build_time():
    """The executor that built the index logs its build time (indexed_probe.rs); with several
    lines in one run (mode local: one build per executor) the slowest one counts."""
    text = (
        "2026-11-28 INFO ballista_genomics::indexed_probe: index_build_ms=120 index_rows=5 index_bytes=640\n"
        "noise\n"
        "2026-11-28 INFO ballista_genomics::indexed_probe: index_build_ms=80 index_rows=5 index_bytes=640\n"
    )
    assert logscan.index_build_s(text) == 0.12
    assert logscan.index_build_s("no index line") is None


def test_logscan_reads_index_receive_time():
    """Index mode broadcast: the task that wrote the received index to the file logs its time
    (index_build.rs), which is not a build."""
    text = (
        "INFO genomics_interval_kernels::index_build: index_build_ms=900 index_rows=5 index_bytes=640\n"
        "INFO genomics_interval_kernels::index_build: index_receive_ms=700 index_bytes=640\n"
    )
    assert logscan.index_receive_s(text) == 0.7
    assert logscan.index_build_s(text) == 0.9
    assert logscan.index_receive_s("index_build_ms=900 index_rows=5 index_bytes=640") is None
