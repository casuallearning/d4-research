"""Bucket spec: attribute → damage-bucket assignment, derived from primary data.

TWO AXES, never conflated (PR #15 review):

1. **Combine rule** — `eAttributeOperator` in vendor/d4data/attributes.json.
   Genuinely [data]: op 0 = contributions sum; op 7 = contributions multiply.
   But the operator says nothing about whether the attribute is part of the
   damage formula — op 7 includes poison-DURATION and cooldown attrs; op 0 is
   70% non-damage (Plus_All_Stats, Resistance, movement).

2. **Damage relevance** — whether the attribute is a damage-chain member.
   NOT shipped in data; classified here by name patterns with provenance
   'name-inferred', plus a small calibrated override map for custom attrs the
   project has ground-truthed. Anything unclassifiable stays unknown and is
   counted — no-silent-caps.

A damage bucket requires BOTH: op 0 + damage-relevant → DAMAGE_ADDITIVE;
op 7 + damage-relevant → DAMAGE_MULTIPLICATIVE. The LoH 3.0 reframe is visible
as op-0/op-7 twins (Vulnerable_Health_Damage_Bonus vs
Multiplicative_Vulnerable_Health_Damage_Bonus).

Template slots (Affix_Value_N / Affix_Flat_Value_N — op 1 in attributes.json)
are formula slots consumed by the attached power's text (%x); they are fenced
out of bucket routing entirely.

Interaction spec (pipeline ORDER): docs/effect-graph/damage-pipeline.md.
"""

from __future__ import annotations

import functools
import json
import re
from dataclasses import dataclass, field

from .d4data import ATTRIBUTES_PATH, _require, data_attributes
from .model import AffixNode

DAMAGE_ADDITIVE = "damage_additive"
DAMAGE_MULTIPLICATIVE = "damage_multiplicative"
NON_DAMAGE = "non_damage"
TEMPLATE_SLOT = "template_slot"
UNKNOWN = "unknown"

_TEMPLATE_PREFIXES = ("Affix_Value_", "Affix_Flat_Value_")

# Damage-relevance name classification [name-inferred].
# DENY runs first: attributes that mention Damage but modify something other
# than the damage chain (durations, costs, defense, meta).
# NOTE (2026-06-13): `CC_` was REMOVED from DENY — it was wrongly rejecting the
# offensive "...Damage..._Vs_CC_*" multipliers (e.g.
# Multiplicative_Damage_Percent_Bonus_Vs_CC_All op-7,
# Damage_Percent_Bonus_Vs_CC_Target op-0) as non-damage, an under-count for
# CC-conditional builds. The genuinely-non-damage CC attrs are still denied:
# CC_Duration_* by `Duration`, and On_*_CC_Proc_Chance carries no Damage/Amplify
# token so it fails ALLOW anyway. `DOT_DPS` was ADDED to ALLOW — DoT DPS bonuses
# (DOT_DPS_Bonus_Percent op-0 additive; Multiplicative_DOT_DPS_Bonus_Percent
# op-7 multiplier) are damage-chain members the bare-token names hid from `Damage`
# (under-count for bleed/DoT set-seal builds). `Reduction` still denies the
# defensive DOT_DPS_Reduction_* variants.
_DENY = re.compile(
    r"Duration|Regen|Cost|Cooldown|Experience|Pet_Health|Resource_On"
    r"|Chill_|Stagger|Variance|Debug_|Movement|Hitpoints|Resistance"
    r"|Armor|Block_|Barrier|Healing|Shrine|Gold|Reduction|Taken|Mitigation"
    r"|Last_Damage|Tracked|Loading_|Queued|Shield"
)
_ALLOW = re.compile(r"Damage|Amplify|DOT_DPS")
_ALLOW_EXACT = frozenset({"Gem_Attributes_Multiplier"})

# Custom attrs absent from attributes.json that the project has ground-truthed.
# Each entry: name -> (bucket, provenance citation).
_CALIBRATED_OVERRIDES: dict[str, tuple[str, str]] = {
    # OP DamagePerStack tempers: modeled additive since Phase 7.8, consistent
    # with Phil's 1.4T anchor (KNOWN_GAPS 7.8/7.17)
    "Overpower_Damage_Bonus_Per_Stack": (DAMAGE_ADDITIVE, "calibrated:KG-7.8"),
    # Ahavarion inherent: undecidable from data (KNOWN_GAPS); Phil reported
    # it additive 2026-06-11 — was already the default, now pinned with
    # testimony provenance instead of naming convention
    "UBERUNIQUE_Ahavarion_CritDamage_VulnDamage_OverpowerDamage_Combined": (
        DAMAGE_ADDITIVE,
        "Phil-reported:2026-06-11",
    ),
}

# Name-prefix routing for custom expansion attrs (negative ids, NOT in
# attributes.json). (prefix, bucket, provenance).
#
# The within-op-0 Bucketed_Multiplicative_* family — Crit_Damage,
# Vulnerable_Health_Damage, Damage_Type, Damage, DoT_Damage — are the engine's
# SUMMED gear-stat buckets. Despite the legacy "Multiplicative" label they are
# Additive Damage[+] in pipeline position: Maxroll's current-patch in-depth
# guide states standard gear/temper crit/vuln/damage-type/all-damage stats sum
# into one additive pool (the patch-1.2.0 additive-bucket change was never
# reverted). All five verified additive 2026-06-13 by affix-writer audit (every
# writer is a standard "+X%" gear/gem/temper affix — S04_*, X2_*_Greater,
# Diamond gems, tempers — never an "x%" aspect/unique/seal) + adversarial
# review. The crit member was the pilot fix (PR #57); this generalizes it.
#
# The GENUINE separate global multipliers are the op-7 Multiplicative_* twins
# in attributes.json (Multiplicative_Crit_Damage_Percent,
# Multiplicative_Vulnerable_Health_Damage_Bonus, Multiplicative_Damage_Type_
# Percent_Bonus, ... — from seals/aspects with an explicit "x%" description),
# which are caught EARLIER via the op-7 path and never reach here. Any
# Multiplicative_*-prefixed custom attr not in attributes.json keeps
# multiplicative position by that op-7 naming convention.
_NAME_PREFIX_BUCKETS: tuple[tuple[str, str, str], ...] = (
    (
        "Bucketed_Multiplicative_",
        DAMAGE_ADDITIVE,
        "web:maxroll-loh-3.0.3:bucketed-family-additive",
    ),
    ("Multiplicative_", DAMAGE_MULTIPLICATIVE, "name-evidence"),
)


