"""Nucleus scorer v1 — wiring gate + the Resolve discovery gate
(self-skips without d4data)."""

from __future__ import annotations

from pathlib import Path

import pytest

from kb.graph.d4data import have_d4data

pytestmark = pytest.mark.skipif(not have_d4data(), reason="vendor/d4data not present")


@pytest.fixture(scope="module")
def barb():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    return score_nuclei(build_effect_graph("Barbarian"))


@pytest.fixture(scope="module")
def spiritborn():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    return score_nuclei(build_effect_graph("Spiritborn"))


@pytest.fixture(scope="module")
def paladin():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    return score_nuclei(build_effect_graph("Paladin"))


@pytest.fixture(scope="module")
def warlock():
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    return score_nuclei(build_effect_graph("Warlock"))


def test_scorer_source_is_unseeded():
    """No nucleus component name OR SNO id may appear in scorer LOGIC (the
    module docstring may discuss the gates; logic may not know any answer)."""
    for module in ("kb/graph/scorer.py", "kb/graph/tempers.py"):
        src = Path(module).read_text()
        logic = src.split('"""', 2)[2]  # strip module docstring only
        for forbidden in ("Tidal", "Banished", "DamagePerStack", "Generic_101",
                          "MaxOverpower", "Overpower", "Sescheron", "2466372",
                          "Gorilla", "Resolve", "1843183", "Juggernaut",
                          "Spiritborn", "Finesse", "Worldly"):
            assert forbidden not in logic, f"{module} logic hardcodes {forbidden!r}"


def test_wiring_gate_op_nucleus_on_barb(barb):
    """The v0 gate, kept as a wiring regression: the known Barb OP nucleus
    components must keep resolving end-to-end."""
    ranked, _ = barb
    op = next(c for c in ranked if c.family.token == "Overpower")
    assert op.complete
    assert op.family.owner_power == "Overpower_Power"

    caps = {c.affix_name for c in op.of_kind("cap_raiser")}
    assert "Talisman_SealAffix_Set_Generic_05_MaxOverpower" in caps

    payoffs = {c.affix_name for c in op.of_kind("damage_payoff")}
    assert {
        "Tempered_Generic_Overpower_DamagePerStack_Tier1",
        "Tempered_Generic_Overpower_DamagePerStack_Tier2",
        "Tempered_Generic_Overpower_DamagePerStack_Tier3",
    } <= payoffs

    engines = {
        c.affix_name for c in op.components if c.engine_candidate
    }
    assert "Talisman_Charm_Affix_Amulet_Unique_Generic_101" in engines


def test_discovery_gate_resolve_emerges_unseeded(spiritborn):
    """THE v1 gate (PR #19 review): the family invisible to every v0 detector
    axis must emerge as a complete nucleus from generalized structure alone —
    non-_Power owner resolved by token vote, payoffs under non-Per_Stack
    vocabulary via name-inferred custom attrs."""
    ranked, _ = spiritborn
    complete = [c for c in ranked if c.complete]
    tokens = [c.family.token for c in complete]
    assert "Resolve" in tokens and "Overpower" in tokens
    assert len(complete) >= 2  # the answer space is no longer a singleton

    resolve = next(c for c in complete if c.family.token == "Resolve")
    assert resolve.family.owner_power == "Spiritborn_Gorilla_Passive"
    assert resolve.family.provenance == "maxstacks-owner+name-vote"
    # it tops its home class (narrowly, post recipe-gating: 28 vs OP 26)
    assert ranked[0] is resolve
    # recipe gates trimmed the caps (special-skill tempers are in no Maxroll
    # recipe — flagged no_recipe, not deleted); 6 scoreable remain
    assert len(resolve.of_kind("cap_raiser")) >= 5
    assert any(
        c.kind == "gated:cap_raiser" for c in resolve.components
    ), "no_recipe caps must stay visible"

    payoffs = resolve.of_kind("damage_payoff")
    assert payoffs
    # custom-attr payoffs now resolve through the DataAttributes registry
    # (2026-06-11): within-attr op [data] + naming-convention position
    assert any("data:bucket" in p.provenance for p in payoffs) or all(
        p.bucket == "damage_additive" for p in payoffs
    )


