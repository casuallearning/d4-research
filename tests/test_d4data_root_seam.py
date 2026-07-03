"""The injectable data-root seam (kb.graph.d4data).

Runs everywhere (needs no full corpus): it switches the active root to the
committed CI fixture subset and to a bare tmp dir, asserting the path proxies,
the downstream captured/derived constants, and the parse caches all follow —
then that everything restores. This is the seam that lets build_effect_graph /
decompose_build tests run against a curated fixture and lets the historical
calibration certify against era-frozen formulas.
"""

from __future__ import annotations

import pytest

from kb.db import REPO_ROOT
import kb.graph.d4data as d4

FIXTURE = REPO_ROOT / "tests" / "fixtures" / "d4data_subset"

pytestmark = pytest.mark.skipif(
    not FIXTURE.is_dir(), reason="committed d4data fixture subset missing"
)


def test_proxy_constants_follow_the_switch():
    """The module-level path constants are proxies that resolve against the
    ACTIVE root, so a switch reaches them without re-import."""
    default_root = str(d4.D4DATA_ROOT)
    with d4.use_d4data_root(FIXTURE):
        assert str(d4.D4DATA_ROOT) == str(FIXTURE)
        assert str(d4.AFFIX_DIR).startswith(str(FIXTURE))
        assert str(d4.POWER_DIR).startswith(str(FIXTURE))
        assert d4.is_fixture_subset()  # the fixture carries the marker
    assert str(d4.D4DATA_ROOT) == default_root


def test_downstream_captured_and_derived_constants_follow():
    """Constants captured at import in other modules — directly
    (talisman.POWER_DIR) or derived (conditions.CONDITION_DIR,
    setbonus.SETITEMBONUS_DIR, paragon.GLYPH_AFFIX_DIR, items.ITEM_DIR) — are
    the same proxies, so they track the switch too (the whole point of the
    proxy over a plain rebind)."""
    import kb.graph.conditions as conditions
    import kb.graph.items as items
    import kb.graph.paragon as paragon
    import kb.graph.setbonus as setbonus
    import kb.graph.talisman as talisman

    derived = [
        conditions.CONDITION_DIR,
        setbonus.SETITEMBONUS_DIR,
        paragon.GLYPH_AFFIX_DIR,
        paragon.NODE_DIR,
        items.ITEM_DIR,
        talisman.POWER_DIR,
        talisman.AFFIX_DIR,
    ]
    before = [str(c) for c in derived]
    with d4.use_d4data_root(FIXTURE):
        for const in derived:
            assert str(const).startswith(str(FIXTURE)), const
    # restore returns each derived constant to its pre-switch value (which is
    # itself the fixture when CI already resolves to it — so compare to that,
    # not to fixture-absence).
    assert [str(c) for c in derived] == before


def test_have_d4data_reflects_the_active_root(tmp_path):
    """Switching to a bare dir (no Affix tree) makes have_d4data() False for the
    duration; restoring flips it back — proving the resolver reads the override,
    not a frozen import-time value."""
    with d4.use_d4data_root(tmp_path):
        assert not d4.have_d4data()
    with d4.use_d4data_root(FIXTURE):
        assert d4.have_d4data()


def test_caches_drop_on_switch():
    """A memoised loader must not leak a parse across a root switch. Under the
    fixture, attribute_formula_entries() returns the fixture table; after
    restore it returns the real table — different objects, proving cache_clear
    fired on both transitions."""
    if not d4.have_d4data():
        pytest.skip("no d4data root resolvable at all")
    before = d4.attribute_formula_entries()
    with d4.use_d4data_root(FIXTURE):
        under = d4.attribute_formula_entries()
        assert under is not before  # cache cleared on enter
    after = d4.attribute_formula_entries()
    assert after is not under  # cache cleared on exit


def test_nesting_restores_to_enclosing_override(tmp_path):
    """use_d4data_root restores to the enclosing override, not unconditionally
    to the default."""
    with d4.use_d4data_root(FIXTURE):
        assert str(d4.D4DATA_ROOT) == str(FIXTURE)
        with d4.use_d4data_root(tmp_path):
            assert str(d4.D4DATA_ROOT) == str(tmp_path)
        assert str(d4.D4DATA_ROOT) == str(FIXTURE)  # back to the outer, not default


def test_set_and_reset_roundtrip():
    """The explicit (non-context-manager) API restores cleanly."""
    default_root = str(d4.D4DATA_ROOT)
    d4.set_d4data_root(FIXTURE)
    try:
        assert str(d4.D4DATA_ROOT) == str(FIXTURE)
    finally:
        d4.reset_d4data_root()
    assert str(d4.D4DATA_ROOT) == default_root
