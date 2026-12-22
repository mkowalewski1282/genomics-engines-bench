"""The runners of the write Parquet variants call `sync` right after the clock: before anything
else happens (Sail: before the session is released), so close time + sync time is the time to the
disk in every engine."""

from __future__ import annotations

import pyspark.sql


def test_sail_parquet_syncs_before_stopping_the_session(monkeypatch, tmp_path):
    import sail_genomics

    from bench.runners import sail_runner

    events = []

    class Session:
        def stop(self):
            events.append("stop")

    class Builder:
        def remote(self, url):
            return self

        def create(self):
            return Session()

    monkeypatch.setattr(pyspark.sql.SparkSession, "builder", Builder())
    monkeypatch.setattr(sail_runner, "prepare", lambda: {"kernels_source": "git:test"})
    monkeypatch.setattr(sail_runner, "warm_up", lambda spark: None)
    monkeypatch.setattr(sail_genomics, "build_query", lambda *args, **kwargs: object())
    monkeypatch.setattr(sail_genomics, "stream_tables", lambda df: iter([]))
    monkeypatch.setattr(sail_runner, "timed_sync", lambda: events.append("sync") or 0.0)
    sail_runner.run_parquet("overlap", tmp_path, tmp_path, ("contig", "pos_start", "pos_end"), "sc://x",
                            "smaller", tmp_path)
    assert events == ["sync", "stop"]
