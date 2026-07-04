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


# ---- PURE: fix 1 — seal equip-gate skip surfaces the real gameplay condition ---
# Every seal desc OPENS with the always-true equip gate ('While <Name> Charm
# equipped'); first-While-wins captured it and dropped the real gameplay gate a
# seal carries after it (PR #83 review). The equip gate is skipped as a condition
# CANDIDATE, so Tenacity's real 'Barrier active' gate surfaces, and seals with no
# gameplay gate resolve to None — never the structural equip gate.
_SEAL_CONDITIONS = [
    ("Talisman_SealAffix_Normal_Tenacity_01", "Barrier active",
     "While Tenacity Charm equipped, you gain 10%\\[x\\] increased Damage while you "
     "have Barrier active."),
    # #13 part (a): the enemy-state postfix 'to enemies affected by <X>' is now
    # captured as the mult's target condition (was global — a scorer-inflation gap).
    ("Talisman_SealAffix_Normal_Malice_01", "target: affected by your Damage Over Time",
     "While Malice Charm equipped, you deal 10%\\[x\\] increased damage to enemies "
     "affected by your Damage Over Time effect."),
    ("Talisman_SealAffix_Normal_Bravery_02", None,
     "While Bravery Charm equipped, every Critical Strike grants you 2%\\[x\\] "
     "Critical Strike Damage for 3 seconds, up to 20%\\[x\\]."),
    ("Talisman_SealAffix_Normal_Clarity_03", None,
     "While Clarity Charm equipped, you gain 30%\\[x\\] increased Critical Strike "
     "Damage for 3 seconds after spending 100% of your Maximum Primary Resource."),
]


@pytest.mark.parametrize("name,cond,desc", _SEAL_CONDITIONS)
def test_seal_equip_gate_skipped_gameplay_condition_captured(name, cond, desc):
    c = _detect(desc, name)
    assert c is not None
    assert c.condition == cond
    # the structural equip gate is NEVER the captured condition
    assert not (c.condition and "Charm equipped" in c.condition)


def test_gameplay_condition_helper_skips_equip_gate():
    from kb.graph.descshapes import _gameplay_condition
    # equip gate is the only 'While' clause -> no gameplay condition
    assert _gameplay_condition("While Malice Charm equipped, you deal damage.") is None
    # equip gate + a real gate -> the real gate wins
    m = _gameplay_condition(
        "While Tenacity Charm equipped, you gain X while you have Barrier active."
    )
    assert m is not None and m.group(1).strip() == "Barrier active"
    # the 'at least N Charms equipped' variant is also an equip gate
    assert _gameplay_condition("While at least 4 Wisdom Charms equipped, you gain resource.") is None


# ---- PURE: fix 2 — the enemy must be the SUBJECT of 'take' ----------------------
def test_enemy_amp_requires_enemy_as_take_subject():
    """PR #83 review bypass: 'When an enemy hits you, you take 25%[x] increased
    damage' — the enemy is the subject of 'hits', 'you' of 'take'. The veto-bypass
    must require the enemy to be the SUBJECT of 'take', not merely present."""
    from kb.graph.descshapes import _ESCAPED_X, _escaped_enemy_amp

    def amp(desc: str) -> bool:
        m = next(_ESCAPED_X.finditer(desc))
        head = desc[max(0, m.start() - 80) : m.start()]
        tail = desc[m.end() : m.end() + 80]
        return _escaped_enemy_amp(desc, m, head, tail)

    assert amp("When an enemy hits you, you take 25%\\[x\\] increased damage.") is False
    # a real emit: the enemy IS the subject of 'take'
    assert amp(
        "Enemies hit by Dust Devils take 25%\\[x\\] increased damage from all of "
        "your other sources."
    ) is True


def test_enemy_amp_bypass_not_emitted():
    """End-to-end: with enemy_amp correctly False, the escaped-x self-damage guard
    ('take' governs the bracket, no offensive redirection) rejects the bypass."""
    assert _detect(
        "When an enemy hits you, you take 25%\\[x\\] increased damage.", "bypass"
    ) is None


# ---- PURE: fix 3 — escaped-x carries a proc gate mirroring SetTierMult.proc -----
def test_escaped_proc_gate_detected():
    """A 'When…' proc clause governing the bracket sets clause.proc, so the two
    set-power scanners agree on proc gating (PR #88 reconciliation)."""
    c = _detect(
        "When you try to Crowd Control an unCCable enemy, you gain 500%\\[x\\] "
        "increased damage for 10 seconds.",
        "Talisman_SetPower_Pala01_03",
    )
    assert c is not None and c.proc is True
    # a plain static mult carries no proc gate
    c2 = _detect(" Zealot Skills deal 200%\\[x\\] increased damage.", "Talisman_SetPower_Pala02_03")
    assert c2 is not None and c2.proc is False


