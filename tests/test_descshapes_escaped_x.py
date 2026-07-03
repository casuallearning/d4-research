"""Pipeline loop #6c: escaped-x (`N%\\[x\\]`) multiplier extraction.

Two layers, mirroring the slice-A/B suites:

1. PURE corpus tests drive `_match_escaped_x_clause` on raw stripped-desc strings
   (no catalog) — the grammar, the escaped-x self-damage guard, the slice-B
   clause-scoped polarity veto, and enemy-amplification.
2. LIVE pins assert scan_escaped_x_mults() against verified shapes on the current
   catalog: the Cathan capstone (200%[x] Zealot, static-index provenance, 5pc
   SetItemBonus gate riding along), charm-seal / aspect / unique coverage, the
   value-source tag, and the negative controls (self-damage, resource-cost,
   non-damage, and the additive `%[+]` twin that must never double-count).

Escaped-x numbers are baked designer constants; value_source traces them to the
d4data arStaticValues index (Cathan 200 -> static_index:1) or 'desc_literal' when
the affix has no d4data file (seasonal temp affixes).
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import have_d4data
from kb.graph.descshapes import (
    EscapedXMult,
    _ESCAPED_X,
    _match_escaped_x_clause,
    scan_escaped_x_mults,
    scan_set_tier_mults,
)
from kb.sync_maxroll import DATA_PATH

# The pure-matcher corpus tests run EVERYWHERE — raw desc strings, no catalog.
# The LIVE pins read mc.affixes() (data/maxroll/, gitignored/absent in CI) and
# the d4data static files, so gate ONLY those, per-test, leaving the pure grammar
# coverage ungated (mirrors test_graph_descshapes.py's module gate, but scoped).
_needs_catalog = pytest.mark.skipif(
    not have_d4data() or not DATA_PATH.exists(),
    reason="vendor/d4data or Maxroll catalog not present",
)


def _detect(desc: str, name: str = "X"):
    """First escaped-x bracket whose clause is a positive player-damage mult."""
    for m in _ESCAPED_X.finditer(desc):
        c = _match_escaped_x_clause(name, desc, m)
        if c is not None:
            return c
    return None


# ---- PURE: positive player-damage escaped-x clauses (must MATCH) -------------
_POSITIVE = [
    # (name, expected_scope, desc)
    ("legendary_rogue_013", "Shadow Imbuement",
     "Shadow Imbuement deals 10%\\[x\\] increased damage per Skill Rank of the Imbued Skill."),
    ("Talisman_SealAffix_Normal_Malice_01", None,
     "While Malice Charm equipped, you deal 10%\\[x\\] increased damage to enemies "
     "affected by your Damage Over Time effect."),
    ("Talisman_SealAffix_Normal_Tenacity_01", None,
     "While Tenacity Charm equipped, you gain 10%\\[x\\] increased Damage while you "
     "have Barrier active."),
    ("s2_temp_rogue_001", "Grenade",
     "Your Grenade Skills deal 15%\\[x\\] more damage."),
    ("Talisman_SetPower_Pala02_03", "Zealot",
     " Zealot Skills deal 200%\\[x\\] increased damage."),
    # bare mult-category noun after a grant verb
    ("1HShield_Unique_Necro_100", "Critical Strike",
     "Each active Bone Storm grants 30%\\[x\\] Critical Strike Damage, up to 150%\\[x\\]."),
    # possessive 'increases its damage by [x]'
    ("1HFlail_Unique_Paladin_002", None,
     "Killing an enemy with Falling Star resets its Cooldown and increases its "
     "damage by 10%\\[x\\] for 6 seconds, stacking up to 10 times."),
]


@pytest.mark.parametrize("name,scope,desc", _POSITIVE)
def test_positive_escaped_x_matches(name, scope, desc):
    c = _detect(desc, name)
    assert c is not None, f"{name}: expected a match"
    assert c.scope == scope


# ---- PURE: enemy amplification (offensive, must MATCH with enemy_amp) --------
_ENEMY_AMP = [
    ("S05_BSK_Generic_005",
     "Distant enemies are Pulled In to you and take 15%\\[x\\] increased damage from you for 3 seconds."),
    ("s2_temp_unique_005_1",
     "Enemies affected by at least 1 of your curses take 70%\\[x\\] increased Overpower damage from you."),
    ("legendary_barb_019",
     "Enemies hit by Dust Devils take 25%\\[x\\] increased damage from all of your other sources."),
]


@pytest.mark.parametrize("name,desc", _ENEMY_AMP)
def test_enemy_amp_matches(name, desc):
    c = _detect(desc, name)
    assert c is not None and c.enemy_amp is True


# ---- PURE: negatives (must NOT match) ----------------------------------------
_NEGATIVE = [
    # self-damage: the PLAYER takes the damage (elided subject past 'but')
    ("Amulet_Unique_Generic_102",
     "You are always Berserking but take 200%\\[x\\] increased damage as Burning over 8 seconds."),
    # explicit defensive 'you take'
    ("synthetic_you_take",
     "While channeling, you take 40%\\[x\\] increased damage from all sources."),
    # resource cost — the x-mark modifies 'more Fury', not damage
    ("Amulet_Unique_Barb_104_x2",
     "Core Skills deal increased damage, but cost 25%\\[x\\] more Fury."),
    # non-damage stat — window has a stray 'damage' but the bracket is Movement
    ("Boots_Unique_Warlock_002",
     "Command Abodian deals Drag damage periodically and grants you 25%\\[x\\] Movement Speed for 10 seconds."),
    # slice-B clause veto: a defensive clause GOVERNING this bracket vetoes it
    ("synthetic_reduced",
     "Your Minions deal 20%\\[x\\] reduced damage."),
]


@pytest.mark.parametrize("name,desc", _NEGATIVE)
def test_negative_escaped_x_rejected(name, desc):
    assert _detect(desc, name) is None


def test_clause_veto_scoped_not_flat():
    """Slice-B carry-over: a PRECEDING downside clause must not poison a later
    genuine mult in the SAME desc (the veto is clause-scoped, not a flat window)."""
    desc = ("Your Minions take 30%\\[x\\] reduced damage, and you deal "
            "25%\\[x\\] increased Summon damage.")
    # the first bracket (reduced) is rejected; the second (increased) survives
    hits = [c for m in _ESCAPED_X.finditer(desc)
            if (c := _match_escaped_x_clause("necro_test", desc, m))]
    assert len(hits) == 1
    assert hits[0].scope == "Summon"


def test_additive_escaped_plus_not_matched():
    """`N%\\[+\\]` is ADDITIVE — only `N%\\[x\\]` is multiplicative. The Maximum
    Life additive twin beside a real damage mult must never be collected."""
    desc = "Every 15 kills increases your damage by 2%\\[x\\], and Maximum Life by 1%\\[+\\]."
    matches = [m.group(0) for m in _ESCAPED_X.finditer(desc)]
    assert matches == ["2%\\[x\\]"]  # the 1%[+] is invisible to the escaped-x regex


# ---- LIVE catalog pins (gated on data/maxroll + vendor/d4data) ---------------
@_needs_catalog
def test_cathan_capstone_pin():
    """Cathan Pala02_03: 200%[x] Zealot Skills, value-sourced to static_index:1,
    with the 5pc SetItemBonus gate (PR #76) riding along on the emitted shape."""
    e = scan_escaped_x_mults()["Talisman_SetPower_Pala02_03"]
    assert e.value == 2.0
    assert e.scope == "Zealot"
    assert e.value_source == "static_index:1"
    assert e.source_class == "set_power"
    assert e.required_pieces == 5


@_needs_catalog
def test_ramp_ceiling_collapsed():
    """'up to N%[x]' is the sustained ceiling, carried on the base shape's
    ramp_ceiling — never emitted as a second, double-counting mult."""
    e = scan_escaped_x_mults()["1HFocus_Unique_Warlock_002"]
    assert e.value == pytest.approx(0.10)
    assert e.ramp_ceiling == pytest.approx(0.50)


@_needs_catalog
def test_source_class_and_gate_by_universe():
    out = scan_escaped_x_mults()
    assert out["Talisman_SealAffix_Normal_Malice_01"].source_class == "set_seal"
    assert out["legendary_rogue_013"].source_class == "aspect"
    assert out["1HShield_Unique_Necro_100"].source_class == "unique"
    # piece gate is set_power-only (a seal/aspect/unique is not group-109 gated)
    assert out["Talisman_SealAffix_Normal_Malice_01"].required_pieces is None
    assert out["legendary_rogue_013"].required_pieces is None


@_needs_catalog
def test_value_source_static_index_provenance():
    out = scan_escaped_x_mults()
    # Malice's 10%[x] traces to arStaticValues[0] == 0.10 (fraction form)
    assert out["Talisman_SealAffix_Normal_Malice_01"].value_source == "static_index:0"
    # a seasonal temp affix has no d4data file -> honest 'desc_literal'
    assert out["s2_temp_rogue_001"].value_source == "desc_literal"


@_needs_catalog
@pytest.mark.parametrize("name", [
    "Amulet_Unique_Generic_102",             # self-damage (Burning)
    "Talisman_Charm_Affix_Amulet_Unique_Generic_102",
    "Amulet_Unique_Barb_104_x2",             # resource cost
    "Boots_Unique_Warlock_002",              # movement speed
])
def test_live_negative_controls_absent(name):
    assert name not in scan_escaped_x_mults()


@_needs_catalog
def test_additive_twin_not_double_counted_live():
    """Ring_Unique_Generic_103 carries a real 2%[x] damage mult beside an additive
    1%[+] Maximum Life — the shape must be the 2%[x] mult, not 0.03 (2+1)."""
    e = scan_escaped_x_mults()["Ring_Unique_Generic_103"]
    assert e.value == pytest.approx(0.02)


@_needs_catalog
def test_sorc03_03_boundary_owned_by_set_tier():
    """Cain's Sorc03_03 uses 'increased TO 400%[x]' supersede phrasing, which the
    general clean-clause grammar intentionally does not model (no non-setpower
    affix uses it); scan_set_tier_mults — authoritative for set-power scoring —
    catches it. Documents the boundary so a future consumer knows where to look."""
    assert "Talisman_SetPower_Sorc03_03" not in scan_escaped_x_mults()
    assert scan_set_tier_mults()["Talisman_SetPower_Sorc03_03"].value == pytest.approx(4.0)


@_needs_catalog
def test_all_shapes_are_typed_and_fractional():
    """No shape leaks a percent-integer value or an unknown source class."""
    classes = {"set_power", "set_seal", "aspect", "legendary", "unique",
               "charm_mirror", "generic"}
    for e in scan_escaped_x_mults().values():
        assert isinstance(e, EscapedXMult)
        assert 0.0 < e.value < 20.0  # fractions, never a raw 200
        assert e.source_class in classes


@_needs_catalog
def test_paragon_out_of_surface():
    """Paragon nodes carry ZERO escaped-x and are not in the descshapes input
    surface (mc.affixes()); slice scoped to affix/set descs, paragon deferred."""
    assert all(not n.startswith("Paragon_") for n in scan_escaped_x_mults())