def test_resolve_visible_cross_class(barb):
    """Generic ResolveStacks tempers + a Barb talisman seal raise the Resolve
    cap inside the BARB slice — cross-class wiring surfaced, flagged for
    validation (whether Barb can generate Resolve stacks is an engine
    question the scorer does not answer). Per PR #20 review: completeness via
    generic tempers holds on ALL classes; the per-class signal is counts."""
    ranked, _ = barb
    resolve = next((c for c in ranked if c.family.token == "Resolve"), None)
    assert resolve is not None and resolve.complete
    caps = {c.affix_name for c in resolve.of_kind("cap_raiser")}
    assert "Talisman_SealAffix_Set_Barbarian_03_MaxResolve" in caps
    # engine axis is structurally blind to this family (no Keyword tag)
    assert not any(c.engine_candidate for c in resolve.components)


def test_deny_list_guards_name_inferred_payoffs(barb):
    """PR #20 review D1: *_DamageReduction custom attrs must never score as
    damage payoffs through the name-inference path."""
    ranked, _ = barb
    for cand in ranked:
        for payoff in cand.of_kind("damage_payoff"):
            assert "DamageReduction" not in payoff.detail, (
                f"{cand.family.token}: defense attr scored as payoff: "
                f"{payoff.detail}"
            )
            assert "DamageTaken" not in payoff.detail


def test_no_silent_caps_reporting(spiritborn):
    ranked, report = spiritborn
    assert report.families_considered > 20
    assert report.affixes_scanned > 1500
    # token votes are recorded for audit
    assert "Spiritborn_Gorilla_Passive" in report.token_votes
    votes = report.token_votes["Spiritborn_Gorilla_Passive"]
    assert max(votes, key=votes.get) == "Resolve"
    # non-payoff token matches are counted, not dropped
    assert report.counts.get("token_attr_not_payoff", 0) > 0


def test_components_carry_rolls_not_aggregates(barb):
    ranked, _ = barb
    op = next(c for c in ranked if c.family.token == "Overpower")
    assert op.score == int(op.score)
    per_stack = [
        p for p in op.of_kind("damage_payoff") if "[per-stack]" in p.detail
    ]
    # roll stays a range formula, not a pre-aggregated number. 3.1.0.72592
    # switched the OverpowerStack tempers RandomInt -> RandomFloat, so accept
    # either range-function spelling.
    assert per_stack and per_stack[0].roll and (
        "RandomInt" in per_stack[0].roll or "RandomFloat" in per_stack[0].roll
    )
    assert per_stack[0].bucket == "damage_additive"


# ---- PASS 2.8: scope-resolved escaped-x mult arm (pipeline loop 2 #12c) -------


class _FakeEsc:
    """Minimal EscapedXMult stand-in for the PURE helper routing test (no catalog,
    no d4data — CI-runnable). Carries exactly the fields _escaped_scope_payoff reads."""

    def __init__(self, **kw):
        self.affix_name = kw.get("affix_name", "X")
        self.source_class = kw.get("source_class", "aspect")
        self.value = kw.get("value", 0.1)
        self.value_source = kw.get("value_source", "static_index:0")
        self.ramp_ceiling = kw.get("ramp_ceiling")
        self.condition = kw.get("condition")
        self.proc = kw.get("proc", False)
        self.enemy_amp = kw.get("enemy_amp", False)


