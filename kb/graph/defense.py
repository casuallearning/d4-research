"""Defense scorer v1: EHP packages from primary data + desc shapes.

Phil's framing (issue #42): "best bang for our buck for defense options" —
e.g. Glynn's Anvil + Resolve stacks ≈ unkillable, at the cost of OP-stack
investment. Defense is modeled as PACKAGES (archetypes with engines and
cliffs), mirroring the offense magnitude module.

The Resolve mechanics this module rests on (PR #43 review-corrected):
- BASE: the Resolve buff grants +25% ARMOR while active [data: the buff
  tooltip in the pinned catalog — "Armor increased by ... while active.
  Direct damage consumes a stack"; SF_0's ternary matches term-for-term:
  Protection_02 -> 0.50, paladin_032 -> +0.05, base 0.25]. NOT damage
  reduction — the first draft of this module misread it, and the armor
  EHP contribution is UNMODELED pending the armor pass (KNOWN_GAPS).
- STACKS ARE A CONSUMABLE BUFFER [data: same tooltip]: direct hits strip
  stacks; the buff persists while >0 remain. bInfinite = no time decay.
- PER-STACK DR CONVERTERS turn CURRENT stack count into DR: Glynn's Anvil
  ("[x]% Damage Reduction per Resolve"), Paladin_Talent_Valor_07,
  Talisman_SetPower_Pala01_02 ("for each Minimum Resolve"), and parallel
  shapes in other stack families (see scan) — additive WITHIN a source,
  multiplicative ACROSS sources [web].
- DR past 100% is LIVE GAME BEHAVIOR: Glynn's-immortality builds are the
  post-3.0.2 meta [web: icy-veins/kami-labs; Glynn's DR was broken before
  3.0.2]. The model reports raw totals and flags them — a >=100% result
  is a real build property to PURSUE, not a model break.

EHP model:
    ehp = (1 + life_pct) / prod(1 - dr_i)
DR totals above _ABSURD_DR are FLAGGED, never clamped (no-silent-caps).
Two coupled metrics, reported together:
    ehp_multiplier  — at the GIVEN stack count. Because converters read
                      CURRENT stacks and hits strip stacks, the full-
                      buffer number is a CEILING that decays under fire
                      (ehp_curve renders the decay) — the Banished-cliff
                      lesson, defensive edition.
    buffer_depth    — consumable stacks (hits absorbed); refresh rate is
                      an ENGINE question (unmodeled v1)

Archetypes recorded but unmodeled in v1 (KNOWN_GAPS): Selig resource-shield
(Melted Heart + low-life + endurant gloves [Phil-reported]; needs item
slots), armor scaling incl. armor->damage conversions (paragon census gap;
Phil's Castle ~100x anchor).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .descshapes import strip_markup
from .evaluate import evaluate_roll

_ABSURD_DR = 0.85  # flag threshold [assumed sanity bound, not a game cap]

# DR attrs in attributes.json that are damage-chain-relevant defensively.
# Debug_/PvE-class attrs excluded.
_DR_DENY = re.compile(r"Debug_|_PvE|Duration")
_DR_NAME = re.compile(r"Damage_Reduction")
_LIFE_NAME = re.compile(r"Hitpoints_Max_Percent_Bonus|Hitpoints_Max_Bonus$")

# desc shapes for stack->DR converters (PR #43 review: "per X" alone missed
# "for each"/"for every"/"per stack of" and literal-percent talent text)
_PER_STACK_DR = re.compile(
    r"\[([^\]|]+)[^\]]*\]\s*(?:additional\s+)?Damage Reduction\s+"
    r"(?:per|for each|for every)\s+(?:stack of\s+)?([A-Za-z][\w ]{2,24}?)\b",
    re.I,
)
_PER_STACK_DR_LITERAL = re.compile(
    r"(\d+(?:\.\d+)?)%[^.\[]{0,24}?Damage Reduction\s+"
    r"(?:per|for each|for every)\s+(?:stack of\s+)?([A-Za-z][\w ]{2,24}?)\b",
    re.I,
)
# desc shape: flat "[...]% Damage Reduction while/when <condition>"
_COND_DR = re.compile(
    r"\[([^\]|]+)[^\]]*\]\s*Damage Reduction(?:\s+(while|when|against)\s+([A-Za-z' ]{3,32}?))?[,.]",
    re.I,
)


@dataclass(frozen=True)
class DefenseComponent:
    affix_name: str
    kind: str  # 'flat_dr' | 'per_stack_dr' | 'life_pct' | 'base_stack_dr'
    value: float  # DR fraction (per stack for per_stack_dr) or life fraction
    condition: str | None
    provenance: str


@dataclass
class EhpResult:
    ehp_multiplier: float
    buffer_depth: float  # consumable stacks absorbed (0 = no buffer system)
    dr_sources: list[tuple[str, float]] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)


# Resolve base buff: +25% ARMOR while active [data: buff tooltip; SF_0].
# Armor's EHP contribution is UNMODELED (diminishing-returns curve, level-
# dependent — the armor pass is iteration 3 territory). Kept as a named
# constant so nothing mistakes it for DR again (PR #43 review KILL #1).
# Anti-synergy note [data]: Protection_02 doubles this armor term but CAPS
# Resolve at 3 stacks — gutting converter DR and the buffer.
RESOLVE_BASE_ARMOR_PCT = 0.25


def scan_desc_dr(affixes: dict[str, dict]) -> dict[str, DefenseComponent]:
    """Per-stack and conditional DR shapes from Maxroll descs. Returns the
    PER-STACK converters keyed by affix name (the Glynn's shape); flat
    conditional DR detection is census-level v1 (values need the same
    Affix_Value resolution as descshapes.resolve_formula)."""
    out: dict[str, DefenseComponent] = {}
    for name, entry in affixes.items():
        desc = strip_markup(entry.get("desc"))
        if not desc or "Damage Reduction" not in desc:
            continue
        m = _PER_STACK_DR.search(desc)
        lit = None if m else _PER_STACK_DR_LITERAL.search(desc)
        if m:
            out[name] = DefenseComponent(
                affix_name=name,
                kind="per_stack_dr",
                value=float("nan"),  # resolved against the affix roll by caller
                condition=f"per {m.group(2).strip()}",
                provenance="maxroll-desc:per-stack-dr",
            )
        elif lit:
            out[name] = DefenseComponent(
                affix_name=name,
                kind="per_stack_dr",
                value=float(lit.group(1)) / 100.0,
                condition=f"per {lit.group(2).strip()}",
                provenance="maxroll-desc:per-stack-dr-literal",
            )
    return out


def ehp_curve(
    sources: list["DefenseComponent"], *, max_stacks: float
) -> list[tuple[float, float]]:
    """EHP at each stack count from full buffer down to zero — converters
    read CURRENT stacks, so this is the decay under fire (the full-buffer
    number is a ceiling, not sustained mitigation)."""
    pts = []
    s = int(max_stacks)
    for n in range(s, -1, -max(1, s // 4) if s else 1):
        pts.append((float(n), ehp_package(sources, stacks=float(n)).ehp_multiplier))
    if pts and pts[-1][0] != 0:
        pts.append((0.0, ehp_package(sources, stacks=0.0).ehp_multiplier))
    return pts


def per_stack_dr_value(affix, roll: str = "max", item_power: int = 800) -> float | None:
    """The rolled per-stack DR fraction for a desc converter (Glynn's:
    Affix_Value_1 in PERCENT units -> /100). Rank-scaled rolls use the
    catalog's per-affix maximumRank mapping (PR #40 mechanism — Glynn's
    `2.5 + (rank-1)*0.1` at max rank 16 = 4.0%, matching the web 2.5-4.0)."""
    from .descshapes import rank_for_roll

    rank = rank_for_roll(affix.name, roll)
    for attr in affix.attributes:
        spec = attr.value
        formula = (
            spec.inline_formula
            if spec.kind == "inline"
            else (spec.ranges[-1].formula if spec.kind == "gbid" and spec.ranges else None)
        )
        if formula:
            res = evaluate_roll(
                formula, roll=roll, item_power=item_power, legendary_rank=rank
            )
            if res.value is not None:
                return res.value / 100.0
    return None


def ehp_package(
    sources: list[DefenseComponent],
    *,
    stacks: float = 0.0,
    base_flat_dr: float | None = None,
) -> EhpResult:
    """EHP multiplier for a defensive loadout at a given stack count.

    Stacking rules [assumed until calibrated against Phil's Paladin]:
    per-stack sources scale additively WITHIN the source (value x stacks),
    sources combine MULTIPLICATIVELY across (1-dr) factors [web].
    """
    result = EhpResult(ehp_multiplier=1.0, buffer_depth=stacks)
    result.assumptions.append(
        "DR stacking: additive within a per-stack source, multiplicative "
        "across sources [web + assumed; calibration = one in-game DR% read]"
    )
    life = 0.0
    taken = 1.0
    if base_flat_dr is not None:
        if stacks <= 0:
            result.assumptions.append(
                "base flat DR requires >=1 stack — stacks=0 means it is OFF"
            )
        else:
            taken *= 1 - base_flat_dr
            result.dr_sources.append(("base_flat_dr[data:SF_0]", base_flat_dr))
    for src in sources:
        if src.kind == "per_stack_dr":
            dr = src.value * stacks
            if dr >= _ABSURD_DR:
                result.flags.append(
                    f"{src.affix_name}: per-stack DR total {dr:.0%} at "
                    f"{stacks:g} stacks exceeds the {_ABSURD_DR:.0%} sanity "
                    f"bound — NOT clamped; >=100% is live game behavior "
                    f"(Glynn's-immortality meta) [flagged]"
                )
            taken *= 1 - dr
            result.dr_sources.append((src.affix_name, dr))
        elif src.kind == "flat_dr":
            taken *= 1 - src.value
            result.dr_sources.append((src.affix_name, src.value))
        elif src.kind == "life_pct":
            life += src.value
    if taken <= 0:
        result.flags.append(
            "combined DR reaches 100% — the live Glynn's-immortality regime "
            "[web: post-3.0.2 meta]; reported raw [flagged]"
        )
        taken = 1e-9
    result.ehp_multiplier = (1 + life) / taken
    result.assumptions.append(
        f"buffer_depth={stacks:g} consumable stacks [data: 'Direct damage "
        f"consumes a stack']; converters read CURRENT stacks, so this EHP is "
        f"the full-buffer CEILING — it decays as hits land (ehp_curve); "
        f"refresh rate is an engine question (unmodeled v1)"
    )
    return result


# ---------------------------------------------------------------------------
# Selig resource-shield archetype (issue #42; Phil's live build is the anchor)

# Barbarian base Fury [game-known; web-corroborated]. Other classes flagged.
_BASE_RESOURCE = {"Barbarian": 100.0}


def is_resource_doubler(item_id: str) -> bool:
    """Melted Heart of Selig doubles the primary resource [maxroll-desc:
    'Primary Resource is doubled']. Detected by desc, not a hardcoded id
    (PR #51 review — the seeding-lint forbids id literals in logic)."""
    if not item_id or item_id.startswith("_aspect:"):
        return False
    from kb import maxroll_catalog as mc

    desc = strip_markup((mc.affixes().get(item_id) or {}).get("desc"))
    return "Primary Resource is doubled" in (desc or "")


def resource_pool(
    class_name: str,
    max_bonuses: float = 0.0,
    *,
    selig: bool = False,
) -> tuple[float | None, list[str]]:
    """Primary-resource pool: base [game-known] + flat Resource_Max bonuses
    [data: affix values] x2 if Melted Heart is worn [maxroll-desc:
    'Primary Resource is doubled']. None when the class base is unknown."""
    notes = []
    base = _BASE_RESOURCE.get(class_name)
    if base is None:
        return None, [f"{class_name}: base resource unknown — pool underivable"]
    pool = base + max_bonuses
    notes.append(f"pool = base {base:g} [game-known] + {max_bonuses:g} [data]")
    if selig:
        pool *= 2.0
        notes.append("x2 Melted Heart ('Primary Resource is doubled') [maxroll-desc]")
    return pool, notes


def selig_shield_ehp(
    pool: float,
    base_life: float = 1.0,
    *,
    reduction_scenarios: tuple[float, ...] = (0.5, 0.75, 0.9),
) -> dict[str, float | str]:
    """Selig EHP in LIFE-POOL units: life drops to 25% [maxroll-desc:
    'Maximum Life reduced by 75%']; damage hits the resource first at a
    'drastically reduced' rate — the REDUCTION RATIO IS UNRESOLVED
    (web sources mix eras; KNOWN_GAPS), so EHP is reported per scenario:
    absorb_raw = pool_fraction / (1 - r). pool is expressed as a fraction
    of base life by the caller (pool-to-life valuation needs absolute
    numbers — unmodeled v1; report shape only)."""
    out: dict[str, float | str] = {
        "life_after_selig": 0.25 * base_life,
        "note": "reduction ratio UNRESOLVED [flagged]; scenarios only",
    }
    for r in reduction_scenarios:
        out[f"raw_absorbed_per_pool_point_at_r{int(r*100)}"] = 1.0 / (1.0 - r)
    return out