# ---- PURE: pipeline loop 2 #13 — condition-capture completeness ---------------
# The families the flat While-only _CONDITION regex never saw, which folded
# UNCONDITIONALLY into the worn product and would inflate the scorer arm. All
# captured via the shared clause-scoped helper so escaped-x, pipe-x and set_tier
# agree; scoped to the bracket's OWN clause so a gate in a different clause /
# sentence cannot attach to it (the Warlock04_03 sub-clause trap below).
_ENEMY_STATE_CASES = [
    # (desc, expected normalized condition)
    ("You apply more Chill and deal 20%\\[x\\] increased damage to Chilled enemies.",
     "target: Chilled"),
    ("Your Jaguar Skills deal 30%\\[x\\] increased damage to Injured enemies.",
     "target: Injured"),
    ("Upheaval deals 40%\\[x\\] increased damage to Burning enemies, and also ignites the ground.",
     "target: Burning"),
    ("You deal 50%\\[x\\] increased damage to Crowd Controlled enemies.",
     "target: Crowd-Controlled"),
    ("Your Werewolf Skills deal 50%\\[x\\] bonus damage to marked enemies.",
     "target: Marked"),
    # 'affected by' family (Malice's shape) + 'that are' relative-clause phrasing
    ("You deal 10%\\[x\\] increased damage to enemies affected by your Damage Over Time effect.",
     "target: affected by your Damage Over Time"),
    ("You deal 15%\\[x\\] increased damage to enemies that are Hindered or Weakened.",
     "target: Hindered or Weakened"),
]


@pytest.mark.parametrize("desc,cond", _ENEMY_STATE_CASES)
def test_enemy_state_target_condition(desc, cond):
    """Part (a): 'to <State> enemies' / 'to enemies affected by <X>' postfix
    qualifiers become a normalized 'target:' condition (was global)."""
    c = _detect(desc, "X")
    assert c is not None and c.condition == cond


_TRIGGER_CASES = [
    # (desc, expected normalized trigger) — part (b)
    ("Every 15 kills in the last 8 seconds increases your damage by 2%\\[x\\].",
     "trigger: every 15 kills"),
    ("You gain 30% Movement Speed if there are less than 3 enemies nearby, or 10%\\[x\\] "
     "increased Damage otherwise.", "trigger: 3+ enemies nearby"),
    ("You deal 10%\\[x\\] increased Damage if there are at least 5 enemies nearby.",
     "trigger: 5+ enemies nearby"),
]


@pytest.mark.parametrize("desc,cond", _TRIGGER_CASES)
def test_kill_window_and_crowd_size_trigger(desc, cond):
    """Part (b): kill-window / crowd-size population gates become a normalized
    'trigger:' condition — the mult only holds inside the streak / pack."""
    c = _detect(desc, "X")
    assert c is not None and c.condition == cond


# ---- PURE: part (c) — shared clause-bound reconciles the 4 disagreements ------
# Each fixes a divergent-sentence-bound bug (set_tier stripped the trailing
# period → missed an end-of-sentence gate; escaped used m.end()+80 → over-reached
# into the next sentence / a decimal / a downside clause). The desc is the real
# set-power text; the expected condition is what BOTH scanners now agree on.
_DISAGREEMENT_CASES = [
    # Necro03_01: end-of-sentence gate set_tier missed (period-stripped sentence).
    ("Your Blood Skills deal 60%\\[x\\] increased damage while Fortify is actively healing you.",
     "Fortify is actively healing you"),
    # Necro05_03: the gate is in the NEXT sentence — it governs Minions, not the mult.
    ("Army of the Dead deals 450%\\[x\\] increased damage. \r\n While Army of the Dead is "
     "active, your Minions are larger.", None),
    # Spirit04_03: '1.5s' decimal must not truncate; the gate is 'moving'.
    ("Your Eagle Skills deal 200%\\[x\\] increased damage while moving and for 1.5 seconds after.",
     "moving"),
    # Warlock03_03: 'but' ends the gate clause — no over-capture into the downside.
    ("Your Abyss Skill damage is increased by 350%\\[x\\] while you have Shadowform but each "
     "cast consumes 1 stack.", "Shadowform"),
]


@pytest.mark.parametrize("desc,cond", _DISAGREEMENT_CASES)
def test_clause_bound_reconciles_disagreements(desc, cond):
    c = _detect(desc, "Talisman_SetPower_X")
    got = c.condition if c else None
    assert got == cond


