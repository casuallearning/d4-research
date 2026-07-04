"""Payload-level NET repricer (pipeline loop #5).

THE GAP (the biggest error-class of the 3.1.0 patch week): the reprice report
lists FIELD-level formula-string diffs; what a delta MEANS for damage is
unevaluated. Three real sign-inversions resulted:

  * Paladin_Oath_Judgement SF_5 0.08 -> 0.8 read as +900%, but its paired
    max-stack SF_6 10 -> 1 makes the product a WASH (now folded by stackpair,
    PR #77).
  * Druid_Boulder / Amulet_Unique_Druid_100: payload flat 3-4 -> 0.5-0.6 x SF_0
    read as a buff, computes to a 60-85% NERF at reachable ranks.
  * Wrath-of-the-Berserker scalar cuts: notes said buff, data said -75%.

This module closes it: evaluate each changed power's PAYLOAD OUTPUT old vs new
at a fixed endgame level and report the NET ratio as the headline. Field diffs
stay as evidence (the repricer keeps them; the NET is what leads).

SCOPE: payload formulas resolve through the power's OWN script-formula table
(`expand_sf`) and the evaluator's native handling (Table(idx, sLevel),
roll_quality, RandomFloat). Loop2 #15 extended reach to three formerly
not-evaluable classes:
  * `Mod.*` upgrade-flag ternaries -- the shared evaluator parses `?:` with the
    game engine's precedence (formula_eval._preprocess) and we ENUMERATE the
    flag combinations, emitting each TAGGED variant (all-off baseline drives the
    headline; a flag that cancels in the old/new ratio collapses).
  * `Affix_Value_N#AffixName` dual-source cross-refs -- resolved through the
    affix loaders at the pinned roll (evaluate._resolve_affix_value_ref).
Terms that STILL reference an unresolvable external -- cross-power imports
(`PowerTag.X."Script Formula N"`), runtime combat stats (`Owner.Weapon_Damage_*`,
`Name#Power` per-power bonuses), or seasonal-perk functions
(`GetCollectiblePowerEquippedSlotIndex`) -- are marked NOT-EVALUABLE with the
evaluator's own error string and COUNTED. Never a silent guess. The real
Druid_Boulder now evaluates end-to-end (SF_0's `Mod.Shapeshift_Default` ternary +
payload 10's `Affix_Value_1#Amulet_Unique_Druid_100` cross-ref); the fixture
`test_boulder_flat_to_coeff_is_a_nerf` still models the COMBINED power+affix
sign-inversion, which the power-only diff cannot see on its own.

Evaluation convention (documented, exposed as params so a caller can override):
  * sLevel = 15 -- the max practical skill rank (base 5 + a generous +10 from
    gear/paragon), the SAME rank-15 anchor the evaluator's Table(34, .) indexing
    was proven against (see evaluate.py).
  * roll = 'max' -- upper affix/range bound; ratios of a pure coefficient are
    roll-invariant, so the choice only matters for range-bearing payloads and
    max is the ceiling the rest of the graph prices at.

Per-power headline: the RANGE of evaluable-payload ratios (min..max), NOT a
single summed number -- payload stacking/uptime is unknown (the skill_coef.py
caveat), so overclaiming one figure would be a lie. A uniform ratio collapses
to one number; a spread reports both ends with a direction tag.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass

from .evaluate import evaluate_roll
from .model import PowerNode
from .powers import expand_sf

# The documented endgame anchor. sLevel drives Table(34, sLevel) (the skill-rank
# damage table); 15 is the rank the Table indexing was calibrated on.
DEFAULT_SLEVEL = 15
DEFAULT_ROLL = "max"
_EPS = 1e-9

# Skill-modifier upgrade flags (`Mod.UpgradeB`, `Mod.Shapeshift_Default`, …) a
# payload's expanded formula selects on. We evaluate PER-COMBINATION (2^N tagged
# variants) rather than pick one — the honest move, since which upgrade a build
# takes is unknown here. Capped so a pathological formula can't explode: beyond
# the cap the payload is marked not-evaluable (never a silent truncation). The
# corpus max within a single payload chain is 3 (mutually-exclusive UpgradeA/B/C
# chains), so 5 is generous headroom.
_MAX_MOD_FLAGS = 5
_MOD_FLAG_RE = re.compile(r"\bMod\.(\w+)")


@dataclass(frozen=True)
class PayloadVariant:
    """One mod-flag assignment's evaluation of a payload. `label` names the
    assignment (e.g. `Shapeshift_Default=on`); the tuple mirrors PayloadNet's
    per-side fields for that assignment."""

    label: str
    old_value: float | None
    new_value: float | None
    ratio: float | None
    kind: str


@dataclass(frozen=True)
class PayloadNet:
    """One payload's old->new damage-output evaluation.

    kind is the payload's disposition:
      'ratio'      both sides evaluated non-zero -> `ratio` = new/old
      'zeroed'     old non-zero, new == 0 -> a full nerf, ratio 0.0
      'activated'  old == 0, new non-zero -> 0->nonzero (no finite ratio)
      'both_zero'  both == 0 -> placeholder payload, ratio 1.0 (non-informative)
      'added'      payload id present only in new  (`new_value` may be None)
      'removed'    payload id present only in old  (`old_value` may be None)
      'unevaluable' at least one side failed -> `reason` carries the error

    When the payload's formula selects on skill-modifier flags, the headline
    fields (old_value/new_value/ratio/kind) report the ALL-FLAGS-OFF baseline and
    `variants` carries every flag combination TAGGED (empty when the payload has
    no flags, or when every combination yields the same ratio — a flag that
    cancels in the old/new ratio collapses so the report stays quiet)."""

    payload_id: int
    old_value: float | None
    new_value: float | None
    ratio: float | None
    kind: str
    reason: str | None = None
    variants: tuple[PayloadVariant, ...] = ()


@dataclass(frozen=True)
class PowerNet:
    """The payload-level NET verdict for one repriced power."""

    power: str
    payload_nets: tuple[PayloadNet, ...]
    ratio_lo: float | None  # min informative ratio (incl. 0.0 for a zeroed payload)
    ratio_hi: float | None  # max informative ratio
    n_evaluable: int  # payloads evaluated on both sides (ratio/zeroed/both_zero/activated)
    n_common: int  # payloads present on both sides (denominator of "evaluable X/Y")
    has_payloads: bool
    s_level: int
    roll: str

    @property
    def evaluable(self) -> bool:
        """True when at least one payload yields an informative signal (a finite
        ratio, a zero-out, or an activation) -- i.e. the NET says something."""
        return self.ratio_lo is not None or any(
            n.kind == "activated" for n in self.payload_nets
        )

    @property
    def direction(self) -> str:
        if self.ratio_lo is None or self.ratio_hi is None:
            return "n/a"
        if self.ratio_hi < 1 - _EPS:
            return "nerf"
        if self.ratio_lo > 1 + _EPS:
            return "buff"
        if abs(self.ratio_lo - 1) < _EPS and abs(self.ratio_hi - 1) < _EPS:
            return "wash"
        return "mixed"

    @property
    def dominant_reason(self) -> str | None:
        """Most common not-evaluable reason among the payloads (for the header
        when the whole power can't be evaluated)."""
        import collections

        reasons = [n.reason for n in self.payload_nets if n.kind == "unevaluable"]
        if not reasons:
            return None
        return collections.Counter(reasons).most_common(1)[0][0]


def _referenced_mod_flags(node: PowerNode, formula: str | None) -> frozenset[str]:
    """The distinct `Mod.<flag>` names a payload's FULLY-EXPANDED formula selects
    on (post SF expansion, so a flag hidden inside a referenced SF is found)."""
    if formula is None:
        return frozenset()
    expanded, _externals = expand_sf(formula, node.script_formulas)
    return frozenset(_MOD_FLAG_RE.findall(expanded))


def _combo_label(assignment: dict[str, bool]) -> str:
    """Human tag for a flag assignment; 'baseline' when there are no flags."""
    if not assignment:
        return "baseline"
    return ", ".join(f"{k}={'on' if v else 'off'}" for k, v in sorted(assignment.items()))


def _eval_side(
    node: PowerNode,
    formula: str | None,
    s_level: int,
    roll: str,
    mod_flags: dict[str, bool] | None = None,
):
    """(value, error) for one payload formula against one power version at ONE
    mod-flag assignment. Local SFs are textually expanded first; whatever remains
    external (incl. an unassigned Mod flag) falls through to the evaluator, which
    returns value=None + an error string (never a guess)."""
    if formula is None:
        return None, "payload has no damage formula"
    expanded, _externals = expand_sf(formula, node.script_formulas)
    res = evaluate_roll(expanded, roll=roll, skill_level=s_level, mod_flags=mod_flags)
    if res.value is None:
        return None, res.error
    return res.value, None


def _classify_pair(ov, oe, nv, ne) -> tuple[str, float | None, str | None]:
    """Classify one resolved (old, new) value pair -> (kind, ratio, reason)."""
    if ov is None or nv is None:
        if oe and ne:
            # both sides failed: keep BOTH errors when they differ (a formula
            # that changed can fail differently on each side; collapsing to the
            # new error alone would misreport the old side)
            reason = f"both sides: {ne}" if oe == ne else f"old side: {oe} | new side: {ne}"
        elif oe:
            reason = f"old side: {oe}"
        else:
            reason = f"new side: {ne}"
        return "unevaluable", None, reason
    oz, nz = abs(ov) < _EPS, abs(nv) < _EPS
    if oz and nz:
        return "both_zero", 1.0, None
    if oz and not nz:
        return "activated", None, None
    if nz and not oz:
        return "zeroed", 0.0, None
    return "ratio", nv / ov, None


def _variants_uniform(variants: list[PayloadVariant]) -> bool:
    """True when every flag combination lands on the same kind AND ratio — the
    flag cancels in the old/new comparison, so the variant spread carries no
    signal and collapses (keeps the report quiet for flag-invariant payloads)."""
    first = variants[0]
    for v in variants[1:]:
        if v.kind != first.kind:
            return False
        if (v.ratio is None) != (first.ratio is None):
            return False
        if v.ratio is not None and abs(v.ratio - first.ratio) > _EPS:
            return False
    return True


def _evaluate_common_payload(
    pid: int,
    old_node: PowerNode,
    old_f: str | None,
    new_node: PowerNode,
    new_f: str | None,
    s_level: int,
    roll: str,
) -> PayloadNet:
    """Evaluate a payload present on BOTH sides, enumerating every mod-flag
    combination. The baseline (all flags off) drives the headline fields; the
    per-combination breakdown rides in `variants` unless it collapses."""
    flags = sorted(
        _referenced_mod_flags(old_node, old_f) | _referenced_mod_flags(new_node, new_f)
    )
    if len(flags) > _MAX_MOD_FLAGS:
        return PayloadNet(
            pid, None, None, None, "unevaluable",
            f"{len(flags)} mod-flag combinations exceed the {_MAX_MOD_FLAGS}-flag "
            f"cap ({', '.join('Mod.' + f for f in flags)})",
        )

    variants: list[PayloadVariant] = []
    base_kind = base_ratio = base_reason = None
    base_ov = base_nv = None
    # itertools.product yields the all-False (baseline) combo first.
    for idx, combo in enumerate(itertools.product([False, True], repeat=len(flags))):
        assignment = dict(zip(flags, combo))
        ov, oe = _eval_side(old_node, old_f, s_level, roll, assignment)
        nv, ne = _eval_side(new_node, new_f, s_level, roll, assignment)
        kind, ratio, reason = _classify_pair(ov, oe, nv, ne)
        variants.append(PayloadVariant(_combo_label(assignment), ov, nv, ratio, kind))
        if idx == 0:  # all-flags-off baseline drives the headline fields
            base_kind, base_ratio, base_reason = kind, ratio, reason
            base_ov, base_nv = ov, nv

    kept = () if (not flags or _variants_uniform(variants)) else tuple(variants)
    return PayloadNet(
        pid, base_ov, base_nv, base_ratio, base_kind, base_reason, kept
    )


def _baseline_flags(node: PowerNode, formula: str | None) -> dict[str, bool]:
    """All-off assignment over a single side's mod flags — used for added/removed
    payloads (one-sided, no ratio) so their value still resolves instead of
    raising on an unassigned flag."""
    return {f: False for f in _referenced_mod_flags(node, formula)}


def _informative_ratios(n: PayloadNet) -> list[float]:
    """The ratio(s) a payload contributes to the power's range: its baseline for
    a plain ratio/zeroed, plus each mod-flag variant's ratio when they diverge."""
    if n.variants:
        return [v.ratio for v in n.variants if v.kind in ("ratio", "zeroed")]
    if n.kind in ("ratio", "zeroed"):
        return [n.ratio]
    return []


def evaluate_power_net(
    old: PowerNode,
    new: PowerNode,
    *,
    s_level: int = DEFAULT_SLEVEL,
    roll: str = DEFAULT_ROLL,
) -> PowerNet:
    """Evaluate every payload's damage output old vs new for one repriced power.

    Every payload id present in EITHER version is evaluated (an SF change flows
    into a textually-unchanged payload formula -- that is exactly the class of
    move the field-diff misses, e.g. Rogue_Flurry payload 0 = `SF_3` never
    changes text yet nets x1.4 because SF_16 1.4 -> 1.96 rides through it).
    """
    old_pl = {p.payload_id: p.damage_formula for p in old.payloads}
    new_pl = {p.payload_id: p.damage_formula for p in new.payloads}
    ids = sorted(set(old_pl) | set(new_pl))

    nets: list[PayloadNet] = []
    for pid in ids:
        in_old, in_new = pid in old_pl, pid in new_pl
        if in_old and not in_new:
            ov, oe = _eval_side(old, old_pl[pid], s_level, roll, _baseline_flags(old, old_pl[pid]))
            nets.append(PayloadNet(pid, ov, None, None, "removed", oe))
            continue
        if in_new and not in_old:
            nv, ne = _eval_side(new, new_pl[pid], s_level, roll, _baseline_flags(new, new_pl[pid]))
            nets.append(PayloadNet(pid, None, nv, None, "added", ne))
            continue
        nets.append(
            _evaluate_common_payload(pid, old, old_pl[pid], new, new_pl[pid], s_level, roll)
        )

    # informative ratios include every mod-flag variant's ratio, so a flag that
    # moves the ratio (an asymmetric old->new flag structure) widens the range
    # honestly instead of hiding behind the baseline.
    informative = [r for n in nets for r in _informative_ratios(n)]
    ratio_lo = min(informative) if informative else None
    ratio_hi = max(informative) if informative else None
    n_evaluable = sum(
        1 for n in nets if n.kind in ("ratio", "zeroed", "both_zero", "activated")
    )
    n_common = sum(1 for n in nets if n.kind not in ("added", "removed"))

    return PowerNet(
        power=new.name,
        payload_nets=tuple(nets),
        ratio_lo=ratio_lo,
        ratio_hi=ratio_hi,
        n_evaluable=n_evaluable,
        n_common=n_common,
        has_payloads=bool(ids),
        s_level=s_level,
        roll=roll,
    )


def evaluate_payload_values(
    node: PowerNode,
    *,
    s_level: int = DEFAULT_SLEVEL,
    roll: str = DEFAULT_ROLL,
) -> dict[int, dict[str, float | None]]:
    """Standalone per-payload output values for ONE power version (not a diff) —
    the census/inspection surface. Each payload maps to {flag_label: value} over
    its mod-flag combinations ('baseline' when it has none). A payload that fails
    to resolve maps every combination to None (never a guessed number)."""
    out: dict[int, dict[str, float | None]] = {}
    for p in node.payloads:
        flags = sorted(_referenced_mod_flags(node, p.damage_formula))
        values: dict[str, float | None] = {}
        for combo in itertools.product([False, True], repeat=len(flags)):
            assignment = dict(zip(flags, combo))
            val, _err = _eval_side(node, p.damage_formula, s_level, roll, assignment)
            values[_combo_label(assignment)] = val
        out[p.payload_id] = values
    return out


def _fmt_val(v: float | None) -> str:
    if v is None:
        return "?"
    return f"{v:.4g}"


def _fmt_ratio(r: float) -> str:
    return f"x{r:.2f}"


def summary_line(pn: PowerNet) -> str:
    """The per-power NET headline BODY (the caller supplies the `net:`/`**net**`
    label, so this does not repeat it). Leads the power's section in the report."""
    anchor = f"sLevel={pn.s_level}, {pn.roll} roll"
    if not pn.has_payloads:
        return f"n/a (no damage payloads); {anchor}"

    # a payload id present on only one side is a structural change (a damage
    # source added/removed) — a real move with no computable ratio. It must
    # surface in the headline, not hide behind "no payload output moved".
    n_added = sum(1 for n in pn.payload_nets if n.kind == "added")
    n_removed = sum(1 for n in pn.payload_nets if n.kind == "removed")
    struct = f"+{n_added} payload / -{n_removed}" if (n_added or n_removed) else ""

    if not pn.evaluable:
        reason = pn.dominant_reason
        if reason is not None:
            base = f"not evaluable ({reason})"
            if struct:
                base = f"{base}; {struct}"
        elif struct:
            base = f"{struct}; no evaluable movement"
        else:
            # payloads resolved fine but carry no signal (all `0` placeholders)
            base = "no payload output moved (placeholder/both-zero)"
        return f"{base}; {anchor}"

    if pn.ratio_lo is None:  # only activations, no finite ratios
        n_act = sum(1 for n in pn.payload_nets if n.kind == "activated")
        body = f"{n_act} payload(s) 0->nonzero"
    elif abs(pn.ratio_hi - pn.ratio_lo) < _EPS:
        body = f"{_fmt_ratio(pn.ratio_lo)} [{pn.direction}]"
    else:
        body = f"{_fmt_ratio(pn.ratio_lo)}..{_fmt_ratio(pn.ratio_hi)} [{pn.direction}]"

    extras = []
    n_act = sum(1 for n in pn.payload_nets if n.kind == "activated")
    if n_act and pn.ratio_lo is not None:
        extras.append(f"{n_act} payload 0->nonzero")
    n_bz = sum(1 for n in pn.payload_nets if n.kind == "both_zero")
    if n_bz:
        extras.append(f"{n_bz} both-zero")
    n_var = sum(1 for n in pn.payload_nets if n.variants)
    if n_var:
        extras.append(f"{n_var} mod-flag-variant")
    if struct:
        extras.append(struct)
    extra_str = f"; {', '.join(extras)}" if extras else ""
    return f"{body} (evaluable {pn.n_evaluable}/{pn.n_common}{extra_str}; {anchor})"


def _variant_note(n: PayloadNet) -> str:
    """Tagged per-flag-combination breakdown for a payload whose ratio depends on
    a mod-flag (empty when the flag cancels / the payload has none). The headline
    value is the all-off baseline; this shows every combination so no assignment
    is silently privileged."""
    if not n.variants:
        return ""
    parts = []
    for v in n.variants:
        if v.kind == "ratio":
            parts.append(f"{v.label}: {_fmt_val(v.old_value)}->{_fmt_val(v.new_value)} ({_fmt_ratio(v.ratio)})")
        elif v.kind == "zeroed":
            parts.append(f"{v.label}: {_fmt_val(v.old_value)}->0 (x0.00)")
        elif v.kind == "activated":
            parts.append(f"{v.label}: 0->{_fmt_val(v.new_value)}")
        elif v.kind == "both_zero":
            parts.append(f"{v.label}: both-zero")
        else:
            parts.append(f"{v.label}: not evaluable")
    return f"; mod-flag variants [{', '.join(parts)}]"


def payload_lines(pn: PowerNet, *, reason_cap: int = 220) -> list[str]:
    """Per-payload evidence sub-lines. both_zero placeholders are collapsed into
    the summary (a count), never listed -- no signal, only noise."""
    lines: list[str] = []
    for n in pn.payload_nets:
        if n.kind == "both_zero":
            continue
        if n.kind == "ratio":
            lines.append(
                f"payload {n.payload_id}: {_fmt_val(n.old_value)} -> "
                f"{_fmt_val(n.new_value)} ({_fmt_ratio(n.ratio)}){_variant_note(n)}"
            )
        elif n.kind == "zeroed":
            lines.append(
                f"payload {n.payload_id}: {_fmt_val(n.old_value)} -> 0 (x0.00, zeroed){_variant_note(n)}"
            )
        elif n.kind == "activated":
            lines.append(
                f"payload {n.payload_id}: 0 -> {_fmt_val(n.new_value)} (0->nonzero){_variant_note(n)}"
            )
        elif n.kind in ("added", "removed"):
            val = n.new_value if n.kind == "added" else n.old_value
            shown = _fmt_val(val) if val is not None else "not evaluable"
            lines.append(f"payload {n.payload_id}: {n.kind} ({shown})")
        else:  # unevaluable
            reason = n.reason or "unknown"
            if len(reason) > reason_cap:
                reason = reason[:reason_cap] + " ...[truncated]"
            lines.append(f"payload {n.payload_id}: not evaluable ({reason})")
    return lines
