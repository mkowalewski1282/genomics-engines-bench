"""Ballista, Sail and polars-bio compute with the same version of the interval algorithms.

polars-bio is built from datafusion-bio-function-ranges from git (a tag in the polars-bio
Cargo.toml); Ballista and Sail use the copy of that crate vendored in genomics-interval-kernels,
with visibility patches and logic patches that change no algorithm (its vendor/PATCH.md, "LOGIC
PATCHES"), both from the same pinned commit of the kernels. If the versions diverge, an engine
comparison mixes the engine effect with the library-version effect; for example, upstream fixed
single-base intervals in nearest and coverage between 0.18.0 and 0.22.2."""

from __future__ import annotations

import tomllib
from importlib.metadata import version
from pathlib import Path

ENGINES = Path(__file__).resolve().parent.parent / "engines"
#: The Cargo.lock of every engine built on the kernels.
LOCKS = {
    "ballista-genomics": ENGINES / "ballista-genomics" / "Cargo.lock",
    "sail-genomics": ENGINES / "sail-genomics" / "native" / "Cargo.lock",
}
CRATE = "datafusion-bio-function-ranges"

#: Version of the algorithms crate that a given polars-bio version was built with: the polars-bio
#: Cargo.toml at the release tag (0.36.0: tag = "v0.22.2"). A new polars-bio version means a new entry
#: here and, when the crate version changes, an update of the vendored copy per the vendor/PATCH.md
#: of genomics-interval-kernels.
RANGES_IN_POLARS_BIO = {"0.36.0": "0.22.2", "0.37.0": "0.24.0"}

#: Exceptions to version equality: (expected per polars-bio, vendored version) -> reason for equivalence.
#: A pair is allowed only with a reason; other versions (e.g. 0.23.0) are not equivalent.
EQUIVALENT_RANGES: dict[tuple[str, str], str] = {
    ("0.24.0", "0.25.0"): "0.25.0 only moves to the DataFusion 55 API; the interval algorithms are identical to 0.24.0",
}


def _locked(engine: str) -> dict:
    lock = tomllib.loads(LOCKS[engine].read_text())
    return {package["name"]: package for package in lock["package"]}


def test_engines_use_the_ranges_crate_version_of_polars_bio():
    polars_bio = version("polars-bio")
    assert polars_bio in RANGES_IN_POLARS_BIO, (
        f"polars-bio {polars_bio}: unknown {CRATE} version - read it from the polars-bio "
        f"Cargo.toml at the release tag, update RANGES_IN_POLARS_BIO and the vendored copy"
    )
    expected = RANGES_IN_POLARS_BIO[polars_bio]
    for engine in LOCKS:
        actual = _locked(engine)[CRATE]["version"]
        assert actual == expected or (expected, actual) in EQUIVALENT_RANGES, (
            f"{engine}: {CRATE} {actual} is not {expected} and not a declared equivalent"
        )


def test_engines_take_the_crate_from_the_same_kernels_commit():
    """The crate is the copy vendored in genomics-interval-kernels, from the same commit in both
    engines (the source is the kernels repository at a pinned rev, not crates.io)."""
    sources = {engine: _locked(engine)[CRATE].get("source", "") for engine in LOCKS}
    assert all("genomics-interval-kernels?rev=" in source for source in sources.values()), sources
    assert len(set(sources.values())) == 1, sources


def test_equivalence_exceptions_are_explicit():
    for pair, reason in EQUIVALENT_RANGES.items():
        assert reason.strip() and ("DataFusion" in reason or "identical" in reason), pair
    assert ("0.24.0", "0.23.0") not in EQUIVALENT_RANGES
    # The vendored copy is v0.25.0, so the exception for the earlier 0.22.2 copy is gone.
    assert ("0.24.0", "0.22.2") not in EQUIVALENT_RANGES
