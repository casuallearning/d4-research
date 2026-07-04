"""Reprice pass against the vendor clone's real git history.

The corpus-diff tests need the full clone AND the pinned 3.0.1 SHA reachable —
reflog symbols move on every pull (PR #25 review D4), so everything pins the SHA.
Those self-skip (via the `repriced`/`affix_repriced` fixtures) whenever the SHA
is unreachable, which includes the CI fixture subset (no git history). The
committed 3.0.3 report is the durable artifact either way.

The synthetic tests below (`test_missing_sentinel_stable_repr`, the
`test_cascade_gate_*` pair) need NO data and are deliberately NOT gated — they
run in CI. `test_missing_sentinel_stable_repr` guards exactly the reproducibility
regression that shipped in PR #74 (the absent-payload sentinel's default repr
leaked a per-process memory address into committed reports) precisely because the
full reprice suite skips in CI. A data-free guard catches that class without the
corpus.
"""

from __future__ import annotations

import pytest

OLD_SHA = "57c2a30353"  # vendor commit for build 3.0.1.71747


def _sha_ok() -> bool:
    from kb.graph.reprice import resolve_ref

    return resolve_ref(OLD_SHA) is not None


@pytest.fixture(scope="module")
def repriced():
    if not _sha_ok():
        pytest.skip(f"reprice needs full d4data git history (can't reach {OLD_SHA})")
    from kb.graph.reprice import reprice_powers

    return reprice_powers(OLD_SHA)


@pytest.fixture(scope="module")
def affix_repriced():
    if not _sha_ok():
        pytest.skip(f"reprice needs full d4data git history (can't reach {OLD_SHA})")
    from kb.graph.reprice import reprice_affixes

    return reprice_affixes(OLD_SHA)


def test_missing_sentinel_stable_repr():
    """PR #74 regression guard (data-free, runs in CI): the absent-payload
    sentinel must render a stable, address-free repr — the default object() repr
    leaks `<...object at 0x...>` into committed reports and breaks byte-exact
    report reproducibility. The full reprice suite that would otherwise catch
    this skips in CI, so this synthetic check stands in for it."""
    from kb.graph.reprice import _MISSING

    assert repr(_MISSING) == "<absent>"
    assert "0x" not in repr(_MISSING)
    assert f"{_MISSING!r}" == "<absent>"  # the exact interpolation used in reports


def test_report_invariants(repriced):
    entries, report = repriced
    assert report.old_ref.startswith(OLD_SHA)  # SHA pinned, not a moving symbol
    assert report.files_changed == (
        report.compared + report.added + report.removed + report.old_unparseable
    )
    # 3.1.0.72592 changed a power whose 3.0.1-old version doesn't parse, pulling
    # it into the compare set (0 -> 1 vs the 3.0.3 target). The current-patch
    # committed report shows the same single old-unparseable [data].
    assert report.old_unparseable == 1
    delta_kinds = {"damage_formula", "script_formula", "buffs", "damage_type"}
    counted = sum(report.counts.get(k, 0) for k in delta_kinds)
    assert counted == sum(1 for e in entries if e.change in delta_kinds)


def test_known_3_0_3_delta_barbarian_bash(repriced):
    """Anchor: 3.0.3 scaled a Bash kit CONSTANT by AoE size — SF_24 '2.5' ->
    '2.5 * SF_32' with SF_32 = Min(1.5, ...). PR #25 review: SF_24 has no
    consumer in any damage chain (plausibly the stun duration) — this is
    utility-constant scaling, NOT a damage scaler. The diff is [data]; the
    interpretation stays out of the report."""
    entries, _ = repriced
    bash = [e for e in entries if e.power == "Barbarian_Bash"]
    assert any("SF_24" in e.detail and "2.5 * SF_32" in e.detail for e in bash)
    assert any("AoE_Size_Bonus_Per_Power" in e.detail for e in bash)


def test_damage_type_reprice_detected(repriced):
    """PR #25 review D2 smoking gun: Amulet_Unique_Necro_102's only change is
    a damage-type flip (0 -> 5) — must surface, not land in unchanged."""
    entries, _ = repriced
    hits = [
        e
        for e in entries
        if e.power == "Amulet_Unique_Necro_102"
        and e.change in ("damage_type", "damage_formula")
    ]
    assert hits, "damage-type reprice missed"


