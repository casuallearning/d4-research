"""Roadmap #2b: scope -> damage-path resolver, validated against the 8-class harvest.

`resolve_scope(scope, class)` is replayed over EVERY row of
all_scope_resolutions (219 rows). Two groups:

  GROUP A (205 rows): string + class-deterministic. Asserted EXACTLY — category
  must match the harvest, and any resolved token must be the one the harvest
  names. This is the corpus regression lock.

  GROUP B (14 rows): documented, justified deviations from the literal harvest
  flag. Every entry carries its reason. Four kinds:
    (1) CLASS GATE — the harvest agent for Druid/Necromancer resolved a
        cross-class skill's STRING to another class's power without applying the
        gate the spec mandates (a Druid build's 'Fireball' is a classFilter leak
        to Sorcerer_Fireball, not a Druid path). The Sorcerer/Warlock agents
        marked the identical-source skills unresolvable — so the harvest
        CONTRADICTS ITSELF on these. The gate is derivable from data (a power's
        owning class is a fact), so the resolver applies it: cross-class ->
        unresolvable. Same for Druid 'Summon' (a Necro tag; Druid's analogue is
        Companion).
    (2) BUILD-LOADOUT GATE DEFERRED TO 2c — 'Fire Skill Casts' resolves to the
        Skill_Fire tag at the string level; whether it APPLIES depends on the
        build running Fire (the Gladiator-scope safety rule, which needs the full
        loadout and lives in decompose). 'Burning' resolves to the fire-DoT
        element string-level; its enemy-state reading is clause context at 2c.
    (3) STRING-INTERFACE GLOBAL, folding deferred to 2c — scope=None resolves to a
        global BUCKET target (the only defensible call when resolve_scope cannot
        see the desc). resolvable=True here does NOT license 2c to fold it: the
        PR #68 review's 14-affix Warlock census found 0/14 None mults genuinely
        global — they are upstream oblique-subject recovery FAILURES (the skill
        name is a disconnected sentence subject). The Warlock harvest agent's
        'unresolvable' flag was in fact MORE correct than a blind global fold;
        the resolver returns global with reason='global_unverified' so 2c gates
        the fold behind a genuine-global check (default list-don't-fold).
    (4) HARVEST FALSE-NEGATIVE — the harvest marked a scope unresolvable because
        it searched for a same-named token that does not exist, missing the real
        primary-data path (loop3 #23): 'Judicator' -> Skill_Divine (the seal's
        Per_Skill_Tag arg; there is no Skill_Judicator), 'Falling Star' ->
        S12_Wanderer_Paladin_FallingStar (the 'Wanderer' dev-codename stem). Both
        now resolvable=True.
    Plus one cosmetic category-label difference ('Corrupting and Frostbite':
    harvest 'damage_type/R=False' vs resolver 'unresolvable/no_path' — both mean
    DO NOT FOLD, which is all that matters downstream).

Self-skips without vendor/d4data (the power index + GBID-56 anchor need it).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")

_FX = json.loads(
    (Path(__file__).parent / "data" / "chain_extractor_corpus.json").read_text()
)
_ROWS = [
    (cls, row)
    for cls, rows in _FX["all_scope_resolutions"].items()
    for row in rows
]

# (class, scope) -> (expected_category, expected_resolvable, why). The resolver's
# documented behavior; each row's deviation from the literal harvest flag is
# justified in the module docstring above.
GROUP_B: dict[tuple[str, str], tuple[str, bool, str]] = {
    # (1) class gate — cross-class skill leaking via a broad classFilter
    ("Druid", "Fireball"): ("unresolvable", False, "gate: Sorcerer skill"),
    ("Druid", "Rapid Fire"): ("unresolvable", False, "gate: Rogue skill"),
    ("Druid", "Upheaval"): ("unresolvable", False, "gate: Barbarian skill"),
    ("Druid", "Summon"): ("unresolvable", False, "gate: Necro tag, Druid uses Companion"),
    ("Necromancer", "Fireball"): ("unresolvable", False, "gate: Sorcerer skill"),
    ("Necromancer", "Rapid Fire"): ("unresolvable", False, "gate: Rogue skill"),
    ("Necromancer", "Upheaval"): ("unresolvable", False, "gate: Barbarian skill"),
    # (2) build-loadout gate deferred to 2c
    ("Barbarian", "Fire Skill Casts"): ("skill_tag", True, "Skill_Fire; element gate at 2c"),
    ("Warlock", "Fire Skill Casts"): ("skill_tag", True, "Skill_Fire; element gate at 2c"),
    ("Barbarian", "Burning"): ("damage_type", True, "fire-DoT; enemy-state is clause ctx at 2c"),
    # (4) HARVEST FALSE-NEGATIVE, corrected from primary data (loop3 #23). The
    # harvest flagged these unresolvable because it looked for a same-named token
    # that does not exist — but the real path is derivable:
    #   Judicator: seal Talisman_SealAffix_Set_Paladin_03 scales off
    #     Per_Skill_Tag(Skill_Divine) — 'Judicator' Skills carry Skill_Divine, not
    #     a (nonexistent) Skill_Judicator. Resolves to that tag.
    #   Falling Star: S12_Wanderer_Paladin_FallingStar IS the power stem (the
    #     'Wanderer' dev-codename seasonal prefix, like X1_Barbarian_WeaponThrow);
    #     aliased to it.
    ("Paladin", "Judicator"): ("skill_tag", True, "seal Per_Skill_Tag=Skill_Divine; not Skill_Judicator"),
    ("Paladin", "Falling Star"): ("specific_skill", True, "S12_Wanderer_Paladin_FallingStar power stem"),
    # (3) string-interface global; folding gated to 2c (0/14 Warlock None genuinely global)
    ("Warlock", "None"): ("bucket", True, "global target string-level; 2c must verify before folding"),
    ("Necromancer", "Corrupting and Frostbite"): ("unresolvable", False, "partial DoT — do not fold"),
}

_GROUP_A = [(c, r) for c, r in _ROWS if (c, r["scope"]) not in GROUP_B]
_GROUP_B = [(c, r) for c, r in _ROWS if (c, r["scope"]) in GROUP_B]


def _id(pair):
    c, r = pair
    return f"{c}:{r['scope'][:28]}"


@pytest.mark.parametrize("pair", _GROUP_A, ids=_id)
def test_group_a_exact(pair):
    """String+class-deterministic harvest rows: category exact, and a resolvable
    row's resolved token(s) must be the path the harvest names."""
    from kb.graph.scope_resolve import resolve_scope

    cls, row = pair
    st = resolve_scope(row["scope"], cls)
    assert st.category == row["category"], (
        f"{cls}/{row['scope']!r}: category {st.category} != harvest {row['category']}"
    )
    if not row["resolvable"]:
        assert not st.resolvable
        return
    assert st.resolvable
    prose = row["d4data_target"].lower()
    if st.category == "bucket":
        # bucket keys ('crit_damage'/'global'/...) are internal; the harvest prose
        # carries the human form — assert the concept is present.
        concept = {"crit_damage": "crit", "vulnerable": "vulnerable",
                   "overpower": "overpower", "global": "global"}[st.target[0]]
        assert concept in prose, f"{cls}/{row['scope']!r}: {concept!r} not in prose"
    elif st.category == "damage_type":
        # element name, 'eDamageType', 'element', or 'complement' in the prose
        assert any(t in prose for t in st.target) or any(
            w in prose for w in ("edamagetype", "element", "complement")
        ), f"{cls}/{row['scope']!r}: no element evidence in prose"
    else:  # skill_tag / specific_skill -> the exact token/stem is in the prose
        assert all(t.lower() in prose for t in st.target), (
            f"{cls}/{row['scope']!r}: {st.target} not all in prose {prose[:80]!r}"
        )
    if st.intersect:  # two-axis compound: the bucket concept is also named
        assert "crit" in prose or "vulnerable" in prose or "overpower" in prose


