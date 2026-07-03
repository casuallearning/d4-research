"""Engine model v0: stack generation and sustain from primary data.

The Banished-Lord cliff rule (a ceiling without an engine is not a build)
finally gets numbers. Primary-source findings this module rests on
(probed 2026-06-11, all [data]):

- Banished Lord (both forms): arStaticValues = [275, 4] — spend 275 primary
  resource, gain 4 stacks. The granting power reads them as
  Affix."Static Value 0"/"Static Value 1".
- Overpower_Power (the stack owner): buff duration = SF_1 = 4 (seconds);
  base cap = 4 (SF_3 = SF_4 + SF_5 where SF_4=4, SF_5=MaxStacks# — primary-
  source confirmation of KG-7.7's base-4 + cap-raisers model);
  SF_0 = .15 + Overpower_Damage_Bonus_Per_Stack — the BASE per-stack damage
  is 15% plus the temper attribute (revises KG-7.5's '400%/stack Phil-vibe').

Sustain model v0 (assumptions recorded on every result):
  trigger_interval = threshold / spend_rate
  sustained = min(cap, stacks_per_trigger × max(1, floor(duration / interval)))
assuming stack grants REFRESH the shared duration window (stacks accumulate
while grant interval < duration) [assumed — matches Phil's observed 12-stack
burst windows; individual-expiry would cap lower]. spend_rate (resource/sec)
is an INPUT — rotation modeling is chassis territory.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field

from .d4data import POWER_DIR
from .evaluate import evaluate_roll
from .powers import expand_sf, parse_power_file

_STATIC_REF = re.compile(r"Affix\.(\w+)\.\"Static Value\s?(\d+)\"")
_BASE_PLUS_MAXSTACKS = re.compile(r"\(?(\d+(?:\.\d+)?)\)?\s*\+\s*\(?MaxStacks#")

# The spend-threshold reading of Static Value 0/1 is calibrated for Banished
# Lord ONLY. Gladiator's Triumph (Gloves_Unique_Rogue_98) carries the exact
# same script-formula shape (statics [1, 4] read as Static Value 0/1), but
# its semantics are 1 OP per first-crit trigger stacking 4 OVER the cap
# [maxroll-desc] — the spend interpretation (threshold=1 resource) would
# yield absurd sustain. Shape alone cannot discriminate; the allowlist is
# the honest boundary (2026-06-11, Rogue ×144.8 bug).
_SPEND_ENGINE_AFFIXES = frozenset(
    {
        "Amulet_Unique_Generic_101",
        "Talisman_Charm_Affix_Amulet_Unique_Generic_101",
    }
)


@dataclass
class EngineProfile:
    affix_name: str
    threshold: float  # resource spent per trigger [data: Static Value 0]
    stacks_per_trigger: float  # [data: Static Value 1]
    provenance: str
    assumptions: list[str] = field(default_factory=list)


@dataclass
class StackSystem:
    owner_power: str
    base_cap: float | None  # [data] when derivable
    stack_duration: float | None  # seconds [data]; None when infinite/underivable
    infinite_duration: bool = False  # bInfinite on THE stack buff [data] —
    # stacks don't time-decay (changes the engine question entirely)
    enforced_max: float | None = None  # the stack buff's tMaxStackCount [data]
    issues: list[str] = field(default_factory=list)


def banished_shape_profile(affix) -> EngineProfile | None:
    """Engine profile for affixes with the calibrated Banished-Lord shape:
    two static values consumed BY THE GRANTING POWER, FROM THIS AFFIX, as
    Static Value 0/1 (threshold, stacks). The affix-name binding matters:
    powers sometimes read a SIBLING affix's statics (PR #29 review found
    legendary_barb_006 profiling via legendary_barb_058_x2's values — false
    provenance). Returns None — with no guess — when the shape doesn't match
    or the affix isn't in the calibrated spend-engine set (the shape is NOT
    unique to spend engines — see _SPEND_ENGINE_AFFIXES)."""
    if affix.name not in _SPEND_ENGINE_AFFIXES:
        return None
    if len(affix.static_values) != 2 or not affix.passive_power:
        return None
    path = POWER_DIR / f"{affix.passive_power}.pow.json"
    if not path.exists():
        return None
    power = parse_power_file(path)
    refs = set()
    for sf in power.script_formulas.values():
        for ref_affix, idx in _STATIC_REF.findall(sf):
            # charm-form affixes share statics with the base form the power
            # names (Talisman_Charm_Affix_X reads as Affix.X)
            if affix.name == ref_affix or affix.name.endswith("_" + ref_affix) or (
                affix.name.startswith("Talisman_Charm_Affix_")
                and affix.name.removeprefix("Talisman_Charm_Affix_") == ref_affix
            ):
                refs.add(int(idx))
    if refs != {0, 1}:
        return None
    threshold, stacks = affix.static_values
    return EngineProfile(
        affix_name=affix.name,
        threshold=float(threshold),
        stacks_per_trigger=float(stacks),
        provenance="data:arStaticValues+power-SF-consumption",
        assumptions=[
            "Static Value 0 = spend threshold, 1 = stacks granted "
            "[KG-7.6 calibrated for the Banished Lord shape]"
        ],
    )


def stack_system(owner_power_name: str) -> StackSystem:
    """Base cap + stack-buff duration/ceiling for a stack-owning power.

    Duration binds to THE stack buff — the one whose tMaxStackCount expands
    past 1 — not max() over all buffs (PR #29 review: side-buff durations gave
    confidently wrong answers for Resolve/Shadowform, whose stack buffs are
    bInfinite = no time decay)."""
    import json as _json

    system = StackSystem(owner_power=owner_power_name, base_cap=None, stack_duration=None)
    path = POWER_DIR / f"{owner_power_name}.pow.json"
    if not path.exists():
        system.issues.append("owner power file missing")
        return system
    power = parse_power_file(path)
    raw = _json.loads(path.read_text())

    for sf in power.script_formulas.values():
        expanded, _ = expand_sf(sf, power.script_formulas)
        m = _BASE_PLUS_MAXSTACKS.search(expanded)
        if m:
            system.base_cap = float(m.group(1))
            break
    if system.base_cap is None:
        system.issues.append("base cap not derivable (no const + MaxStacks shape)")

    def _eval_local(formula: str | None) -> float | None:
        if not formula:
            return None
        expanded, externals = expand_sf(formula, power.script_formulas)
        if externals:
            return None
        result = evaluate_roll(expanded)
        return result.value

    def _is_stacking(buff_raw: dict) -> bool:
        formula = (buff_raw.get("tMaxStackCount") or {}).get("value")
        if not formula:
            return False
        value = _eval_local(formula)
        if value is not None:
            return value > 1
        # cap formulas referencing MaxStacks# attrs don't evaluate locally
        # but are stacking by construction
        expanded, _ = expand_sf(formula, power.script_formulas)
        return "MaxStacks" in expanded

    stack_buffs = [b for b in raw.get("arBuffs") or [] if _is_stacking(b)]

    if not stack_buffs:
        system.issues.append("no stacking buff (tMaxStackCount > 1) found")
        return system
    if len(stack_buffs) > 1:
        system.issues.append(f"multiple stacking buffs ({len(stack_buffs)}); using first")
    buff_raw = stack_buffs[0]
    system.enforced_max = _eval_local((buff_raw.get("tMaxStackCount") or {}).get("value"))
    if buff_raw.get("bInfinite"):
        system.infinite_duration = True  # no time decay [data]
    else:
        system.stack_duration = _eval_local((buff_raw.get("tDuration") or {}).get("value"))
        if system.stack_duration is None:
            system.issues.append("stack buff duration not locally evaluable")
    return system


def sustained_stacks(
    profile: EngineProfile,
    system: StackSystem,
    *,
    spend_rate: float,
    cap: float,
) -> tuple[float, list[str]]:
    """Sustained stack estimate under the refresh assumption.

    spend_rate: primary resource spent per second [INPUT — rotation
    unmodeled]. Returns (stacks, assumptions)."""
    assumptions = list(profile.assumptions)
    assumptions.append(f"spend_rate={spend_rate}/s [given; rotation unmodeled]")
    effective_cap = cap
    if system.enforced_max is not None:
        effective_cap = min(cap, system.enforced_max)
        if system.enforced_max < cap:
            assumptions.append(
                f"cap clamped to the stack buff's enforced ceiling "
                f"{system.enforced_max:g} [data:tMaxStackCount]"
            )
    if spend_rate <= 0:
        return 0.0, assumptions
    if system.infinite_duration:
        assumptions.append(
            "stacks do not time-decay (bInfinite) [data] — any positive "
            "generation eventually reaches the cap"
        )
        return effective_cap, assumptions
    if system.stack_duration is None:
        assumptions.append(
            "stack duration underivable → assume-cap fallback [assumed]"
        )
        return effective_cap, assumptions
    assumptions.append(
        f"stack grants refresh a shared {system.stack_duration:g}s window "
        f"(accumulate while interval < duration) [assumed]; below one window "
        f"the value is a transient peak, not sustained"
    )
    interval = profile.threshold / spend_rate
    windows = max(1.0, math.floor(system.stack_duration / interval))
    raw = profile.stacks_per_trigger * windows
    binding = "cap-bound" if raw >= effective_cap else "engine-bound"
    assumptions.append(
        f"engine raw sustain {raw:g} vs cap {effective_cap:g} → {binding} "
        f"[derived]"
    )
    return min(effective_cap, raw), assumptions
