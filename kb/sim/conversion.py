"""Damage-type conversion model.

Per Phase 8 critic: Cremator's was misidentified — it's a Sorc fire-skill
conditional damage bonus, NOT a Barb conversion. The real Barb conversion
case is `legendary_barb_117` (Earthquake → fire). When conversion fires,
multiplicative aspects tagged for the post-conversion damage type activate
and pre-conversion-typed aspects deactivate; this module re-aggregates the
multiplicative bucket with a `damage_type` filter.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..build import Build

# Maxroll damage-type integers (per data sample of payloads[].damage.type):
DAMAGE_TYPES: dict[str, int] = {
    "physical": 0,
    "fire": 1,
    "cold": 2,
    "lightning": 3,
    "poison": 4,
    "shadow": 5,
    "holy": 6,
}

# Known conversion aspects (extend as more surface).
# Each entry: {trigger_keyword: post_conversion_damage_type}
CONVERSION_TRIGGERS: dict[str, str] = {
    "legendary_barb_117": "fire",   # Earthquake → fire (per critic finding)
    "earthquake_fire_aspect": "fire",
    # Add more as identified — Cremator's NOT included (was misidentified as conversion)
}


@dataclass
class ConversionResult:
    triggered: bool
    target_damage_type: str | None
    source_aspects: list[str]
    notes: list[str]


def detect_conversion(build: Build) -> ConversionResult:
    """Walk the build for conversion-trigger aspects/affixes."""
    triggers = []
    target = None
    haystack: list[str] = []
    for it in build.items:
        if it.aspect_id:
            haystack.append(it.aspect_id.lower())
        haystack.extend(a.lower() for a in it.affixes)
        haystack.append(it.item_id.lower())

    notes = []
    for trig_key, dmg_type in CONVERSION_TRIGGERS.items():
        if any(trig_key.lower() in h for h in haystack):
            triggers.append(trig_key)
            target = dmg_type  # last one wins; conversions usually exclusive
            notes.append(f"conversion trigger {trig_key!r} → {dmg_type}")

    return ConversionResult(
        triggered=bool(triggers),
        target_damage_type=target,
        source_aspects=triggers,
        notes=notes,
    )


def filter_aspects_by_damage_type(
    multiplicative_globals_pct: list[float],
    aspect_damage_types: list[str],
    target_damage_type: str | None,
) -> list[float]:
    """Re-filter the multiplicative bucket to only include aspects whose damage
    type matches the (post-conversion) target damage type.

    `aspect_damage_types[i]` is the damage-type tag of `multiplicative_globals_pct[i]`.
    Aspects without a damage-type tag (untagged) always apply.
    """
    if not target_damage_type:
        return multiplicative_globals_pct
    out = []
    for value, aspect_type in zip(multiplicative_globals_pct, aspect_damage_types):
        if not aspect_type or aspect_type == target_damage_type:
            out.append(value)
    return out