def _damage_relevant(name: str) -> bool | None:
    """True/False when the name is decisive, None when we can't tell."""
    if name in _ALLOW_EXACT:
        return True
    if _DENY.search(name):
        return False
    if _ALLOW.search(name):
        return True
    return False  # no damage marker in the name → not a chain member


@dataclass(frozen=True)
class BucketAssignment:
    bucket: str
    combine_op: int | None  # raw eAttributeOperator; None if attr not in data
    provenance: str


@functools.lru_cache(maxsize=1)
def _attributes() -> dict[str, dict]:
    _require()
    return json.loads(ATTRIBUTES_PATH.read_text())


def assign_bucket(attr_name: str | None) -> BucketAssignment:
    """Bucket for one attribute name, with provenance. Combine rule is [data];
    damage relevance is [name-inferred] or [calibrated]."""
    if not attr_name:
        return BucketAssignment(UNKNOWN, None, "unknown")

    if attr_name.startswith(_TEMPLATE_PREFIXES):
        op = (_attributes().get(attr_name) or {}).get("eAttributeOperator")
        return BucketAssignment(TEMPLATE_SLOT, op, "template-slot")

    if attr_name in _CALIBRATED_OVERRIDES:
        bucket, cite = _CALIBRATED_OVERRIDES[attr_name]
        return BucketAssignment(bucket, None, cite)

    entry = _attributes().get(attr_name)
    if entry is not None:
        op = entry.get("eAttributeOperator")
        if op in (0, 7):
            if _damage_relevant(attr_name):
                bucket = DAMAGE_ADDITIVE if op == 0 else DAMAGE_MULTIPLICATIVE
                return BucketAssignment(bucket, op, "op+name-inferred")
            return BucketAssignment(NON_DAMAGE, op, "op+name-inferred")
        if op in (1, 2, 3, 6):
            return BucketAssignment(NON_DAMAGE, op, f"inferred:op{op}")
        return BucketAssignment(UNKNOWN, op, f"unknown-operator:{op}")

    for prefix, bucket, prov in _NAME_PREFIX_BUCKETS:
        if attr_name.startswith(prefix):
            return BucketAssignment(bucket, None, prov)

    # custom expansion attrs: DataAttributes registry (2026-06-11 finding).
    # Its eAttribOperator is the WITHIN-attribute combine rule, NOT pipeline
    # position. The Bucketed_Multiplicative_* family is handled additive by the
    # name-prefix table above (all 5 members verified Additive Damage[+]
    # 2026-06-13 — see that comment). Any other un-prefixed damage attr here
    # defaults to the additive bucket — the position every op-0 conditional-
    # damage family occupies.
    op = data_attributes().get(attr_name)
    if op is not None:
        if _damage_relevant(attr_name):
            return BucketAssignment(
                DAMAGE_ADDITIVE,
                op,
                f"data-attributes:within-op{op}+naming-convention",
            )
        return BucketAssignment(
            NON_DAMAGE, op, f"data-attributes:within-op{op}+name-inferred"
        )

    return BucketAssignment(UNKNOWN, None, "unknown")


@dataclass
class BucketCensus:
    """No-silent-caps accounting for a classification run."""

    total_attributes: int = 0
    by_bucket: dict[str, int] = field(default_factory=dict)
    by_provenance: dict[str, int] = field(default_factory=dict)
    unknown_names: list[str] = field(default_factory=list)

    def summary(self) -> str:
        lines = [f"attributes classified: {self.total_attributes}"]
        for bucket, n in sorted(self.by_bucket.items(), key=lambda kv: -kv[1]):
            lines.append(f"  {bucket}: {n}")
        for prov, n in sorted(self.by_provenance.items(), key=lambda kv: -kv[1]):
            lines.append(f"  [{prov}]: {n}")
        if self.unknown_names:
            lines.append(f"  distinct unknown names: {len(set(self.unknown_names))}")
        return "\n".join(lines)


def classify_affixes(
    nodes: list[AffixNode],
) -> tuple[dict[int, list[BucketAssignment]], BucketCensus]:
    """Bucket assignment for every attribute of every affix node.

    Template slots route through the attached power's text, never through
    operators. UNKNOWN includes unknown-operator cases — every one lands in
    unknown_names.
    """
    census = BucketCensus()
    out: dict[int, list[BucketAssignment]] = {}
    for node in nodes:
        assignments = []
        for attr in node.attributes:
            census.total_attributes += 1
            a = assign_bucket(attr.attr_name)
            if a.bucket == UNKNOWN:
                census.unknown_names.append(attr.attr_name or "<missing>")
            census.by_bucket[a.bucket] = census.by_bucket.get(a.bucket, 0) + 1
            census.by_provenance[a.provenance] = (
                census.by_provenance.get(a.provenance, 0) + 1
            )
            assignments.append(a)
        out[node.sno_id] = assignments
    return out, census
