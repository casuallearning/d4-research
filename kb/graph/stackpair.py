"""Per-stack × max-stack pairing detector (pipeline loop #2).

THE GAP (KB lesson id 1, validated 2026-07-01 on patch 3.1.0): when a patch —
or a scorer — prices a per-stack coefficient and its max-stack count as two
INDEPENDENT scalars, inverse paired moves masquerade as huge buffs/nerfs. The
Oath_Judgement wash is the canonical case: SF_5 0.08 -> 0.8 reads as +900%,
but its paired max-stack SF_6 10 -> 1 makes the product a WASH (0.08x10 = 0.8x1
= 0.8). Pipeline TODO from that lesson: "chain extractor should auto-pair
stack-count and per-stack SFs before the scorer prices them."

This module DETECTS the pairing from primary data so the repricer reports the
PRODUCT delta (per_stack x max_stacks), retaining both factors as sub-fields.

Two data shapes, both primary-sourced:

- POWER shape (Paladin_Oath_Judgement): a stacking buff's tMaxStackCount
  references an SF (the max-stack source); the per-stack coefficient is the
  SIBLING SF the same consumer imports from the same source power. Oath's own
  buff caps at 1 -- the signal lives in the CONSUMER (Paladin_Sub_Judgement:
  SF_18 = Oath SF_5 per-stack, SF_19 = Oath SF_6 = buff[4].tMaxStackCount).
  So detection MUST scan consumers, not the source power alone.

- AFFIX shape (Duelist legendary_barb_005_x2): the passive power reads
  Affix."Static Value N" as a buff's tMaxStackCount (the stack cap); the
  per-stack coefficient is the affix's own damage attribute (Affix_Value_1 =
  0.045 + rank ramp). Correct price is per_stack x cap (~0.45-0.65 of weapon
  damage), NEVER the per-stack alone.

Scope (pipeline loop #2): extractor/repricer-layer pairing. The scorer
(score_nuclei) already detects the two sides separately -- MaxStacks owners in
PASS 1, `[per-stack]` payoffs in PASS 2 -- but never pairs them; magnitude.py
multiplies them at scoring time from engine-derived stacks. Wiring the pair
into score_nuclei is the deferred follow-up (see PR body); this module does not
touch it.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

from .d4data import POWER_DIR
from .evaluate import evaluate_roll
from .model import AffixNode, PowerNode
from .powers import parse_power_file

# consumer SF that imports another power's SF: PowerTag.X."Script Formula N"
_POWERTAG_SF = re.compile(r'PowerTag\.(\w+)\."Script Formula\s*(\d+)"')
# an SF reference inside a tMaxStackCount value string, e.g. "SF_19"
_SF_REF = re.compile(r"\bSF_(\d+)\b")
# an affix static-value reference: Affix.X."Static Value N"
_AFFIX_STATIC = re.compile(r'Affix\.(\w+)\."Static Value\s*(\d+)"')


@dataclass(frozen=True)
class StackPair:
    """A detected (per-stack coefficient, max-stack count) pair on a POWER,
    expressed in the SOURCE power's SF indices -- the coordinate system the
    repricer diffs in."""

    source_power: str
    per_stack_sf: int
    max_stack_sf: int
    consumer_power: str  # where the max-stack wiring was observed
    provenance: str

    @property
    def sf_indices(self) -> tuple[int, int]:
        return (self.per_stack_sf, self.max_stack_sf)


@dataclass(frozen=True)
class AffixStackPair:
    """A detected pair on an AFFIX: a per-stack damage coefficient (an affix
    attribute) capped by one of the affix's arStaticValues, wired as the
    passive power's buff tMaxStackCount."""

    affix_name: str
    per_stack_attr_id: int
    per_stack_formula: str  # the affix attribute's value formula
    cap_static_index: int
    cap_value: float
    passive_power: str
    provenance: str


# --------------------------------------------------------------------------
# POWER shape
# --------------------------------------------------------------------------


def _import_map(consumer: PowerNode) -> dict[int, tuple[str, int]]:
    """consumer SF index -> (source power name, source SF index) for every SF
    of `consumer` that is EXACTLY a bare cross-power import.

    fullmatch, not search (PR #77 rev-2): a SCALED reference like
    `PowerTag.X."Script Formula 5" * 0.5` or `SF_14 * PowerTag.X."..."` is a
    derived value, NOT a passthrough import -- treating it as one fabricates
    pairs (and would suppress the real script_formula deltas)."""
    out: dict[int, tuple[str, int]] = {}
    for idx, formula in consumer.script_formulas.items():
        m = _POWERTAG_SF.fullmatch((formula or "").strip())
        if m:
            out[idx] = (m.group(1), int(m.group(2)))
    return out


