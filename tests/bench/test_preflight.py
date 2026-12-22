"""Pre-series checks (CPU layout from the topology): readable topology, room for at least
P = 1 and the control run, too-large P skipped with a warning; taskset and pysail, empty swap."""

from __future__ import annotations

import pytest

from bench import preflight
from bench.config import ConfigError, parse
from bench.cpus import read_layout
from tests.bench.fake_sysfs import make


def config(parallelism):
    return parse({
        "series": "test", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "variants": ["polars_bio"], "parallelism": parallelism, "seed": 1,
    })


def layout(tmp_path, cores):
    return read_layout(make(tmp_path, cores), affinity={t for core in cores for t in core})


@pytest.fixture(autouse=True)
def disk_mounts(tmp_path_factory, monkeypatch):
    """Every test sees a mount table with one ext4 root: the checks do not depend on whether /tmp
    of the machine running the tests is a tmpfs."""
    mounts = tmp_path_factory.mktemp("mounts") / "mounts"
    mounts.write_text("/dev/sdd / ext4 rw 0 0\n")
    monkeypatch.setattr(preflight, "MOUNTS", mounts)


def test_check_cpus_returns_skipped_parallelism(tmp_path):
    """3 SMT cores: system core + 4 CPUs, so P = 8 is skipped and the rest fits."""
    small = layout(tmp_path, [[0, 1], [2, 3], [4, 5]])
    assert preflight.check_cpus(config([1, 2, 4, 8]), small) == [8]
    assert preflight.check_cpus(config([1, 2, 4]), small) == []


def test_check_cpus_fails_without_control_cpus(tmp_path):
    """One CPU outside the system core: P = 1 would fit, but the control run
    (2 threads) has nowhere to run."""
    with pytest.raises(ConfigError, match="control run needs 2 CPUs"):
        preflight.check_cpus(config([1]), layout(tmp_path, [[0], [1]]))


def test_check_cpus_fails_without_any_cpu_outside_the_system_core(tmp_path):
    with pytest.raises(ConfigError, match="at least P = 1"):
        preflight.check_cpus(config([1]), layout(tmp_path, [[0, 1]]))


def test_unreadable_topology_is_a_config_error(tmp_path):
    with pytest.raises(ConfigError, match="cannot read the CPU topology.*sysfs directory not found"):
        preflight.cpu_layout(sysfs=tmp_path / "missing")


