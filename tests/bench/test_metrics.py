"""Metrics from /proc: parsing on reference files and behaviour on the real /proc."""

from __future__ import annotations

import os

import pytest

from bench import metrics

STATUS = """Name:\tpython3
Umask:\t0022
State:\tS (sleeping)
VmPeak:\t  812344 kB
VmSize:\t  812344 kB
VmHWM:\t  123456 kB
VmRSS:\t  100000 kB
Threads:\t14
Cpus_allowed:\t00c
Cpus_allowed_list:\t2-3
"""

MEMINFO = """MemTotal:        5000000 kB
MemFree:         3000000 kB
MemAvailable:    3900000 kB
Buffers:           10000 kB
SwapTotal:       4194300 kB
SwapFree:        4194300 kB
"""

VMSTAT = """nr_free_pages 750000
pswpin 92346
pswpout 206037
pgfault 123
"""


SMAPS_ROLLUP = """5581d4c1e000-7ffd4d3fc000 ---p 00000000 00:00 0                          [rollup]
Rss:              300000 kB
Pss:              180000 kB
Pss_Dirty:         90000 kB
Pss_Anon:          90000 kB
Pss_File:          88000 kB
Pss_Shmem:          2000 kB
Shared_Clean:     200000 kB
"""


def _stat(pid: int, pgrp: int, comm: str = "python3") -> str:
    """/proc/<pid>/stat: pid (comm) state ppid pgrp session ..."""
    return f"{pid} ({comm}) S 1 {pgrp} {pgrp} 0 -1 4194560 0 0 0 0\n"


@pytest.fixture
def fake_proc(tmp_path):
    (tmp_path / "4242").mkdir()
    (tmp_path / "4242" / "status").write_text(STATUS)
    (tmp_path / "4242" / "clear_refs").write_text("")
    (tmp_path / "4242" / "smaps_rollup").write_text(SMAPS_ROLLUP)
    (tmp_path / "meminfo").write_text(MEMINFO)
    (tmp_path / "vmstat").write_text(VMSTAT)
    return tmp_path


def test_peak_rss_reads_vmhwm_in_bytes(fake_proc):
    assert metrics.peak_rss(4242, fake_proc) == 123456 * 1024


def test_rss_reads_vmrss_in_bytes(fake_proc):
    assert metrics.rss(4242, fake_proc) == 100000 * 1024


def test_reset_peak_rss_writes_5_to_clear_refs(fake_proc):
    metrics.reset_peak_rss(4242, fake_proc)
    assert (fake_proc / "4242" / "clear_refs").read_text() == "5"


def test_cpus_allowed(fake_proc):
    assert metrics.cpus_allowed(4242, fake_proc) == "2-3"


def test_mem_available_in_bytes(fake_proc):
    assert metrics.mem_available(fake_proc) == 3900000 * 1024


def test_pswpout_not_pswpin(fake_proc):
    assert metrics.pswpout(fake_proc) == 206037


def test_pswpin(fake_proc):
    assert metrics.pswpin(fake_proc) == 92346


def test_missing_field_is_reported(tmp_path):
    (tmp_path / "1").mkdir()
    (tmp_path / "1" / "status").write_text("Name:\tzombie\nState:\tZ (zombie)\n")
    with pytest.raises(KeyError, match="VmHWM"):
        metrics.peak_rss(1, tmp_path)


def test_unexpected_unit_is_rejected(tmp_path):
    (tmp_path / "1").mkdir()
    (tmp_path / "1" / "status").write_text("VmHWM:\t  12 MB\n")
    with pytest.raises(ValueError, match="unexpected unit"):
        metrics.peak_rss(1, tmp_path)


def test_missing_pswpout_is_reported(tmp_path):
    (tmp_path / "vmstat").write_text("pswpin 1\n")
    with pytest.raises(KeyError, match="pswpout"):
        metrics.pswpout(tmp_path)


def test_reset_peak_rss_on_real_process():
    """200 MB of written pages raise VmHWM; after freeing and resetting, the counter
    returns to the current RSS."""
    blob = b"x" * (200 << 20)
    del blob
    before = metrics.peak_rss()
    metrics.reset_peak_rss()
    assert metrics.peak_rss() < before - (100 << 20)


def test_real_proc_counters_are_readable():
    assert metrics.mem_available() > 0
    assert metrics.pswpout() >= 0
    assert metrics.cpus_allowed() != ""


def test_dir_size_counts_regular_files_recursively(tmp_path):
    (tmp_path / "a.arrow").write_bytes(b"x" * 10)
    (tmp_path / "stage" / "1").mkdir(parents=True)
    (tmp_path / "stage" / "1" / "b.arrow").write_bytes(b"y" * 20)
    big = tmp_path.parent / f"{tmp_path.name}_outside.bin"
    big.write_bytes(b"z" * 1000)
    os.symlink(big, tmp_path / "symlink")
    assert metrics.dir_size(tmp_path) == 30
    assert metrics.dir_size(tmp_path / "missing") == 0


def test_swap_used_is_total_minus_free(fake_proc):
    assert metrics.swap_used(fake_proc) == 0
    (fake_proc / "meminfo").write_text(MEMINFO.replace("SwapFree:        4194300", "SwapFree:        4194000"))
    assert metrics.swap_used(fake_proc) == 300 * 1024


def test_real_swap_usage_is_readable():
    assert metrics.swap_used() >= 0


def test_pss_reads_smaps_rollup_in_bytes(fake_proc):
    """PSS and its anonymous, file and shared-memory (tmpfs, e.g. an index file in /dev/shm) parts."""
    assert metrics.pss(4242, fake_proc) == {
        "pss": 180000 * 1024, "pss_anon": 90000 * 1024, "pss_file": 88000 * 1024, "pss_shmem": 2000 * 1024,
    }


def test_pss_of_a_missing_process_raises(fake_proc):
    with pytest.raises(FileNotFoundError):
        metrics.pss(9999, fake_proc)


def test_real_pss_is_at_most_rss():
    measured = metrics.pss()
    assert 0 < measured["pss"] <= metrics.rss()
    assert measured["pss_anon"] + measured["pss_file"] + measured["pss_shmem"] <= measured["pss"]


def test_group_pids_finds_the_members_of_a_process_group(tmp_path):
    """Members of group 100 - the leader and its child, also a child whose name holds spaces and
    parentheses; another group, a vanished process and non-process entries are left out."""
    for pid, pgrp, comm in ((100, 100, "python3"), (101, 100, "bench client (x)"), (200, 200, "other")):
        (tmp_path / str(pid)).mkdir()
        (tmp_path / str(pid) / "stat").write_text(_stat(pid, pgrp, comm))
    (tmp_path / "300").mkdir()  # vanished: no stat file
    (tmp_path / "meminfo").write_text(MEMINFO)
    assert sorted(metrics.group_pids(100, tmp_path)) == [100, 101]


def test_real_group_pids_include_this_process():
    assert os.getpid() in metrics.group_pids(os.getpgid(0))


def test_dirty_writeback_adds_dirty_and_writeback(fake_proc):
    (fake_proc / "meminfo").write_text(MEMINFO + "Dirty:               100 kB\nWriteback:            20 kB\n")
    assert metrics.dirty_writeback(fake_proc) == 120 * 1024


def test_real_dirty_writeback_is_readable():
    assert metrics.dirty_writeback() >= 0