def test_escaped_scope_payoff_routing_pure():
    """The conditional/ramp routing of the escaped-x scope arm, unit-tested on the
    pure helper (no catalog): the scorer has NO conditional lane (PASS 2.7 counts
    conditional scoped pipe-x mults as plain payoffs), so a conditional / proc /
    enemy-amp escaped-x is priced at the documented uptime=1.0 CEILING — but every
    gate + the ceiling assumption is tagged verbatim, never laundered."""
    from kb.graph.scorer import _escaped_scope_payoff

    # unconditional flat: no gate tag, no ramp tag, roll = the mult mark.
    c = _escaped_scope_payoff(_FakeEsc(value=0.1), "damage_type", "fire")
    assert c.kind == "damage_payoff" and c.bucket == "damage_multiplicative"
    assert c.roll == "10%[x]"
    assert "uptime=1.0" not in c.provenance and "gated on" not in c.detail
    assert "scope-resolved:damage_type" in c.provenance and "escaped-x[aspect]" in c.provenance

    # ramp: pins to the sustained CEILING (5% base, up-to-100% -> roll 100%[x]).
    c = _escaped_scope_payoff(
        _FakeEsc(value=0.05, ramp_ceiling=1.0), "specific_skill", "Barbarian_Earthquake"
    )
    assert c.roll == "100%[x]" and "ramp-ceiling(sustained-uptime=1.0)" in c.provenance

    # conditional target-state: gate tagged, priced at ceiling (uptime=1.0).
    c = _escaped_scope_payoff(
        _FakeEsc(value=0.2, condition="target: Chilled"), "damage_type", "cold"
    )
    assert "gated on 'target: Chilled'" in c.detail and "uptime=1.0 ceiling assumed" in c.detail
    assert "conditional('target: Chilled')-priced-at-ceiling" in c.provenance

    # proc + enemy-amp both resolve to a gate, priced at ceiling too.
    assert "gated on 'proc'" in _escaped_scope_payoff(
        _FakeEsc(proc=True), "skill_tag", "Skill_Bone"
    ).detail
    assert "gated on 'enemy in amp state'" in _escaped_scope_payoff(
        _FakeEsc(enemy_amp=True), "skill_tag", "Skill_Bone"
    ).detail

    # desc_literal value_source rides in provenance un-laundered.
    c = _escaped_scope_payoff(_FakeEsc(value_source="desc_literal"), "damage_type", "fire")
    assert "value desc_literal" in c.provenance


def test_escaped_scope_population_pin():
    """The non-set-power SCOPED escaped-x population the arm consults — pinned so a
    catalog shift that changes which named-[x] mults the scorer competes is a
    conscious re-baseline, not a silent drift (the census-pin discipline)."""
    from kb.graph.descshapes import scan_escaped_x_mults

    esc = scan_escaped_x_mults()
    scoped_non_set = {
        n: e for n, e in esc.items()
        if e.source_class != "set_power" and e.scope is not None
    }
    assert len(scoped_non_set) == 14, (
        f"scoped non-set escaped-x population moved to {len(scoped_non_set)} "
        f"(was 14) — re-baseline the arm's movement table: {sorted(scoped_non_set)}"
    )
    # the load-bearing consumable one (a specific-skill mult on its home class).
    assert "S05_BSK_Barbarian_003" in scoped_non_set


