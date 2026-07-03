"""Staleness guard for the committed CI fixture subset (tests/fixtures/).

The fixture is a snapshot of the live data as of some vendor SHA / catalog
version. When d4data is pulled or the catalog is re-synced, the snapshot can go
stale — the committed pinned entries no longer match live — and CI would then be
green against outdated data. This test regenerates the subset IN-MEMORY from the
live data and asserts the committed fixture matches, so the first local /
patch-day run after a data refresh fails LOUDLY until `make_ci_fixtures.py` is
re-run.

Gated on have_full_d4data(): it needs the real corpus, so it self-skips in CI
(where only the fixture subset is present) — exactly where it can't and shouldn't
run.
"""

from __future__ import annotations

import importlib.util
import json

import pytest

from kb.db import REPO_ROOT
from kb.graph.d4data import have_full_d4data
from kb.sync_maxroll import catalog_is_subset

pytestmark = pytest.mark.skipif(
    not have_full_d4data() or catalog_is_subset(),
    reason="fixture drift check requires full d4data corpus + real catalog (local-only)",
)


def _load_generator():
    path = REPO_ROOT / "scripts" / "make_ci_fixtures.py"
    spec = importlib.util.spec_from_file_location("make_ci_fixtures", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_committed_d4data_files_match_live() -> None:
    """Every byte-copied fixture file equals its live source, and the committed
    file set is exactly what the generator would emit (no stale extras, no gaps).
    The DERIVED files (pruned GBID/CoreTOC/incomingSnoRefs slices, git-sourced
    SetItemBonus) are in the expected set but content-checked by their own
    tests below."""
    gen = _load_generator()
    expected = set(gen.d4data_copied_relpaths()) | set(gen.d4data_derived_relpaths())

    committed = {
        str(p.relative_to(gen.D4_DEST)).replace("\\", "/")
        for p in gen.D4_DEST.rglob("*")
        if p.is_file() and p.name != gen.D4_MARKER
    }
    assert committed == expected, (
        "d4data fixture file set drifted from the generator — regenerate with "
        f"`python scripts/make_ci_fixtures.py`.\n  missing: {sorted(expected - committed)}"
        f"\n  stale extra: {sorted(committed - expected)}"
    )

    drifted = [
        rel
        for rel in gen.d4data_copied_relpaths()
        if (gen.D4_DEST / rel).read_bytes() != (gen.D4DATA_SRC / rel).read_bytes()
    ]
    assert not drifted, (
        "committed d4data fixture is STALE vs live vendor/d4data — regenerate with "
        f"`python scripts/make_ci_fixtures.py`.\n  drifted: {drifted}"
    )


def test_committed_coretoc_slice_matches_live() -> None:
    gen = _load_generator()
    live = gen.coretoc_slice(json.loads((gen.D4DATA_SRC / gen.CORETOC_REL).read_text()))
    committed = json.loads((gen.D4_DEST / gen.CORETOC_REL).read_text())
    assert committed == live, (
        "committed CoreTOC slice is STALE (a kept sno group changed upstream) — "
        "regenerate with `python scripts/make_ci_fixtures.py`."
    )


def test_committed_incoming_refs_slice_matches_live() -> None:
    gen = _load_generator()
    live = gen.incoming_refs_slice(
        json.loads((gen.D4DATA_SRC / gen.INCOMING_REFS_REL).read_text()),
        gen.wholegraph_snoids(),
    )
    committed = json.loads((gen.D4_DEST / gen.INCOMING_REFS_REL).read_text())
    assert committed == live, (
        "committed incomingSnoReferences slice is STALE (a shipped file's sno or "
        "its incoming refs changed) — regenerate with "
        "`python scripts/make_ci_fixtures.py`."
    )


def test_committed_setitembonus_matches_git() -> None:
    """SetItemBonus (group 109) is sparse-excluded from the working tree, so the
    committed fixture files are checked against the vendor git HEAD they were
    materialised from."""
    gen = _load_generator()
    from_git = gen.setitembonus_from_git()
    committed = {
        str(p.relative_to(gen.D4_DEST)).replace("\\", "/")
        for p in (gen.D4_DEST / gen.SETITEMBONUS_SUBDIR).rglob("*.set.json")
    }
    assert committed == set(from_git), (
        "committed SetItemBonus file set drifted from vendor git — regenerate with "
        f"`python scripts/make_ci_fixtures.py`.\n  missing: {sorted(set(from_git) - committed)}"
        f"\n  stale extra: {sorted(committed - set(from_git))}"
    )
    drifted = [
        rel for rel, content in from_git.items()
        if (gen.D4_DEST / rel).read_text() != content
    ]
    assert not drifted, (
        "committed SetItemBonus is STALE vs vendor git HEAD — regenerate with "
        f"`python scripts/make_ci_fixtures.py`.\n  drifted: {drifted}"
    )


def test_committed_gbid_slice_matches_live() -> None:
    gen = _load_generator()
    live = gen.gbid_slice(json.loads((gen.D4DATA_SRC / gen.GBID_REL).read_text()))
    committed = json.loads((gen.D4_DEST / gen.GBID_REL).read_text())
    assert committed == live, (
        "committed GBID slice is STALE (group(s) changed upstream) — regenerate "
        "with `python scripts/make_ci_fixtures.py`."
    )


def test_committed_catalog_slice_matches_live() -> None:
    """The committed catalog slice equals a fresh slice of the live dump. Reports
    which top-level keys / pinned entries drifted rather than a 2 MB blob diff."""
    gen = _load_generator()
    live_data = json.loads(gen.CATALOG_SRC.read_text())
    fresh = gen.catalog_slice(live_data)
    committed = json.loads((gen.CAT_DEST / "data.min.json").read_text())

    assert set(committed) == set(fresh), (
        "catalog fixture top-level keys drifted — regenerate with "
        f"`python scripts/make_ci_fixtures.py`.\n  missing: {sorted(set(fresh) - set(committed))}"
        f"\n  stale extra: {sorted(set(committed) - set(fresh))}"
    )
    drifted = [k for k in fresh if committed.get(k) != fresh[k]]
    assert not drifted, (
        "committed catalog slice is STALE vs live data.min.json — regenerate with "
        f"`python scripts/make_ci_fixtures.py`.\n  drifted keys: {drifted}"
    )
