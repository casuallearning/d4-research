"""Payload-level NET repricer (pipeline loop #5) — pure unit tests.

These run WITHOUT d4data: every PowerNode is synthetic and every formula
resolves through the power's own SF table (no Table()/external refs), so the
evaluation is fully deterministic. The three headline cases from the loop brief
are modelled here with pinned inputs; the real-data assertions live in
test_graph_reprice.py (gated on the vendor clone).
"""

from __future__ import annotations

from kb.graph.model import PayloadSpec, PowerNode
from kb.graph.payload_eval import evaluate_power_net, summary_line


def _power(name: str, payloads: dict[int, str], sfs: dict[int, str]) -> PowerNode:
    """A minimal PowerNode carrying only what the NET evaluator reads:
    payloads (id -> damage formula) and the local script-formula table."""
    return PowerNode(
        sno_id=1,
        name=name,
        primary_tag=None,
        tags=(),
        damage_type=0,
        uses_weapon_expertise=False,
        overkill_stacked=False,
        class_scalar_raw=None,
        payloads=[
            PayloadSpec(payload_id=pid, damage_formula=f, forced_damage_type=-1,
                        buff_ids_applied=())
            for pid, f in payloads.items()
        ],
        script_formulas=sfs,
        buffs=[],
        resource_costs=[],
        linked_passives=(),
    )


def test_boulder_flat_to_coeff_is_a_nerf():
    """Fixture (a) — the sign-inversion killer. Amulet_Unique_Druid_100 / Boulder:
    the payload went from a FLAT affix multiplier (3-4) to a coefficient-SCALED
    one (0.5-0.6 x SF_0). The field diff (a bare value grew a `* SF_0` factor)
    reads like a buff; evaluated, it is a 60-85% NERF. Modelled with pinned SFs:
    old = affix(3-4); new = affix(0.5-0.6) x 1.5 coefficient."""
    old = _power(
        "Druid_Boulder",
        {10: "SF_0"},
        {0: "FloatRandomRangeWithInterval(10, 3, 4)"},
    )
    new = _power(
        "Druid_Boulder",
        {10: "SF_0 * SF_1"},
        {0: "FloatRandomRangeWithInterval(10, 0.75, 0.9)/1.5", 1: "1.5"},
    )
    net = evaluate_power_net(old, new, roll="max")
    assert net.evaluable
    assert net.direction == "nerf"
    # payload 10: old max 4 -> new 0.6 * 1.5 = 0.9  => x0.225, inside 0.14-0.42
    assert net.ratio_lo == net.ratio_hi  # single payload, uniform
    assert 0.14 <= net.ratio_lo <= 0.42
    # and at min roll the nerf is comparable (still deep), never a buff
    net_min = evaluate_power_net(old, new, roll="min")
    assert 0.14 <= net_min.ratio_lo <= 0.42


def test_oath_per_stack_x_max_stack_is_a_wash():
    """Fixture (b) — the payload NET must AGREE with the stackpair product
    collapse. A payload of shape per_stack x max_stacks: old 0.08 x 10 = 0.8,
    new 0.8 x 1 = 0.8 -> net x1.00, a wash, NOT the +900% the lone SF_5 diff
    (0.08 -> 0.8) would suggest."""
    old = _power("Paladin_Oath_Judgement", {0: "SF_5 * SF_6"}, {5: "0.08", 6: "10"})
    new = _power("Paladin_Oath_Judgement", {0: "SF_5 * SF_6"}, {5: "0.8", 6: "1"})
    net = evaluate_power_net(old, new, roll="max")
    assert net.direction == "wash"
    assert abs(net.ratio_lo - 1.0) < 1e-9
    assert abs(net.ratio_hi - 1.0) < 1e-9


def test_clean_coefficient_buff_flows_through_unchanged_payload():
    """Fixture (c) — Rogue_Flurry shape: SF_16 1.4 -> 1.96 (x1.4) rides through a
    payload whose FORMULA TEXT ('SF_3') never changes. The field-diff pass would
    show the SF change but not that the payload output moved; the NET catches it.
    Table(34,sLevel) pinned to a literal here so the unit test needs no d4data."""
    sfs_old = {3: "SF_0/SF_2", 0: "SF_16 * 2.55", 16: "1.4", 2: "4"}
    sfs_new = {**sfs_old, 16: "1.96"}
    old = _power("Rogue_Flurry", {0: "SF_3"}, sfs_old)
    new = _power("Rogue_Flurry", {0: "SF_3"}, sfs_new)
    net = evaluate_power_net(old, new, roll="max")
    assert net.direction == "buff"
    assert abs(net.ratio_lo - 1.4) < 1e-6