def test_escaped_scope_arm_prices_and_dedups_on_barb(barb):
    """END-TO-END score pin + dedup, on the class where the arm actually bites.
    HAND-COMPUTED: the Earthquake scope nucleus already carries one pipe-x payoff
    (legendary_barb_117); the arm adds the escaped-x Earthquake mult
    (S05_BSK_Barbarian_003) as a SECOND damage_payoff -> caps 0, payoffs 2 ->
    score (1+0)*(1+2) = 3. Dedup: the element mult carried by BOTH scanners was
    already priced by the pipe-x path, so the arm skips it (never a second copy)."""
    ranked, report = barb
    from kb.graph.scorer import _escaped_scope_payoff  # noqa: F401 (import-cover)

    eq = next(c for c in ranked if c.family.token == "Barbarian_Earthquake")
    assert eq.family.provenance == "scope-resolved:specific_skill"
    payoffs = {c.affix_name: c for c in eq.of_kind("damage_payoff")}
    assert "legendary_barb_117" in payoffs  # the pre-existing pipe-x payoff
    esc = payoffs.get("S05_BSK_Barbarian_003")
    assert esc is not None, "escaped-x Earthquake mult not priced onto the scope nucleus"
    assert esc.bucket == "damage_multiplicative"
    assert esc.roll == "100%[x]"  # value at pinned roll = the sustained ramp ceiling
    assert "scope-resolved:specific_skill" in esc.provenance
    assert "escaped-x[aspect]" in esc.provenance and "value static_index:0" in esc.provenance
    # hand-computed structural score: 1 cap-less nucleus, 2 payoffs.
    assert len(eq.of_kind("cap_raiser")) == 0 and len(payoffs) == 2
    assert eq.score == 3

    # the arm reports its dispositions — nothing silently dropped.
    assert report.counts.get("escaped_scope_resolved_mult", 0) >= 1
    assert report.counts.get("escaped_scope_already_priced", 0) >= 1  # bracket-first dedup
    assert report.counts.get("escaped_scope_excluded_bucket_or_other", 0) >= 1  # crit-scoped
    # graph-absent scoped escaped-x are now COUNTED (was the one silent-drop branch):
    # the 2 s2_temp_* seasonal affixes with no loader entry land here on every class.
    assert report.counts.get("escaped_scope_graph_absent", 0) >= 2

    # exactly-once: no affix is priced as escaped-x on MORE than one component of a
    # nucleus, and an already-priced (pipe-x) affix carries no escaped-x provenance.
    esc_priced = [
        c for cand in ranked for c in cand.components if "escaped-x[" in c.provenance
    ]
    assert len(esc_priced) == len({c.affix_name for c in esc_priced})  # no dup copies
    for c in esc_priced:
        assert c.affix_name != "legendary_sorc_102"  # the pipe-x path owns that one


def test_escaped_scope_per_unit_and_charm_listed_not_priced():
    """The LISTED (never-priced) escaped-x scope branches on Necromancer: a per-point
    ramp (pool unmodeled) and its charm mirror (would double-stack the worn form) are
    counted, not scored — mirroring PASS 2.5's charm-form skip and the worn path's
    per_unit discipline. Neither becomes an escaped-x damage_payoff."""
    from kb.graph.assemble import build_effect_graph
    from kb.graph.scorer import score_nuclei

    ranked, report = score_nuclei(build_effect_graph("Necromancer"))
    assert report.counts.get("escaped_scope_per_unit_listed", 0) >= 1
    assert report.counts.get("escaped_scope_charm_form_skipped", 0) >= 1
    priced_escaped = {
        c.affix_name
        for cand in ranked
        for c in cand.components
        if "escaped-x[" in c.provenance
    }
    # the per-unit Bone mult + its charm mirror are LISTED (counted), never priced.
    assert "Gloves_Unique_Necro_105" not in priced_escaped
    assert "Talisman_Charm_Affix_Gloves_Unique_Necro_105" not in priced_escaped


# ---- PASS 2.9: set-tier gate consumption (pipeline loop 2 #17) ----------------


class _FakeStm:
    """Minimal SetTierMult stand-in for the PURE _set_tier_payoff routing test (no
    catalog / no d4data — CI-runnable). Carries exactly the fields the helper reads."""

    def __init__(self, **kw):
        self.power_name = kw.get("power_name", "Talisman_SetPower_X_03")
        self.value = kw.get("value", 2.0)
        self.replaces = kw.get("replaces", False)
        self.scope = kw.get("scope", "SomeSkill")
        self.condition = kw.get("condition")
        self.per_stack = kw.get("per_stack", False)
        self.proc = kw.get("proc", False)
        self.required_pieces = kw.get("required_pieces", 5)