def test_warlock04_03_subclause_gate_not_attached_to_base_mult():
    """The hardest regression pin (PR #89 regressed it): a sub-clause 'while' gate
    after a comma governs the sub-clause verb ('doubled'), NOT the base mult, so
    the base 200%[x] stays unconditional. The clause helper scopes the gate to its
    own clause (forward stop at the comma)."""
    c = _detect(
        "You deal 200%\\[x\\] increased damage to enemies in Base Sigil Skills, doubled "
        "while the Power Within is unleashed.",
        "Talisman_SetPower_Warlock04_03",
    )
    assert c is not None and c.condition is None


def test_subclause_doubled_gate_generalizes():
    """The same sub-clause trap on a pipe-x-style desc: 'doubled while at 3 or more
    stacks of Fervor' governs 'doubled', not the base Zealot mult."""
    c = _detect(
        "Zealot Skills deal 100%\\[x\\] increased damage, doubled while at 3 or more stacks of Fervor.",
        "legendary_paladin_084",
    )
    assert c is not None and c.condition is None


def test_compound_equip_gate_yields_gameplay_gate():
    """PR #89 latent risk 1: a gameplay gate compounded onto the structural equip
    gate ('While <X> Charm equipped and <gate>') must survive — the equip half is
    skipped, the 'and'-joined gate is recovered (not swallowed to None)."""
    c = _detect(
        "While Wisdom Charm equipped and you have Barrier active, you gain 10%\\[x\\] "
        "increased damage.",
        "Talisman_SealAffix_Legendary_Wisdom_01",
    )
    assert c is not None and c.condition == "Barrier active"


def test_enemy_amp_comma_parenthetical_still_detected():
    """PR #89 latent risk 2: a comma parenthetical between the enemy subject and
    'take' ('Enemies, already Vulnerable, take N%[x] ...') must not over-tighten
    the enemy-as-subject scan into missing the amp — it still emits, enemy_amp."""
    from kb.graph.descshapes import _ESCAPED_X, _escaped_enemy_amp

    desc = ("Enemies, already Vulnerable, take 25%\\[x\\] increased damage from you.")
    m = next(_ESCAPED_X.finditer(desc))
    head = desc[max(0, m.start() - 80) : m.start()]
    tail = desc[m.end() : m.end() + 80]
    assert _escaped_enemy_amp(desc, m, head, tail) is True
    c = _detect(desc, "synthetic_amp_comma")
    assert c is not None and c.enemy_amp is True


# ---- PURE: part (d) — 'by another / by an additional' adverb family ----------
_ADVERB_CASES = [
    ("their damage is increased by another 25%\\[x\\].", "legendary_barb_118"),
    ("Each enemy inside the Tornado increases the damage by an additional 10%\\[x\\].",
     "legendary_druid_110"),
]


@pytest.mark.parametrize("desc,name", _ADVERB_CASES)
def test_by_another_additional_adverb_recovered(desc, name):
    """Part (d): the adverb interposed between 'by' and the bracket no longer drops
    the mult (the old `by\\s*$` anchor missed it)."""
    assert _detect(desc, name) is not None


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


# ---- LIVE pins for the tag-honesty batch (fixes 1-3) -------------------------
# Each pin is per-entry gated (the CI fixture ships only a subset — #83 lesson):
# the equip-gate/enemy-subject/proc LOGIC is covered CI-runnably by the pure tests
# above; these confirm it against the real catalog when the data is present.
@_needs_catalog
def test_seal_conditions_live():
    """Fix 1 on the live catalog: NO escaped-x seal carries the structural 'Charm
    equipped' gate as its condition; Tenacity_01 surfaces its 'Barrier active' gate,
    and the gateless seals resolve to None (equip gate skipped)."""
    seals = {
        n: e for n, e in scan_escaped_x_mults().items()
        if n.startswith("Talisman_SealAffix_")
    }
    if not seals:
        pytest.skip("no escaped-x seals in the catalog subset")
    # invariant across every seal present in this catalog
    for n, e in seals.items():
        assert not (e.condition and "Charm equipped" in e.condition), n
    # the specific pins, each guarded (the fixture ships only a subset)
    if "Talisman_SealAffix_Normal_Tenacity_01" in seals:
        assert seals["Talisman_SealAffix_Normal_Tenacity_01"].condition == "Barrier active"
    # #13 part (a): Malice's 'to enemies affected by your DoT' is now a target gate.
    if "Talisman_SealAffix_Normal_Malice_01" in seals:
        assert (
            seals["Talisman_SealAffix_Normal_Malice_01"].condition
            == "target: affected by your Damage Over Time"
        )
    for n in (
        "Talisman_SealAffix_Normal_Bravery_02",
        "Talisman_SealAffix_Normal_Clarity_03",
    ):
        if n in seals:
            assert seals[n].condition is None, n