# --- Mod-flag ternaries (loop2 #15), pure/no-d4data ---


def test_mod_flag_ternary_enumerated_as_tagged_variants():
    """Boulder shape without Table (pure): payload 10 gains a `* SF_0` factor
    where SF_0 carries a `(1 + Mod.Shapeshift_Default ? 0.05 : 0)` ternary. The
    engine-precedence parse makes the flag a +5% multiplier, and the two
    combinations are emitted as TAGGED variants (never one silently chosen)."""
    sf0 = "1 * (1 + Mod.Shapeshift_Default ? 0.05 : 0)"
    old = _power("D", {10: "SF_9"}, {9: "2", 0: sf0})
    new = _power("D", {10: "SF_9 * SF_0"}, {9: "2", 0: sf0})
    net = evaluate_power_net(old, new, roll="max")
    assert net.evaluable
    p10 = next(n for n in net.payload_nets if n.payload_id == 10)
    assert p10.old_value == 2.0
    assert abs(p10.ratio - 1.0) < 1e-9  # baseline = flag off
    labels = {v.label: v.ratio for v in p10.variants}
    assert abs(labels["Shapeshift_Default=off"] - 1.0) < 1e-9
    assert abs(labels["Shapeshift_Default=on"] - 1.05) < 1e-9
    # the range spans both flag states honestly
    assert abs(net.ratio_hi - 1.05) < 1e-9


def test_flag_invariant_payload_collapses_no_variants():
    """A flag that appears IDENTICALLY on both sides cancels in the old/new
    ratio (ratio 1.0 for every combination) — the variant spread is collapsed so
    the report stays quiet, even though the payload references a mod flag."""
    sf0 = "3 * (1 + Mod.UpgradeB ? 0.4 : 0)"
    old = _power("P", {0: "SF_0"}, {0: sf0})
    new = _power("P", {0: "SF_0"}, {0: sf0})
    net = evaluate_power_net(old, new, roll="max")
    p0 = next(n for n in net.payload_nets if n.payload_id == 0)
    assert p0.kind == "ratio" and abs(p0.ratio - 1.0) < 1e-9
    assert p0.variants == ()  # collapsed: the flag carries no ratio signal


def test_mod_flag_combination_cap_is_not_evaluable_never_truncated():
    """A payload whose formula selects on more flags than the cap is marked
    not-evaluable with the flags named — never silently truncated to a subset."""
    from kb.graph.payload_eval import _MAX_MOD_FLAGS

    flags = " + ".join(
        f"(Mod.Upgrade{i} ? 1 : 0)" for i in range(_MAX_MOD_FLAGS + 1)
    )
    old = _power("P", {0: "SF_0"}, {0: flags})
    new = _power("P", {0: "SF_0 * 2"}, {0: flags})
    net = evaluate_power_net(old, new, roll="max")
    p0 = next(n for n in net.payload_nets if n.payload_id == 0)
    assert p0.kind == "unevaluable"
    assert "exceed" in p0.reason and "cap" in p0.reason


def test_unresolved_mod_flag_style_stays_not_evaluable():
    """Sanity: a payload whose ternary condition is an UNRESOLVABLE runtime
    function (not a Mod flag) stays not-evaluable — the mod-flag machinery does
    not accidentally resolve a non-flag selector."""
    old = _power("P", {0: "SF_0"}, {0: "1.5"})
    new = _power("P", {0: "SF_0"},
                 {0: 'GetCollectiblePowerEquippedSlotIndex(SNO.X) > -1 ? 1 : 0.5'})
    net = evaluate_power_net(old, new, roll="max")
    assert not net.evaluable
    p0 = next(n for n in net.payload_nets if n.payload_id == 0)
    assert p0.kind == "unevaluable"


def test_no_payloads_is_not_evaluable_but_not_a_failure():
    """A pure buff/SF power (like the real Oath_Judgement) has no arPayloads;
    the NET is n/a, distinct from an evaluation FAILURE."""
    old = _power("Paladin_Oath_Judgement", {}, {5: "0.08"})
    new = _power("Paladin_Oath_Judgement", {}, {5: "0.8"})
    net = evaluate_power_net(old, new)
    assert not net.has_payloads
    assert not net.evaluable
    # summary_line is the body only; the caller prepends the `net:` label
    assert summary_line(net).startswith("n/a (no damage payloads)")


