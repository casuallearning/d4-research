"""Buff uptime model — weighted-average for time-windowed multipliers, with a
100%-uptime override for buffs the build's CDR/proc engine sustains.

Per Phase 8 critic: naive weighted average over-discounts buffs like WotB
that have effective 100% uptime via Tibault's Will / Unbroken Bond / WW-tick
proc engines. We need a list of "sustained" buffs that snap to 1.0 regardless
of the user's worst-case estimate.
"""

from __future__ import annotations

from ..build import Build

# Buffs the standard archetype builds sustain at ~100% uptime in practice.
# Override per-build via Scenario.uptime_overrides.
SUSTAINED_BUFFS_BY_ARCHETYPE: dict[str, set[str]] = {
    "Barbarian": {
        # Berserking via WW tick proc engine, WotB via Tibault's / Unbroken Bond,
        # Colossal Fury via 100+ Fury sustain on WW
        "berserking",
        "wrath_of_the_berserker",
        "wotb",
        "colossal",
        "colossal_fury",
        "fortify",
    },
    "Sorcerer": {
        "ice_armor",
        "flame_shield",
    },
    "Necromancer": {
        "blood_orb",
        "essence_swell",
    },
    "Druid": {
        "earthen_bulwark",
    },
    "Rogue": {
        "shadow_step",
        "concealment",
    },
    "Spiritborn": {
        "resolve",
    },
    "Paladin": {
        "fortify",
        "rally",
    },
    "Warlock": {
        "soulgaze",
    },
}


def effective_uptime(buff_name: str, scenario_uptime: float, build: Build) -> float:
    """Resolve the effective uptime for a buff.

    - If `scenario_uptime` is explicitly 0, respect that (caller said the buff
      isn't running).
    - If the buff is in the build's archetype-sustained set, snap to 1.0.
    - Otherwise return the scenario's value (which may be < 1.0).
    """
    if scenario_uptime == 0:
        return 0.0
    sustained = SUSTAINED_BUFFS_BY_ARCHETYPE.get(build.class_, set())
    normalized = buff_name.lower().replace(" ", "_").replace("-", "_")
    if normalized in sustained:
        return 1.0
    return scenario_uptime


def weighted_multiplier(buffs: dict[str, float], build: Build, baseline_buff_pct: float = 30.0) -> float:
    """Return a weighted-average multiplier given {buff_name: uptime} dict.

    Each buff contributes `1 + baseline_buff_pct/100` while up, `1` while down.
    Weighted by effective uptime. Multiplied across all buffs.

    `baseline_buff_pct` is a generic per-buff bonus assumption (most active
    buffs grant 20-50% damage); for higher-fidelity, callers should supply
    per-buff percentages once we have that data.
    """
    if not buffs:
        return 1.0
    total = 1.0
    for buff_name, raw_uptime in buffs.items():
        u = effective_uptime(buff_name, raw_uptime, build)
        contribution = u * (1 + baseline_buff_pct / 100) + (1 - u) * 1.0
        total *= contribution
    return total