@_needs_catalog
def test_enemy_amp_live_emits_preserved():
    """Fix 2 tightens the enemy-as-subject rule but changes nothing LIVE — the 4
    real enemy-amp emits are unchanged, and no new one crept in (PR #83 regression
    pin)."""
    out = scan_escaped_x_mults()
    expected = {
        "S05_BSK_Generic_005",
        "Talisman_SetPower_Rogue03_03",
        "legendary_barb_019",
        "s2_temp_unique_005_1",
    }
    present = expected & set(out)
    if not present:
        pytest.skip("enemy-amp emits not in the catalog subset")
    amp = {n for n, e in out.items() if e.enemy_amp}
    assert present <= amp  # every expected emit still emits with enemy_amp
    assert amp <= expected  # and nothing UNEXPECTED became an enemy-amp emit


@_needs_catalog
def test_proc_gate_reconciled_with_set_tier():
    """Fix 3: the two set-power scanners now AGREE on proc gating. Pala01_03 (SetTier
    proc=True vs escaped proc=None before) and Rogue01_01 both carry proc=True in
    both scanners."""
    esc = scan_escaped_x_mults()
    st = scan_set_tier_mults()
    checked = 0
    for n in ("Talisman_SetPower_Pala01_03", "Talisman_SetPower_Rogue01_01"):
        if n not in esc or n not in st:
            continue
        assert esc[n].proc is True
        assert st[n].proc is True
        assert esc[n].proc == st[n].proc
        checked += 1
    if checked == 0:
        pytest.skip("Pala01_03 / Rogue01_01 not in the catalog subset")


# ---- LIVE pins for pipeline loop 2 #13 (condition-capture completeness) -------
@_needs_catalog
def test_scanner_disagreements_zero():
    """Part (c) end-state: the shared clause-bound helper reconciles escaped-x and
    set_tier on EVERY shared set-power desc — condition/proc disagreements = 0."""
    from scripts.descshapes_escaped_x_census import scanner_disagreements

    rows = scanner_disagreements()
    assert rows == [], rows


@_needs_catalog
def test_enemy_state_flips_live():
    """Part (a): the known aspect / seal escaped-x shapes carrying an enemy-state
    postfix now flip global→conditional with a normalized 'target:' gate."""
    out = scan_escaped_x_mults()
    expected = {
        "legendary_sorc_110_x2": "target: Chilled",
        "legendary_spiritborn_001_x1": "target: Injured",
        "Talisman_SealAffix_Normal_Malice_01": "target: affected by your Damage Over Time",
    }
    present = {n: c for n, c in expected.items() if n in out}
    if not present:
        pytest.skip("enemy-state flip affixes not in the catalog subset")
    for n, cond in present.items():
        assert out[n].condition == cond, n


@_needs_catalog
def test_kill_window_and_crowd_flips_live():
    """Part (b): the kill-window unique + its charm mirror and the Lucky_03 crowd
    seal flip global→conditional with a normalized 'trigger:' gate."""
    out = scan_escaped_x_mults()
    expected = {
        "Ring_Unique_Generic_103": "trigger: every 15 kills",
        "Talisman_Charm_Affix_Ring_Unique_Generic_103": "trigger: every 15 kills",
        "Talisman_SealAffix_Normal_Lucky_03": "trigger: 3+ enemies nearby",
    }
    present = {n: c for n, c in expected.items() if n in out}
    if not present:
        pytest.skip("kill-window / crowd flip affixes not in the catalog subset")
    for n, cond in present.items():
        assert out[n].condition == cond, n


@_needs_catalog
def test_druid04_01_target_gate_agrees_across_scanners():
    """Part (a)+(c): Druid04_01's 'to marked enemies' postfix is captured as the
    SAME target gate by both set-power scanners (was None on both)."""
    esc = scan_escaped_x_mults()
    st = scan_set_tier_mults()
    n = "Talisman_SetPower_Druid04_01"
    if n not in esc or n not in st:
        pytest.skip("Druid04_01 not in the catalog subset")
    assert esc[n].condition == "target: Marked"
    assert st[n].condition == "target: Marked"


@_needs_catalog
def test_adverb_family_recovered_live():
    """Part (d): the 'by another / by an additional' adverb affixes now emit an
    escaped-x shape (were dropped by the old `by$` anchor)."""
    from kb import maxroll_catalog as mc

    catalog = set(mc.affixes())
    out = scan_escaped_x_mults()
    present = [n for n in ("legendary_barb_118", "legendary_druid_110") if n in catalog]
    if not present:
        pytest.skip("adverb-family affixes not in the catalog subset")
    for n in present:
        assert n in out, n