def test_external_reference_is_not_evaluable_never_guessed():
    """A payload whose new formula multiplies in a cross-power import
    (PowerTag."Script Formula N") is NOT evaluable — the evaluator returns its
    own error, no silent default."""
    old = _power("P", {0: "SF_0"}, {0: "1.5"})
    new = _power("P", {0: "SF_0 * SF_1"},
                 {0: "1.5", 1: 'PowerTag.Other."Script Formula 0"'})
    net = evaluate_power_net(old, new)
    assert not net.evaluable
    kinds = {n.kind for n in net.payload_nets}
    assert "unevaluable" in kinds
    assert net.dominant_reason and "Script Formula" in net.dominant_reason


def test_zeroed_and_activated_payloads_classified():
    """A payload nerfed to 0 is a `zeroed` (ratio 0.0); one going 0 -> nonzero is
    `activated` (no finite ratio). Both are informative signals; a both-zero
    placeholder is not."""
    old = _power("P", {0: "5", 1: "0", 2: "0"}, {})
    new = _power("P", {0: "0", 1: "3", 2: "0"}, {})
    net = evaluate_power_net(old, new)
    kinds = {n.payload_id: n.kind for n in net.payload_nets}
    assert kinds == {0: "zeroed", 1: "activated", 2: "both_zero"}
    assert net.evaluable  # the zeroed payload alone makes it evaluable
    assert net.ratio_lo == 0.0  # zeroed folds into the range as 0.0


def test_added_and_removed_payloads_reported_not_ratioed():
    """A payload id present in only one version is added/removed — no ratio, but
    counted (never silently dropped) AND surfaced in the headline even when the
    common payloads ARE evaluable."""
    old = _power("P", {0: "2", 1: "4"}, {})
    new = _power("P", {0: "2"}, {})  # payload 1 removed, payload 0 a wash
    net = evaluate_power_net(old, new)
    kinds = {n.payload_id: n.kind for n in net.payload_nets}
    assert kinds[1] == "removed"
    assert net.n_common == 1  # only payload 0 is common
    # the structural change rides in the evaluable headline's extras
    line = summary_line(net)
    assert "+0 payload / -1" in line


def test_add_remove_only_change_surfaces_in_headline():
    """Item-1 fix: a power whose ONLY payload change is a structural add/remove
    (no common evaluable payload, no error) must NOT report 'no payload output
    moved' — the +added/-removed count leads the headline as the real change."""
    old = _power("P", {0: "5"}, {})  # payload 0 removed
    new = _power("P", {1: "7"}, {})  # payload 1 added
    net = evaluate_power_net(old, new)
    assert not net.evaluable  # no computable ratio
    line = summary_line(net)
    assert "no payload output moved" not in line
    assert "+1 payload / -1" in line and "no evaluable movement" in line


def test_both_sides_failed_with_different_errors_keeps_both():
    """Item-2 fix: when old and new BOTH fail to evaluate but with DIFFERENT
    errors, the reason reports both sides, not just the new one."""
    old = _power("P", {0: "SF_0"}, {0: 'PowerTag.A."Script Formula 0"'})
    new = _power("P", {0: "SF_0"}, {0: 'PowerTag.B."Script Formula 9"'})
    net = evaluate_power_net(old, new)
    pn0 = net.payload_nets[0]
    assert pn0.kind == "unevaluable"
    assert "old side:" in pn0.reason and "new side:" in pn0.reason
    assert "Script Formula 0" in pn0.reason and "Script Formula 9" in pn0.reason


def test_both_sides_failed_with_identical_error_stays_compact():
    """When both sides fail with the SAME error, the reason stays the compact
    'both sides:' form (no redundant old|new split, no golden churn)."""
    old = _power("P", {0: "SF_0"}, {0: 'PowerTag.A."Script Formula 0"'})
    new = _power("P", {0: "SF_0"}, {0: 'PowerTag.A."Script Formula 0"'})
    net = evaluate_power_net(old, new)
    pn0 = net.payload_nets[0]
    assert pn0.kind == "unevaluable"
    assert pn0.reason.startswith("both sides:")
    assert "|" not in pn0.reason


def test_damage_type_only_delta_does_not_trigger_a_net():
    """Negative control — a power whose ONLY delta is a damage-type flip has
    byte-identical payload formulas, so it must NOT get a NET line. The trigger
    guard keys on damage_formula/script_formula/stack_pair kinds only."""
    from kb.graph.reprice import _NET_TRIGGER_KINDS, _mechanic_delta

    old = _power("P", {0: "2"}, {})
    new = _power("P", {0: "2"}, {})
    new.damage_type = 5  # only the element changed
    delta = _mechanic_delta(old, new)
    assert delta and all(e.change == "damage_type" for e in delta)
    assert not any(e.change in _NET_TRIGGER_KINDS for e in delta)