def _buff_maxstack_formulas(power_name: str) -> list[str]:
    """The tMaxStackCount value string of every buff on the named power that
    references at least one SF (read from raw -- BuffSpec doesn't carry it).
    Returned as whole formulas so callers can tell a SINGLE cap (`SF_4`) from a
    RATIO (`SF_2 / SF_1`) -- a ratio's operands are NOT independent caps."""
    path = POWER_DIR / f"{power_name}.pow.json"
    if not path.exists():
        return []
    raw = json.loads(path.read_text())
    out: list[str] = []
    for buff in raw.get("arBuffs") or []:
        value = (buff.get("tMaxStackCount") or {}).get("value") or ""
        if _SF_REF.search(value):
            out.append(value)
    return out


def _plausible_cap(formula: str | None) -> bool:
    """A stack cap is a positive whole number. When the cap SF is a plain
    numeric literal, enforce that (rejects the fractional 'caps' that ratio
    operands and mis-adjacency produce -- e.g. Warlock_Demon_Wall's 0.02).
    Symbolic caps (affix statics, '1 + upgrades') can't be evaluated cheaply
    and are allowed -- the single-SF + cap-set-exclusion rules already gate
    them."""
    if formula is None:
        return False
    n = _as_number(formula)
    if n is None:
        return True  # symbolic -- not cheaply checkable, allow
    return n >= 1 and abs(n - round(n)) < 1e-9


def detect_pairs_via_consumer(consumer: PowerNode) -> list[StackPair]:
    """StackPairs a single consumer power reveals about the SOURCE powers it
    imports from.

    A source SF is a MAX-STACK source when the consumer wires it (through one
    of its own SFs) into a buff's tMaxStackCount. Its per-stack PARTNER is the
    ADJACENT source SF (max-1 preferred, else max+1) that the SAME consumer
    also imports -- the shape of Oath SF_5 (per-stack) / SF_6 (cap) both read
    by Sub_Judgement.

    THREE hardening rules keep the detector from over-generating (PR #77 rev-2
    review -- 6 of 23 pairs were false, dormant only by patch luck):
      1. SINGLE-SF caps only. A tMaxStackCount that is a ratio (`SF_2 / SF_1`,
         Impale / HolyShock / Familiar) is one computed cap, not two -- its
         operands are NOT independent cap sources.
      2. Cap-set SFs are excluded from per-stack-partner candidacy. An SF that
         appears in ANY tMaxStackCount (even a ratio) is part of a cap
         expression and cannot double as the per-stack coefficient (Impale
         labelled a ratio operand as per-stack).
      3. A cap must be a plausible stack count: a positive whole number when
         it's a numeric literal (rejects Warlock_Demon_Wall's 0.02 'cap').
    """
    imports = _import_map(consumer)
    if not imports:
        return []
    formulas = _buff_maxstack_formulas(consumer.name)
    if not formulas:
        return []

    # consumer SF indices that are SINGLE caps vs part of ANY cap expression
    single_cap_consumer_sfs: set[int] = set()
    all_cap_consumer_sfs: set[int] = set()
    for formula in formulas:
        refs = {int(m.group(1)) for m in _SF_REF.finditer(formula)}
        all_cap_consumer_sfs.update(refs)
        if len(refs) == 1:  # rule 1: a lone SF is a real single cap
            single_cap_consumer_sfs.add(next(iter(refs)))

    def _to_sources(consumer_sfs: set[int]) -> dict[str, set[int]]:
        out: dict[str, set[int]] = {}
        for c_idx in consumer_sfs:
            if c_idx in imports:
                src, src_idx = imports[c_idx]
                out.setdefault(src, set()).add(src_idx)
        return out

    single_cap_sources = _to_sources(single_cap_consumer_sfs)
    all_cap_sources = _to_sources(all_cap_consumer_sfs)  # rule 2 exclusion set
    if not single_cap_sources:
        return []
    imported_by_source: dict[str, set[int]] = {}
    for src, src_idx in imports.values():
        imported_by_source.setdefault(src, set()).add(src_idx)

    source_cache: dict[str, PowerNode | None] = {}

    def _source_sf_value(src: str, idx: int) -> str | None:
        if src not in source_cache:
            path = POWER_DIR / f"{src}.pow.json"
            try:
                source_cache[src] = parse_power_file(path) if path.exists() else None
            except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
                source_cache[src] = None
        node = source_cache[src]
        return node.script_formulas.get(idx) if node else None

    pairs: list[StackPair] = []
    for src, cap_idxs in single_cap_sources.items():
        available = imported_by_source.get(src, set())
        excluded = all_cap_sources.get(src, set())  # rule 2
        for cap_idx in sorted(cap_idxs):
            if not _plausible_cap(_source_sf_value(src, cap_idx)):  # rule 3
                continue
            partner = None
            for cand in (cap_idx - 1, cap_idx + 1):  # per-stack usually precedes
                if cand in available and cand != cap_idx and cand not in excluded:
                    partner = cand
                    break
            if partner is None:
                continue
            pairs.append(
                StackPair(
                    source_power=src,
                    per_stack_sf=partner,
                    max_stack_sf=cap_idx,
                    consumer_power=consumer.name,
                    provenance=(
                        f"data:{consumer.name} imports {src} SF_{partner}"
                        f"(per-stack)+SF_{cap_idx}; SF_{cap_idx} wired as a "
                        f"single-SF buff tMaxStackCount"
                    ),
                )
            )
    return pairs