def test_preflight_warns_about_skipped_parallelism(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(preflight, "check_swap", lambda used: None)
    monkeypatch.setattr(preflight, "check_tools", lambda variants: None)
    small = layout(tmp_path, [[0, 1], [2, 3], [4, 5]])
    assert preflight.run(config([1, 8]), "debug", small) == [8]
    err = capsys.readouterr().err
    assert "P = 8" in err and "4 CPUs" in err and "skipped" in err


def test_missing_taskset_is_reported(monkeypatch):
    monkeypatch.setattr(preflight.shutil, "which", lambda name: None)
    with pytest.raises(ConfigError, match="taskset"):
        preflight.check_tools(["polars_bio"])


def test_pysail_is_required_only_for_sail_variants(monkeypatch):
    monkeypatch.setattr(preflight, "_importable", lambda name: False)
    preflight.check_tools(["polars_bio", "ballista"])
    with pytest.raises(ConfigError, match="pysail"):
        preflight.check_tools(["sail"])


def test_importable_runs_a_real_import():
    assert preflight._importable("json")
    assert not preflight._importable("no_such_module_for_preflight")


def test_used_swap_is_rejected():
    preflight.check_swap(0)
    with pytest.raises(ConfigError, match=r"swap is not empty \(2 MiB used\)") as info:
        preflight.check_swap(2 * 2**20)
    assert "wsl --shutdown" in str(info.value) and "sudo swapoff -a && sudo swapon -a" in str(info.value)


@pytest.mark.parallelism(2)
def test_this_machine_fits_the_smallest_series():
    """On the test machine (laptop or CI), P = 1 and the control run fit. The control run needs
    two CPUs outside the system core, so the test is skipped on smaller machines (for example a
    2-vCPU runner, where the series cannot run at all)."""
    assert preflight.check_cpus(config([1]), preflight.cpu_layout()) == []


@pytest.mark.parametrize("variant", ["ballista", "ballista_local", "ballista_right"])
def test_ballista_binaries_and_variant_are_checked_for_every_ballista_variant(tmp_path, monkeypatch, variant):
    checked = []
    monkeypatch.setattr(preflight, "check_swap", lambda used: None)
    monkeypatch.setattr(preflight, "check_tools", lambda variants: None)
    monkeypatch.setattr(preflight, "require_ballista_binaries", lambda profile: checked.append("binaries"))
    monkeypatch.setattr(preflight, "require_ballista_variant", lambda profile: checked.append("variant"))
    monkeypatch.setattr(preflight, "ballista_build_info", lambda profile: {"kernels_source": "git:abc"})
    monkeypatch.setattr(preflight, "check_kernels", lambda infos: None)
    cfg = parse({
        "series": "test", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "variants": [variant], "parallelism": [1], "seed": 1,
    })
    preflight.run(cfg, "debug", layout(tmp_path, [[0, 1], [2, 3], [4, 5]]))
    assert checked == ["binaries", "variant"]


def test_preflight_requires_pyarrow_flight_for_the_python_receiver(monkeypatch):
    monkeypatch.setattr(preflight, "_importable", lambda name: name != "pyarrow.flight")
    preflight.check_tools(["polars_bio", "ballista", "ballista_flight_rs"])
    with pytest.raises(ConfigError, match="pyarrow.flight"):
        preflight.check_tools(["ballista_flight_py"])


GOOD_SAIL = {"version": "0.1.0", "release": True, "coitree_variant": "avx", "kernels_source": "git:abc"}
GOOD_BALLISTA = {"coitrees_variant": "avx", "kernels_source": "git:abc"}
GOOD_DFD = {"coitrees_variant": "avx", "kernels_source": "git:abc"}
KERNELS_NAMES = {"ballista": "bench_client", "sail": "sail_genomics._native", "dfd": "dfd_bench_client"}
PINNED = dict.fromkeys(KERNELS_NAMES.values(), "git:abc")


def kernels(ballista=GOOD_BALLISTA, sail=GOOD_SAIL, dfd=GOOD_DFD) -> dict:
    """What the engines of a series report about their builds; None - an engine not in the series."""
    return {KERNELS_NAMES["ballista"]: ballista, KERNELS_NAMES["sail"]: sail, KERNELS_NAMES["dfd"]: dfd}


def test_same_release_kernels_pass():
    preflight.check_kernels(kernels(), PINNED)
    preflight.check_kernels(kernels(sail=None, dfd=None), PINNED)
    preflight.check_kernels(kernels(ballista=None), PINNED)


@pytest.mark.parametrize("change, message", [
    ({"release": False}, "debug build"),
    ({"kernels_source": "path:/home/x/genomics-interval-kernels"}, "pinned commit"),
    ({"coitree_variant": "basic"}, "COITree variant"),
])
def test_preflight_rejects_debug_or_path_build(change, message):
    with pytest.raises(ConfigError, match=message):
        preflight.check_kernels(kernels(sail={**GOOD_SAIL, **change}), PINNED)


def test_preflight_rejects_kernel_rev_mismatch():
    with pytest.raises(ConfigError, match="different kernels"):
        preflight.check_kernels(kernels(sail={**GOOD_SAIL, "kernels_source": "git:def"}), {})
    with pytest.raises(ConfigError, match="pinned commit"):
        preflight.check_kernels(kernels(ballista={**GOOD_BALLISTA, "kernels_source": "path:/x"}), PINNED)


@pytest.mark.parametrize("name", ["ballista", "sail", "dfd"])
def test_kernels_of_three_engines_must_match(name):
    """One engine on another rev than the other two: refused, with its name."""
    good = {"ballista": GOOD_BALLISTA, "sail": GOOD_SAIL, "dfd": GOOD_DFD}[name]
    other = kernels(**{name: {**good, "kernels_source": "git:def"}})
    with pytest.raises(ConfigError, match=f"different kernels.*{KERNELS_NAMES[name]} git:def"):
        preflight.check_kernels(other, {})


def test_preflight_rejects_a_dfd_build_with_another_coitree():
    with pytest.raises(ConfigError, match="dfd_bench_client uses the COITree variant 'basic'"):
        preflight.check_kernels(kernels(dfd={**GOOD_DFD, "coitrees_variant": "basic"}), PINNED)


@pytest.mark.parametrize("variant", ["datafusion_distributed", "datafusion_distributed_parquet"])
def test_dfd_binaries_are_checked_for_every_dfd_variant(variant, tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(preflight, "check_swap", lambda used: None)
    monkeypatch.setattr(preflight, "check_tools", lambda variants: None)
    monkeypatch.setattr(preflight, "check_output_dir", lambda path: None)
    monkeypatch.setattr(preflight, "check_index_leftovers", lambda: seen.append("leftovers"))
    monkeypatch.setattr(preflight, "require_dfd_binaries", lambda profile: seen.append(profile))
    monkeypatch.setattr(preflight, "dfd_build_info", lambda profile: GOOD_DFD)
    monkeypatch.setattr(preflight, "check_kernels", lambda infos: seen.append(infos))
    cfg = parse({
        "series": "test", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "variants": [variant], "parallelism": [1], "seed": 1,
    })
    preflight.run(cfg, "debug", layout(tmp_path, [[0, 1], [2, 3], [4, 5]]))
    assert seen == ["leftovers", "debug", kernels(ballista=None, sail=None)]


def test_preflight_rejects_a_build_of_another_rev_than_the_pinned_one():
    """Both engines built from the same rev, but not the one their Cargo.toml pins (e.g. a
    `[patch]` to another commit): rejected."""
    other = dict.fromkeys(PINNED, "git:def")
    with pytest.raises(ConfigError, match="pins git:def"):
        preflight.check_kernels(kernels(), other)


def test_every_submodule_pins_the_same_kernels_rev():
    pins = {name: preflight.pinned_kernels(path) for name, path in preflight.KERNELS_MANIFESTS.items()}
    assert len(pins) == 3 and len(set(pins.values())) == 1, pins
    rev = next(iter(pins.values()))
    assert rev.startswith("git:") and len(rev) == 44, pins


@pytest.mark.parametrize("variant", ["sail", "sail_right", "sail_stream_py"])
def test_sail_build_is_checked_for_every_sail_variant(variant, tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(preflight, "check_swap", lambda used: None)
    monkeypatch.setattr(preflight, "check_tools", lambda variants: None)
    monkeypatch.setattr(preflight, "sail_build_info", lambda: GOOD_SAIL)
    monkeypatch.setattr(preflight, "check_kernels", lambda infos: seen.append(infos))
    cfg = parse({
        "series": "test", "scenarios": [{"op": "overlap", "pair": "1-2"}],
        "variants": [variant], "parallelism": [1], "seed": 1,
    })
    preflight.run(cfg, "debug", layout(tmp_path, [[0, 1], [2, 3], [4, 5]]))
    assert seen == [kernels(ballista=None, dfd=None)]


def test_sail_build_info_reads_the_installed_module():
    info = preflight.sail_build_info()
    assert set(info) == {"version", "release", "coitree_variant", "kernels_source"}


def test_leftover_index_dirs_on_tmpfs_are_rejected(tmp_path, monkeypatch):
    """Index directories a killed series left on the tmpfs hold memory until they are removed
    (tmpfs is RAM): the series does not start, the error names them and their size."""
    from bench import engines

    monkeypatch.setattr(engines, "INDEX_TMPFS", tmp_path)
    preflight.check_index_leftovers()  # nothing left: passes
    left = tmp_path / f"{engines.INDEX_DIR_PREFIX}abc" / "index" / "q" / "nearest"
    left.mkdir(parents=True)
    (left / "index.arrow").write_bytes(b"x" * (3 << 20))
    (tmp_path / "other_program").mkdir()
    with pytest.raises(ConfigError, match=r"3 MiB of memory: bench_ballista_index_abc"):
        preflight.check_index_leftovers()


def test_preflight_creates_a_missing_output_dir(tmp_path):
    out = tmp_path / "bench_output"
    preflight.check_output_dir(out)
    assert out.is_dir()


def test_preflight_refuses_leftover_output(tmp_path):
    out = tmp_path / "bench_output"
    (out / "engines_compare-20261221-010203" / "run-00001").mkdir(parents=True)
    with pytest.raises(ConfigError, match="left by a series .*rm -r"):
        preflight.check_output_dir(out)


def test_preflight_refuses_low_disk_space(tmp_path, monkeypatch):
    usage = preflight.shutil.disk_usage(tmp_path)
    monkeypatch.setattr(preflight.shutil, "disk_usage", lambda path: usage._replace(free=1 << 30))
    with pytest.raises(ConfigError, match="free"):
        preflight.check_output_dir(tmp_path / "bench_output")


def test_output_dir_is_checked_only_for_parquet_variants(tmp_path, monkeypatch):
    checked = []
    monkeypatch.setattr(preflight, "check_output_dir", checked.append)
    monkeypatch.setattr(preflight, "check_swap", lambda used: None)
    monkeypatch.setattr(preflight, "check_tools", lambda variants: None)
    monkeypatch.setattr(preflight, "check_kernels", lambda infos: None)
    monkeypatch.setattr(preflight, "sail_build_info", lambda: None)
    small = layout(tmp_path, [[0, 1], [2, 3], [4, 5]])
    base = {"series": "s", "scenarios": [{"op": "merge", "dataset": 1}], "parallelism": [1], "seed": 1,
            "output_dir": str(tmp_path / "out")}
    preflight.run(parse({**base, "variants": ["polars_bio"]}), "debug", small)
    assert checked == []
    preflight.run(parse({**base, "variants": ["polars_bio_parquet"]}), "debug", small)
    assert checked == [tmp_path / "out"]


def test_preflight_refuses_an_output_dir_on_a_tmpfs(tmp_path, monkeypatch):
    """Any tmpfs, also through a symlink: the files would take memory."""
    target = tmp_path / "fast"
    target.mkdir()
    (tmp_path / "link").symlink_to(target)
    mounts = tmp_path / "mounts"
    mounts.write_text(f"/dev/sdd / ext4 rw 0 0\ntmpfs {target} tmpfs rw 0 0\n")
    monkeypatch.setattr(preflight, "MOUNTS", mounts)
    with pytest.raises(ConfigError, match="tmpfs"):
        preflight.check_output_dir(tmp_path / "link" / "bench_output")
    preflight.check_output_dir(tmp_path / "disk" / "bench_output")


def test_the_last_mount_on_a_mount_point_is_the_visible_one(tmp_path, monkeypatch):
    """A tmpfs mounted over an ext4 directory hides it: the later entry of the table counts."""
    target = tmp_path / "over"
    target.mkdir()
    mounts = tmp_path / "mounts"
    mounts.write_text(f"/dev/sdd / ext4 rw 0 0\n/dev/sde {target} ext4 rw 0 0\ntmpfs {target} tmpfs rw 0 0\n")
    monkeypatch.setattr(preflight, "MOUNTS", mounts)
    with pytest.raises(ConfigError, match="tmpfs"):
        preflight.check_output_dir(target / "bench_output")


def test_escaped_mount_points_are_matched(tmp_path, monkeypatch):
    """The mount table escapes spaces, tabs, newlines and backslashes as octal (\\040, \\011, \\012, \\134)."""
    target = tmp_path / "a\tb c"
    target.mkdir()
    escaped = str(target).replace("\t", "\\011").replace(" ", "\\040")
    mounts = tmp_path / "mounts"
    mounts.write_text(f"/dev/sdd / ext4 rw 0 0\ntmpfs {escaped} tmpfs rw 0 0\n")
    monkeypatch.setattr(preflight, "MOUNTS", mounts)
    with pytest.raises(ConfigError, match="tmpfs"):
        preflight.check_output_dir(target / "bench_output")