def test_set_tier_payoff_routing_pure():
    """The piece-gate + conditional routing of the set-tier arm, unit-tested on the
    pure helper (no catalog): the gate is TAGGED into detail + provenance (never
    discounted — the scorer counts structure), and proc / condition are priced at
    the uptime=1.0 ceiling with a verbatim tag, symmetric with _escaped_scope_payoff."""
    from kb.graph.scorer import _set_tier_payoff

    # gated capstone: the piece requirement rides in BOTH detail and provenance.
    c = _set_tier_payoff(_FakeStm(value=2.0, required_pieces=5), "skill_tag", "Skill_Zealot")
    assert c.kind == "damage_payoff" and c.bucket == "damage_multiplicative"
    assert c.roll == "200%[x]"
    assert "[5pc set gate]" in c.detail
    assert "set-tier-gate:5pc[SetItemBonus-109]" in c.provenance
    assert "gated on" not in c.detail and "proc-gated" not in c.detail  # unconditional

    # ungated tier (group 109 silent): the ungated lane is stated, not hidden.
    c = _set_tier_payoff(_FakeStm(required_pieces=None), "damage_type", "cold")
    assert "set gate]" not in c.detail
    assert "set-tier-gate:ungated[group-109-silent]" in c.provenance

    # replaces + condition + proc: all tagged, priced at the ceiling.
    c = _set_tier_payoff(
        _FakeStm(value=6.0, replaces=True, condition="Fortified", proc=True, required_pieces=6),
        "skill_tag", "Skill_Disciple",
    )
    assert c.roll == "600%[x]" and "[REPLACES lower tier]" in c.detail
    assert "gated on 'Fortified'; uptime=1.0 ceiling assumed" in c.detail
    assert "conditional('Fortified')-priced-at-ceiling" in c.provenance
    assert "proc-gated; uptime=1.0 ceiling assumed" in c.detail
    assert "proc-priced-at-ceiling" in c.provenance


def test_set_tier_gate_pin_on_paladin(paladin):
    """END-TO-END: the season's capstone case — an N-piece scoped set-tier mult
    (Cathan's ×3.0 Zealot capstone, 5pc) lands as a priced damage_payoff on the
    SAME skill-tag scope nucleus its pipe-x siblings build, carrying its 5pc gate
    VISIBLY so it never scores as a free-standing charm. per-stack / global /
    unresolvable set tiers are dispositioned (counted), nothing silently dropped."""
    ranked, report = paladin
    z = next(c for c in ranked if c.family.token == "Skill_Zealot")
    payoffs = {c.affix_name: c for c in z.of_kind("damage_payoff")}
    cap = payoffs.get("Talisman_SetPower_Pala02_03")
    assert cap is not None, "Cathan Zealot capstone not priced onto the scope nucleus"
    assert cap.bucket == "damage_multiplicative" and cap.roll == "200%[x]"  # ×3.0 mult
    assert "[5pc set gate]" in cap.detail
    assert "set-tier-gate:5pc[SetItemBonus-109]" in cap.provenance
    assert "set-tier[Talisman_SetPower_Pala02_03]" in cap.provenance
    # the arm reports its dispositions.
    assert report.counts.get("set_tier_resolved_mult", 0) >= 1
    assert report.counts.get("set_tier_global_skipped", 0) >= 1
    assert report.counts.get("set_tier_graph_absent", 0) >= 1