def test_buff_duration_reprice_detected(repriced):
    """Talisman_SetPower_Druid02_01 duration '1' -> 'SF_3 + 1' must surface."""
    entries, _ = repriced
    assert any(
        e.power == "Talisman_SetPower_Druid02_01" and e.change == "buffs"
        for e in entries
    )


def test_affix_reprice_finds_talisman_changes(affix_repriced):
    """PR #25 review D1: 212 affix files changed; the talisman-relevant
    deltas must surface (Druid01 set tier static 0.75 -> 0.4)."""
    entries, report = affix_repriced
    assert report.files_changed > 200
    druid = [
        e
        for e in entries
        if e.power == "Talisman_SetPower_Druid01_01"
        and e.change == "affix_static_values"
    ]
    assert druid and "0.75" in druid[0].detail
    necro = [
        e
        for e in entries
        if e.power == "Talisman_SealAffix_Set_Necromancer_01_MinionDamage"
    ]
    assert necro and "1231" in necro[0].detail


def test_affix_schema_noise_collapses_renumber(affix_repriced):
    """The 3.1.0 build inserted 3 DataAttributes slots -> a global attribute-ID
    cascade. ~2,725 of the ~2,852 affix_attributes deltas were this pure
    renumber with byte-identical formula strings. They must be COLLAPSED into
    the schema_noise counter, not emitted as per-affix entries."""
    entries, report = affix_repriced
    # the mass collapse happened (thousands, not a handful)
    assert report.schema_noise >= 2000
    # only the systemic slot-insertion cascade collapses: every collapsed shift
    # is POSITIVE, and the dominant +3 is present
    assert report.schema_noise_shifts, "no shift signature recorded"
    assert all(s > 0 for s in report.schema_noise_shifts)
    assert 3 in report.schema_noise_shifts
    # concrete pure-renumbers (1170->1173, formula unchanged) are gone from the
    # listing entirely — collapsed, not reported
    names = {e.power for e in entries}
    for pure in (
        "1HAxe_Unique_Generic_001",
        "1HAxe_Unique_Warlock_001",
        "1HDagger_Unique_Generic_001",
    ):
        assert pure not in names, f"{pure} should be collapsed as schema noise"


def test_affix_schema_noise_negative_control_value_change(affix_repriced):
    """Negative control #1: an id-shift that rides ALONGSIDE a real value change
    must still report. 1HAxe_Unique_Druid_100 renumbered 1170->1173 AND changed
    its PityBonus range (5,20,25)->(5,45,60) — the formula string differs, so it
    is a real delta, never swallowed by the renumber filter."""
    entries, _ = affix_repriced
    hits = [
        e
        for e in entries
        if e.power == "1HAxe_Unique_Druid_100" and e.change == "affix_attributes"
    ]
    assert hits, "renumber+value-change was wrongly suppressed"
    assert "1170" in hits[0].detail and "1173" in hits[0].detail


def test_affix_schema_noise_repoint_not_suppressed(affix_repriced):
    """Negative control #2: identical-formula + id-change is NOT sufficient to
    prove schema noise. A designer can REPOINT an affix to a different attribute
    id while keeping the formula string — an off-cascade jump, not a slot
    insertion. Those must survive as real deltas.

    - Talisman ...MinionDamage: 1231 -> 260 (gbid 'GearAffix_DamageType' kept).
    - War Sigil tempered tags: 369 -> a large negative sentinel.
    Both keep the value source byte-identical yet must report."""
    entries, report = affix_repriced
    necro = [
        e
        for e in entries
        if e.power == "Talisman_SealAffix_Set_Necromancer_01_MinionDamage"
        and e.change == "affix_attributes"
    ]
    assert necro and "1231" in necro[0].detail and "260" in necro[0].detail
    war = [
        e
        for e in entries
        if e.power == "Tempered_Duration_Tag_War_Sigil_Tier1"
        and e.change == "affix_attributes"
    ]
    assert war, "off-cascade repoint (369 -> sentinel) was wrongly collapsed"
    # negative shifts never enter the collapsed cascade
    assert all(s > 0 for s in report.schema_noise_shifts)