def _consumer_candidate_files() -> list[str]:
    """Power names whose raw carries a buff tMaxStackCount referencing an SF --
    the only powers that can reveal a max-stack source. Uses ripgrep for the
    prefilter (falls back to a full scan if rg is unavailable)."""
    import subprocess

    try:
        out = subprocess.run(
            [
                "rg",
                "-Ul",
                r'"tMaxStackCount": \{\s*"value": "SF_',
                str(POWER_DIR),
            ],
            capture_output=True,
            text=True,
            check=False,
        ).stdout
    except FileNotFoundError:
        out = ""
    names = sorted(
        os.path.basename(line.strip()).removesuffix(".pow.json")
        for line in out.splitlines()
        if line.strip()
    )
    if names:
        return names
    # fallback: scan every power file (slow, deterministic)
    return sorted(p.name.removesuffix(".pow.json") for p in POWER_DIR.glob("*.pow.json"))


def build_power_pair_index() -> dict[str, list[StackPair]]:
    """{source_power -> [StackPair]} over every consumer that wires a
    cross-power SF into a buff tMaxStackCount. Built once; the repricer keys
    into it by the power being diffed. Deterministic (sorted candidate scan)."""
    index: dict[str, list[StackPair]] = {}
    for name in _consumer_candidate_files():
        path = POWER_DIR / f"{name}.pow.json"
        if not path.exists():
            continue
        try:
            consumer = parse_power_file(path)
        except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
            continue
        for pair in detect_pairs_via_consumer(consumer):
            index.setdefault(pair.source_power, []).append(pair)
    return index


def detect_power_pairs(source_name: str) -> list[StackPair]:
    """StackPairs for one source power (scans its consumers). Convenience for
    tests and single-power queries; the reprice pass builds the full index
    once instead."""
    return build_power_pair_index().get(source_name, [])


def _as_number(formula: str | None) -> float | None:
    """A plain numeric literal SF value, else None. Product-reporting only
    fires on numeric-literal pairs -- symbolic SFs stay listed independently
    (no invented arithmetic)."""
    if formula is None:
        return None
    try:
        return float(formula.strip())
    except (ValueError, AttributeError):
        return None


def product_delta_detail(
    pair: StackPair, old: PowerNode, new: PowerNode
) -> str | None:
    """The product-delta line for a pair whose BOTH members changed, or None
    when the pair doesn't apply (a member missing, or non-numeric values that
    can't be multiplied). Format matches the KB lesson:
    'SF_5xSF_6: 0.08x10 -> 0.8x1: net x1.00 (rescale)'."""
    per, cap = pair.per_stack_sf, pair.max_stack_sf
    op, oc = old.script_formulas.get(per), old.script_formulas.get(cap)
    np_, nc = new.script_formulas.get(per), new.script_formulas.get(cap)
    if None in (op, oc, np_, nc):
        return None
    per_changed = op != np_
    cap_changed = oc != nc
    if not (per_changed and cap_changed):
        return None  # negative control: only one member moved -> not a paired move
    ops, ocs, nps, ncs = _as_number(op), _as_number(oc), _as_number(np_), _as_number(nc)
    if None in (ops, ocs, nps, ncs):
        return None  # symbolic -- leave the raw scalar deltas alone
    old_prod = ops * ocs
    new_prod = nps * ncs
    if old_prod == 0:
        net = "undef (old product 0)"
    else:
        ratio = new_prod / old_prod
        kind = "wash" if abs(ratio - 1.0) < 1e-9 else "rescale"
        net = f"x{ratio:.2f} ({kind})"
    return (
        f"SF_{per}xSF_{cap} [per-stack x max-stacks]: "
        f"{op}x{oc} -> {np_}x{nc}: product {old_prod:g} -> {new_prod:g}: net {net}"
    )


