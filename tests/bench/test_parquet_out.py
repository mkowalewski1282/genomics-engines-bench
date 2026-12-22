"""The Parquet files of the write Parquet variants: rows, files, bytes and the physical schema from
the footers, the checksum of the rows read back, and the time of `sync`."""

from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from bench import parquet_out
from bench.checksum import Checksum


def table(chrom_type=pa.string()) -> pa.Table:
    return pa.table({
        "chrom": pa.array(["chr1", "chr2", "chr1"], chrom_type),
        "start": pa.array([1, 5, 9], pa.int32()),
        "end": pa.array([4, 8, 12], pa.int32()),
    })


def test_footer_stats_counts_rows_files_bytes(tmp_path):
    pq.write_table(table(), tmp_path / "part-a-0.parquet")
    pq.write_table(table().slice(0, 0), tmp_path / "part-b-0.parquet")
    stats = parquet_out.footer_stats(tmp_path)
    assert (stats.rows, stats.files) == (3, 2)
    assert stats.bytes == sum(f.stat().st_size for f in tmp_path.glob("*.parquet"))
    # pyarrow writes nullable columns: OPTIONAL (a non-zero definition level).
    assert stats.schema == "chrom:BYTE_ARRAY/String/optional,start:INT32/None/optional,end:INT32/None/optional"


def test_footer_stats_names_required_columns(tmp_path):
    schema = pa.schema([pa.field("chrom", pa.string(), nullable=False), pa.field("start", pa.int32())])
    pq.write_table(pa.table({"chrom": ["chr1"], "start": [1]}, schema=schema), tmp_path / "part-a-0.parquet")
    assert parquet_out.footer_stats(tmp_path).schema == "chrom:BYTE_ARRAY/String/required,start:INT32/None/optional"


def test_footer_stats_of_empty_directory(tmp_path):
    assert parquet_out.footer_stats(tmp_path) == parquet_out.FooterStats(rows=0, files=0, bytes=0, schema="")


def test_file_checksum_equals_checksum_of_the_table(tmp_path):
    pq.write_table(table().slice(0, 2), tmp_path / "part-a-0.parquet")
    pq.write_table(table().slice(2), tmp_path / "part-b-0.parquet")
    expected = Checksum("subtract")
    expected.update(table())
    assert parquet_out.file_checksum("subtract", tmp_path) == expected.hex()


def test_file_checksum_reads_view_strings(tmp_path):
    """Ballista's files keep the Arrow schema of its view strings (`Utf8View`): read back, they are
    `string_view` columns, checksummed as the same strings."""
    pq.write_table(table(pa.string_view()), tmp_path / "part-a-0.parquet")
    expected = Checksum("subtract")
    expected.update(table())
    assert parquet_out.file_checksum("subtract", tmp_path) == expected.hex()


def test_settings_are_the_kernels_settings():
    assert parquet_out.PARQUET_COMPRESSION == "snappy"
    assert parquet_out.PARQUET_ROW_GROUP_ROWS == 1_048_576


def test_timed_sync_returns_seconds():
    assert parquet_out.timed_sync() >= 0


def test_inspect_reads_the_files_in_another_process(tmp_path):
    """The orchestrator reads the result files back in a process of its own: the memory of the
    read-back does not stay in the orchestrator for the rest of the series."""
    pq.write_table(table(), tmp_path / "part-a-0.parquet")
    info = parquet_out.inspect("subtract", tmp_path, checksum=True)
    expected = Checksum("subtract")
    expected.update(table())
    stats = parquet_out.footer_stats(tmp_path)
    assert info == {"rows": 3, "files": 1, "bytes": stats.bytes, "schema": stats.schema, "checksum": expected.hex()}
    assert parquet_out.inspect("subtract", tmp_path, checksum=False)["checksum"] is None


def test_inspect_fails_on_a_file_without_its_footer(tmp_path):
    (tmp_path / "part-broken-0.parquet").write_bytes(b"PAR1 no footer")
    with pytest.raises(ValueError, match="part-broken-0.parquet|Parquet"):
        parquet_out.inspect("subtract", tmp_path, checksum=False)


def test_inspect_names_a_reader_killed_by_a_signal(tmp_path, monkeypatch):
    """A reader process killed (e.g. by the OOM killer) is not reported as broken files."""
    import subprocess

    monkeypatch.setattr(parquet_out.subprocess, "run",
                        lambda *a, **k: subprocess.CompletedProcess(a, -9, stdout="", stderr=""))
    with pytest.raises(ValueError, match="killed by signal 9"):
        parquet_out.inspect("subtract", tmp_path, checksum=True)