def test_affix_schema_noise_report_invariants(affix_repriced):
    """files_changed accounting stays consistent with the new change kind, and
    the collapsed affixes are accounted for exactly (compared = unchanged +
    schema_noise + real-delta affixes)."""
    entries, report = affix_repriced
    assert report.files_changed == (
        report.compared + report.added + report.removed + report.old_unparseable
    )
    real_labels = {
        "affix_attributes",
        "affix_static_values",
        "affix_classes",
        "affix_conditions",
    }
    distinct_real = {e.power for e in entries if e.change in real_labels}
    assert len(distinct_real) == (
        report.compared - report.unchanged_mechanics - report.schema_noise
    )
    # the shift counter tallies attributes, so it is >= the affix count
    assert sum(report.schema_noise_shifts.values()) >= report.schema_noise


def _fp(*attr_ids, formula="F", statics=(), classes=(), conditions=()):
    """Build an affix fingerprint (the _affix_fingerprint tuple shape) whose
    attributes all share one inline formula — so two of these differing only in
    attr_id look like a pure renumber to _renumber_only_pairs."""
    attrs = tuple((aid, "inline", formula, None) for aid in attr_ids)
    return (attrs, tuple(statics), tuple(classes), tuple(conditions))


def test_cascade_gate_rejects_low_frequency_collision():
    """A handful of affixes that coincidentally share an id-shift must NOT be
    mistaken for a slot-insertion cascade. Two synthetic repoints both shifting
    +7 (identical formula) must stay real deltas — the [4, 280] dead-zone
    threshold (max(10, 0.5%)) rejects a shift attested only twice."""
    from kb.graph.reprice import _cascade_shifts, _renumber_only_pairs

    old_a, new_a = _fp(100), _fp(107)  # +7 repoint, formula kept
    old_b, new_b = _fp(500), _fp(507)  # a SECOND, coincidental +7 repoint
    comparable = [("a", old_a, new_a), ("b", old_b, new_b)]

    cascade = _cascade_shifts(comparable)
    assert 7 not in cascade, "two collisions must not attest a cascade"

    # both are valid renumber candidates by value-source, yet the classifier's
    # gate (pairs is not None AND all shifts in cascade) rejects them -> reported
    for old_fp, new_fp in ((old_a, new_a), (old_b, new_b)):
        pairs = _renumber_only_pairs(old_fp, new_fp)
        assert pairs is not None  # value source identical
        assert not all((n - o) in cascade for o, n in pairs)  # not collapsed


def test_cascade_gate_admits_bulk_shift():
    """The gate still admits a genuine bulk cascade: a shift attested well past
    the floor (here +5 across 12 affixes) is recognized as renumber noise."""
    from kb.graph.reprice import _cascade_shifts

    comparable = [(f"a{i}", _fp(200 + i), _fp(205 + i)) for i in range(12)]
    assert 5 in _cascade_shifts(comparable)


def test_net_flurry_is_a_clean_coefficient_buff(repriced):
    """Payload NET (loop #5), real data: Rogue_Flurry's SF_16 1.4 -> 1.96 rides
    through payloads whose formula text ('SF_3', 'SF_0') never changes, netting
    x1.40. The field diff alone can't tell you that; the NET can."""
    _entries, report = repriced
    net = report.power_nets.get("Rogue_Flurry")
    assert net is not None and net.evaluable
    assert net.direction == "buff"
    assert abs(net.ratio_lo - 1.4) < 1e-3 and abs(net.ratio_hi - 1.4) < 1e-3