def test_stack_pair_ceiling_and_regression(paladin, warlock):
    """The stack-pair CEILING pin + its two negatives. A scoped per-stack mult whose
    affix is a detected pair AND whose desc corroborates the cap is priced at the
    PAIRED CEILING per-stack × cap (both sides in provenance) — not the raw per-stack,
    which reads a paired rescale as ±900%. NEGATIVES: an unpaired scope payoff's roll
    is untouched, and a FALSE pair (flat scoped mult whose detected cap governs a
    different mechanic) is NOT ceiling-corrected. Component.roll keeps the desc
    bracket's RAW formula (Affix_Value_N) — decompose/magnitude evaluate it and a raw
    ref stays unevaluable there by design; Affix_Value resolution is render-only
    (candidates.scoped_surface_lines), so it never inflates a scope nucleus."""
    ranked, report = paladin
    z = next(c for c in ranked if c.family.token == "Skill_Zealot")
    payoffs = {c.affix_name: c for c in z.of_kind("damage_payoff")}

    # PAIR CEILING: per-stack coefficient (Affix_Value_1, roll base) × cap 10.
    paired = payoffs["legendary_paladin_003"]
    assert paired.roll == "(Affix_Value_1) * 10"
    assert "[per-stack × cap 10 ceiling]" in paired.detail
    assert "stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)" in paired.provenance
    assert report.counts.get("scope_pair_ceiling_priced", 0) >= 1

    # NEGATIVE 1 — unpaired scope payoff: roll stays the raw per-stack, no ceiling tag.
    unpaired = payoffs["legendary_paladin_041"]
    assert unpaired.roll == "Affix_Value_1"
    assert "ceiling" not in unpaired.detail and "stack-pair" not in unpaired.provenance

    # NEGATIVE 2 — false pair: the mult is FLAT (its detected cap governs a
    # kill-driven size stack, not the damage), so the desc does NOT corroborate and
    # the raw roll is left alone — no fabricated ceiling.
    wranked, _ = warlock
    ds = next(c for c in wranked if c.family.token == "Warlock_DemonicSlash")
    flat = {c.affix_name: c for c in ds.of_kind("damage_payoff")}["Ring_Unique_Warlock_001"]
    assert flat.roll == "Affix_Value_1*100"
    assert "ceiling" not in flat.detail and "stack-pair" not in flat.provenance


def test_pair_ceiling_corroboration_pure():
    """The desc-corroboration gate, unit-tested (no catalog): a 'stacks up to N times' /
    'up to N stacks' phrase or a coeff-carrying ceiling bracket with N == cap corroborates
    the ceiling; a flat mult whose desc carries neither (the cap governs a different
    mechanic) does not — the guard that keeps detect_affix_pair's cap from fabricating a
    ceiling."""
    from kb.graph.scorer import _pair_ceiling_corroborated as corr

    # form 1: 'stacks up to N times' with N == cap.
    assert corr("deals [Affix_Value_1*100] damage. This stacks up to 3 times.",
                "Affix_Value_1", 3, "Affix_Value_1*100")
    # form 1b: the 'up to N stacks' WORD ORDER (PR #96 goatee) — same N == cap rule.
    assert corr("deals [Affix_Value_1*100] damage, ramping up to 3 stacks.",
                "Affix_Value_1", 3, "Affix_Value_1*100")
    # ...and its N != cap negative, so the new arm still requires N == cap.
    assert not corr("deals [Affix_Value_1*100] damage, ramping up to 3 stacks.",
                    "Affix_Value_1", 10, "Affix_Value_1*100")
    # form 2: a coeff-carrying ceiling bracket with cap as a factor.
    assert corr("damage by [Affix_Value_1], up to [Affix_Value_1*10].",
                "Affix_Value_1", 10, "Affix_Value_1")
    # REJECT: flat mult, cap number only appears on an unrelated (size) clause.
    assert not corr(
        "Rampage deals [Affix_Value_1*100] increased damage. Each kill increases "
        "the size by 5%, up to 50%.",
        "Affix_Value_1", 10, "Affix_Value_1*100",
    )
    # REJECT: cap phrase present but N != cap.
    assert not corr("damage. This stacks up to 3 times.", "Affix_Value_1", 10,
                    "Affix_Value_1*100")
    # REJECT: non-integer cap can't be a stack count.
    assert not corr("stacks up to 3 times.", "Affix_Value_1", 2.5, "Affix_Value_1")
