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

SCOPE (the single-power split the loop authorized): payload formulas are
resolved through the power's OWN script-formula table (`expand_sf`) and the
evaluator's native handling (Table(idx, sLevel), roll_quality, RandomFloat).
Terms that reference ANOTHER file -- cross-power imports
(`PowerTag.X."Script Formula N"`), affix values (`Affix_Value_N#...`), or the
runtime `Mod.*` upgrade-flag ternaries -- are NOT resolved here; the payload is
marked NOT-EVALUABLE with the evaluator's own error string and COUNTED. Never a
silent guess. Cross-file import resolution is the flagged follow-up (see the
PR body): the Boulder real payload stays not-evaluable because SF_0 carries a
`Mod.Shapeshift_Default ? ... : ...` ternary the sim's single-ternary
preprocessor can't parse -- the fixture models that shape with pinned inputs.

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

from dataclasses import dataclass

from .evaluate import evaluate_roll
from .model import PowerNode
from .powers import expand_sf

# The documented endgame anchor. sLevel drives Table(34, sLevel) (the skill-rank
# damage table); 15 is the rank the Table indexing was calibrated on.
DEFAULT_SLEVEL = 15
DEFAULT_ROLL = "max"
_EPS = 1e-9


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
    """

    payload_id: int
    old_value: float | None
    new_value: float | None
    ratio: float | None
    kind: str
    reason: str | None = None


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


def _eval_side(node: PowerNode, formula: str | None, s_level: int, roll: str):
    """(value, error) for one payload formula against one power version. Local
    SFs are textually expanded first; whatever remains external falls through to
    the evaluator, which returns value=None + an error string (never a guess)."""
    if formula is None:
        return None, "payload has no damage formula"
    expanded, _externals = expand_sf(formula, node.script_formulas)
    res = evaluate_roll(expanded, roll=roll, skill_level=s_level)
    if res.value is None:
        return None, res.error
    return res.value, None


def _classify(pid: int, ov, oe, nv, ne) -> PayloadNet:
    """Turn a resolved (old, new) pair into a PayloadNet."""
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
        return PayloadNet(pid, ov, nv, None, "unevaluable", reason)
    oz, nz = abs(ov) < _EPS, abs(nv) < _EPS
    if oz and nz:
        return PayloadNet(pid, ov, nv, 1.0, "both_zero")
    if oz and not nz:
        return PayloadNet(pid, ov, nv, None, "activated")
    if nz and not oz:
        return PayloadNet(pid, ov, nv, 0.0, "zeroed")
    return PayloadNet(pid, ov, nv, nv / ov, "ratio")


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
            ov, oe = _eval_side(old, old_pl[pid], s_level, roll)
            nets.append(PayloadNet(pid, ov, None, None, "removed", oe))
            continue
        if in_new and not in_old:
            nv, ne = _eval_side(new, new_pl[pid], s_level, roll)
            nets.append(PayloadNet(pid, None, nv, None, "added", ne))
            continue
        ov, oe = _eval_side(old, old_pl[pid], s_level, roll)
        nv, ne = _eval_side(new, new_pl[pid], s_level, roll)
        nets.append(_classify(pid, ov, oe, nv, ne))

    informative = [n.ratio for n in nets if n.kind in ("ratio", "zeroed")]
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
    if struct:
        extras.append(struct)
    extra_str = f"; {', '.join(extras)}" if extras else ""
    return f"{body} (evaluable {pn.n_evaluable}/{pn.n_common}{extra_str}; {anchor})"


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
                f"{_fmt_val(n.new_value)} ({_fmt_ratio(n.ratio)})"
            )
        elif n.kind == "zeroed":
            lines.append(
                f"payload {n.payload_id}: {_fmt_val(n.old_value)} -> 0 (x0.00, zeroed)"
            )
        elif n.kind == "activated":
            lines.append(
                f"payload {n.payload_id}: 0 -> {_fmt_val(n.new_value)} (0->nonzero)"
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