def test_net_boulder_evaluates_with_modflags_and_affix_xref(repriced):
    """The flagship sign-inversion (Druid_Boulder / Amulet_Unique_Druid_100) now
    evaluates end-to-end (loop2 #15): SF_0's `Mod.Shapeshift_Default ? SF_15 : 0`
    ternary is parsed with the engine's precedence and enumerated as tagged
    flag variants, and payload 10's `Affix_Value_1#Amulet_Unique_Druid_100`
    cross-ref resolves through the affix loader — no silent guess anywhere.

    Hand arithmetic at sLevel=15, max roll (from Druid_Boulder.pow.json):
      SF_1=0.6, Table(34,15)=2.55, SF_15=0.05
      SF_0 = 0.6 * 2.55 * (1 + Shapeshift?0.05:0)
           = 1.53 (flag off, baseline)  |  1.6065 (flag on)
      payload 10 old = Affix_Value_1#Amulet_Unique_Druid_100 = 0.9/1.5 = 0.6
      payload 10 new = 0.6 * SF_0  ->  ratio = SF_0 = x1.53 (off) .. x1.61 (on)
    The power-only diff (SF_43 gained `* SF_0`) reads as a coefficient multiply;
    the affix VALUE nerf that completes the sign-inversion lives in the affix
    pass, out of the power reprice's cross-file scope (see the unit fixture
    test_boulder_flat_to_coeff_is_a_nerf for the combined shape)."""
    _entries, report = repriced
    net = report.power_nets.get("Druid_Boulder")
    assert net is not None
    assert net.has_payloads and net.evaluable
    # baseline SF_0 rides payloads 0/1/2/12 as an unchanged wash (x1.00)
    p0 = next(n for n in net.payload_nets if n.payload_id == 0)
    assert p0.kind == "ratio" and abs(p0.ratio - 1.0) < 1e-9
    assert abs(p0.old_value - 1.53) < 1e-3
    # payload 10: the `* SF_0` coefficient multiply, flag-variant-tagged
    p10 = next(n for n in net.payload_nets if n.payload_id == 10)
    assert abs(p10.old_value - 0.6) < 1e-3
    assert abs(p10.ratio - 1.53) < 1e-2  # baseline (Shapeshift off)
    labels = {v.label: v.ratio for v in p10.variants}
    assert abs(labels["Shapeshift_Default=off"] - 1.53) < 1e-2
    assert abs(labels["Shapeshift_Default=on"] - 1.6065) < 1e-2
    # the power's range spans the wash floor and the flag-on coefficient ceiling
    assert abs(net.ratio_lo - 1.0) < 1e-9
    assert abs(net.ratio_hi - 1.6065) < 1e-2


def test_net_not_emitted_for_buffs_only_power(repriced):
    """Negative control (real data): a power whose ONLY delta is a buff-set
    change (no damage_formula/script_formula) touches no arPayload, so it gets
    NO NET line. 1HSword_Unique_Barb_101 changed only its buff set."""
    _entries, report = repriced
    assert "1HSword_Unique_Barb_101" not in report.power_nets


def test_net_accounting_invariant(repriced):
    """No-silent-caps for the NET pass: every repriced power that produced a NET
    is classified into exactly one of evaluable / not-evaluable / no-payload, and
    the three counters sum to the number of NET'd powers."""
    _entries, report = repriced
    assert (
        report.net_evaluable + report.net_not_evaluable + report.net_no_payloads
        == len(report.power_nets)
    )
    # each classification matches the PowerNet's own verdict
    ev = sum(1 for n in report.power_nets.values() if n.has_payloads and n.evaluable)
    ne = sum(
        1 for n in report.power_nets.values() if n.has_payloads and not n.evaluable
    )
    npl = sum(1 for n in report.power_nets.values() if not n.has_payloads)
    assert (ev, ne, npl) == (
        report.net_evaluable,
        report.net_not_evaluable,
        report.net_no_payloads,
    )


def test_committed_report_matches_renderer(repriced, affix_repriced):
    from pathlib import Path

    from kb.graph.reprice import render_reprice_report

    pe, pr = repriced
    ae, ar = affix_repriced
    doc = render_reprice_report(pe, pr, "d4data 3.0.1.71747 → 3.1.0.72592 (powers)")
    doc += "\n\n" + render_reprice_report(
        ae, ar, "d4data 3.0.1.71747 → 3.1.0.72592 (affixes)"
    )
    # cumulative report from the fixed 3.0.1 baseline, regenerated for the
    # 3.1.0.72592 refresh (disambiguated from the 3.0.3->3.1.0 patch-delta
    # report at 3.1.0.72592.md)
    committed = Path("docs/effect-graph/reprice/3.1.0.72592-from-3.0.1.md").read_text()
    assert committed.startswith(doc[:2000])
    assert doc in committed