@pytest.mark.parametrize("pair", _GROUP_B, ids=_id)
def test_group_b_documented(pair):
    """Justified deviations: the resolver matches its DOCUMENTED behavior (the
    class gate / 2c-deferred loadout gate / spec bucket rule), not the literal
    harvest flag. The deviation reason lives in GROUP_B + the module docstring."""
    from kb.graph.scope_resolve import resolve_scope

    cls, row = pair
    exp_cat, exp_res, _why = GROUP_B[(cls, row["scope"])]
    st = resolve_scope(row["scope"], cls)
    assert st.category == exp_cat
    assert st.resolvable == exp_res


def test_class_gate_is_symmetric():
    """The gate's load-bearing property: the SAME scope resolves for its owning
    class and is unresolvable (cross_class_leak) for a class that only catches it
    via a broad classFilter. This is why class_name is an input."""
    from kb.graph.scope_resolve import resolve_scope

    own = resolve_scope("Fireball", "Sorcerer")
    assert own.category == "specific_skill" and own.target == ("Sorcerer_Fireball",)
    for other in ("Druid", "Necromancer", "Warlock", "Barbarian"):
        leak = resolve_scope("Fireball", other)
        assert leak.category == "unresolvable" and leak.reason == "cross_class_leak"
        assert "Sorcerer" in leak.leak_class