# --------------------------------------------------------------------------
# AFFIX shape
# --------------------------------------------------------------------------


def _coeff_formula(attr) -> str | None:
    """The evaluable value formula for an affix attribute (mirrors
    scorer._roll_of). A gbid-driven attr's real formula lives in
    ValueSpec.ranges (the IP-segmented AttributeFormulas rows) -- the `gbid`
    field is the entry NAME, NOT a formula, and must never be fed to
    evaluate_roll (PR #77 rev-2). Inline attrs use their own formula; gbid
    attrs carry a placeholder inline '0'."""
    spec = attr.value
    if spec.kind == "inline":
        return spec.inline_formula
    if spec.kind == "gbid" and spec.ranges:
        return spec.ranges[-1].formula  # highest item-power segment
    return None


def detect_affix_pair(affix: AffixNode) -> AffixStackPair | None:
    """A per-stack affix coefficient capped by one of its arStaticValues,
    wired as the passive power's buff tMaxStackCount (the Duelist shape).

    Returns None unless: the affix has static values AND a passive power whose
    buff tMaxStackCount resolves (through the power's SFs) to
    Affix.{affix}."Static Value N", AND the affix carries a damage attribute to
    serve as the per-stack coefficient.
    """
    if not affix.static_values or not affix.passive_power:
        return None
    path = POWER_DIR / f"{affix.passive_power}.pow.json"
    if not path.exists():
        return None
    power = parse_power_file(path)

    # local SF indices wired as a SINGLE-SF buff tMaxStackCount (rule 1: a ratio
    # is not a single cap -- its operands aren't independent static-cap sources)
    cap_sf_idxs: set[int] = set()
    for formula in _buff_maxstack_formulas(affix.passive_power):
        refs = {int(m.group(1)) for m in _SF_REF.finditer(formula)}
        if len(refs) == 1:
            cap_sf_idxs.add(next(iter(refs)))

    cap_index: int | None = None
    for sf_idx in sorted(cap_sf_idxs):
        formula = power.script_formulas.get(sf_idx) or ""
        m = _AFFIX_STATIC.search(formula)
        if not m:
            continue
        ref_affix, static_n = m.group(1), int(m.group(2))
        # charm-form affixes read the base form's statics
        base = affix.name.removeprefix("Talisman_Charm_Affix_")
        if ref_affix in (affix.name, base) and static_n < len(affix.static_values):
            cap_index = static_n
            break
    if cap_index is None:
        return None

    # per-stack coefficient: the affix's damage attribute (first attr with an
    # evaluable value). Duelist carries exactly one: Affix_Value_1.
    coeff = None
    for attr in affix.attributes:
        formula = _coeff_formula(attr)
        if formula and formula != "0":
            coeff = (attr.attr_id, formula)
            break
    if coeff is None:
        return None

    return AffixStackPair(
        affix_name=affix.name,
        per_stack_attr_id=coeff[0],
        per_stack_formula=coeff[1],
        cap_static_index=cap_index,
        cap_value=float(affix.static_values[cap_index]),
        passive_power=affix.passive_power,
        provenance=(
            f"data:{affix.passive_power} buff tMaxStackCount = "
            f'Affix.{affix.name}."Static Value {cap_index}"'
            f" ({affix.static_values[cap_index]:g}); per-stack = attr "
            f"{coeff[0]}"
        ),
    )


def price_affix_pair(
    affix: AffixNode,
    *,
    roll: str = "max",
    item_power: int = 800,
    legendary_rank: int = 1,
) -> tuple[float, float, float] | None:
    """(product, per_stack_value, cap) for a detected affix pair, or None.

    The product is the headline value; per_stack alone under-prices by the full
    stack cap (Duelist: 0.045/stack x 10 = 0.45-0.65 of weapon damage, not
    0.045)."""
    pair = detect_affix_pair(affix)
    if pair is None:
        return None
    res = evaluate_roll(
        pair.per_stack_formula,
        roll=roll,
        item_power=item_power,
        legendary_rank=legendary_rank,
    )
    if res.value is None:
        return None
    return (res.value * pair.cap_value, res.value, pair.cap_value)