def test_warlock_demonform_rename_resolves_via_tag():
    """Warlock Demonform display names have NO same-named power file; they resolve
    through the Skill_Warlock_<X> tag carried by exactly one base power."""
    from kb.graph.scope_resolve import resolve_scope

    for disp, stem in (
        ("Dread Claws", "Warlock_ShadowShred"),
        ("Doom", "Warlock_HexCast"),
        ("Tyrant's Grasp", "Warlock_DemonicGrasp"),  # possessive 's kept in tag
        ("Hell Fracture", "Warlock_Fissure"),
    ):
        st = resolve_scope(disp, "Warlock")
        assert st.category == "specific_skill" and st.target == (stem,), disp


def test_compound_and_union_shapes():
    """Two-axis intersection, tag union, element union, and the Non-Physical
    complement each produce the right shape."""
    from kb.graph.scope_resolve import resolve_scope

    pyc = resolve_scope("Pyromancy Critical Strike", "Sorcerer")
    assert pyc.category == "skill_tag" and pyc.target == ("Skill_Fire",)
    assert pyc.intersect == "crit_damage"

    tg = resolve_scope("Trap and Grenade", "Rogue")
    assert tg.category == "skill_tag" and set(tg.target) == {"Skill_Trap", "Skill_Grenade"}

    sc = resolve_scope("Shadow and Cold", "Necromancer")
    assert sc.category == "damage_type" and set(sc.target) == {"shadow", "cold"}

    npc = resolve_scope("Non-Physical", "Rogue")
    assert npc.category == "damage_type" and "physical" not in npc.target and len(npc.target) == 6


def test_plural_singular_and_possessive_naming():
    """The game names skills inconsistently across the singular/plural/possessive
    axes; the bidirectional key index collides them regardless of direction."""
    from kb.graph.scope_resolve import resolve_scope

    cases = [
        ("Charged Bolts", "Sorcerer", "Sorcerer_ChargedBolt"),   # plural scope, singular file
        ("Dancing Bolt", "Druid", "Druid_DancingBolts"),         # singular scope, plural file
        ("Ground Stomp's", "Barbarian", "Barbarian_GroundStomp"),  # possessive
        ("Returning Tornadoes", "Druid", "Druid_Tornado"),       # leading adjective + -oes
        ("Pestilent Swarms", "Spiritborn", "Spiritborn_Swarm"),  # leading adjective + plural
    ]
    for scope, cls, stem in cases:
        st = resolve_scope(scope, cls)
        assert st.category == "specific_skill" and st.target == (stem,), scope


def test_skill_tag_tokens_are_anchored_to_gbid_group_56():
    """First-principles guard: every token the curated skill_tag map can emit must
    be a REAL member of d4data GBID group 56 (the canonical skill-tag registry /
    seal universe). A stale or mistyped token fails here, not silently downstream.
    Subpower_*/Keyword_* tokens are also group-56 registered."""
    from kb.graph.d4data import _gbid
    from kb.graph.scope_resolve import (
        _ELEMENT_SKILL_TAG,
        _TAG_BY_CLASS,
        _TAG_GENERIC,
    )

    g56 = {n for lst in _gbid().get("56", {}).values() for n in lst}
    tokens = set(_TAG_GENERIC.values()) | set(_ELEMENT_SKILL_TAG.values())
    for m in _TAG_BY_CLASS.values():
        tokens |= set(m.values())
    missing = {t for t in tokens if t not in g56}
    assert not missing, f"skill_tag tokens not in GBID group 56: {missing}"


def test_none_scope_is_global_but_flagged_unverified():
    """The 2c contract for an absent scope: it resolves to a global BUCKET target
    (resolvable — the only defensible string-interface call), but with
    reason='global_unverified' so 2c MUST confirm the source desc is genuinely
    unscoped before folding it into the whole-build product. 0/14 Warlock None
    affixes are genuinely global (PR #68 review) — most are oblique-subject
    recovery failures, so a blind global fold over-applies."""
    from kb.graph.scope_resolve import resolve_scope

    for scope in (None, "None", "none", "None (global/unscoped)"):
        st = resolve_scope(scope, "Warlock")
        assert st.category == "bucket" and st.target == ("global",)
        assert st.resolvable and st.reason == "global_unverified"


def test_unresolvable_never_carries_a_fold_target():
    """The conservative discipline: an unresolvable scope must not hand 2c a
    foldable target tuple for the resolvable categories (it lists, never
    multiplies). A partial-element remainder may carry element NAMES for audit but
    stays resolvable=False."""
    from kb.graph.scope_resolve import resolve_scope

    for scope, cls in (("Stored", "Sorcerer"), ("Wing Strike", "Paladin"),
                        ("Knocked Down", "Rogue"), ("Inner Sight", "Rogue")):
        st = resolve_scope(scope, cls)
        assert st.category == "unresolvable" and not st.resolvable and st.target == ()
