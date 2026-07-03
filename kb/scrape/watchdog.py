"""Schema-shape watchdog for Maxroll scrapers.

When Maxroll restructures their DOM (CSS-modules class hashes change, panel
layout shifts, planner JSON schema bumps), our extractors will silently
return garbage instead of failing loud. This module compares each extraction
result against shape invariants — counts, key presence, sentinel ranges —
and emits structured warnings when something looks wrong.

Use:

    warnings = inspect_planner_extraction(planner_stats)
    warnings += inspect_guide_extraction(planner_links, html_length)
    if warnings:
        # surface to caller (MCP tool response, log, etc.)
        ...

The watchdog never RAISES — it returns a list of warning dicts. Callers
decide whether to treat as soft (log and continue) or hard (refuse to
write artifacts). `kb.scrape.maxroll_guide.ingest_guide` runs in soft
mode and folds the warnings into its return payload.

Each warning dict shape:
    {
        "code": "STABLE_ID_FOR_THIS_CHECK",
        "severity": "low" | "medium" | "high",
        "message": "human-readable description",
        "context": {...arbitrary diagnostic fields...}
    }

When you tighten a threshold or add a check, give it a stable `code` so
downstream filtering / alert-routing stays predictable.
"""

from __future__ import annotations

from dataclasses import asdict, is_dataclass
from typing import Any


# --- Thresholds ---
# These reflect what a healthy endgame Maxroll build looks like. If a real
# build falls below them, the threshold is wrong (loosen it). False positives
# erode trust; false negatives let DOM drift go undetected for weeks.

_MIN_GEAR_SLOTS = 6  # endgame builds typically have 9-12; allow some leeway
_MIN_STATS_KEYS_POPULATED = 3  # at least crit/vuln/something should be > 0
_MIN_HTML_LENGTH = 5000  # guide pages are typically 100KB+; sub-5KB = blank/error
_PLANNER_LINK_REASONABLE_MIN = 1  # zero planner URLs in a build guide = scraper broke


def inspect_planner_extraction(stats: Any) -> list[dict]:
    """Inspect a `PlannerStats` (or dict) for shape anomalies.

    Returns a list of warning dicts. Empty list = clean shape.
    """
    warnings: list[dict] = []
    if stats is None:
        return [_warn(
            "PLANNER_NULL",
            "high",
            "extractor returned None",
            {},
        )]

    data = _to_dict(stats)

    # Item count check
    items = data.get("items") or []
    if len(items) < _MIN_GEAR_SLOTS:
        warnings.append(_warn(
            "PLANNER_GEAR_COUNT_LOW",
            "high",
            f"only {len(items)} gear slots extracted (expected ≥ {_MIN_GEAR_SLOTS})",
            {"slot_count": len(items)},
        ))

    # Stats panel — at least N keys should be non-zero
    populated = sum(1 for k, v in data.items()
                    if k.endswith("_pct") and isinstance(v, (int, float)) and v > 0)
    if populated < _MIN_STATS_KEYS_POPULATED:
        warnings.append(_warn(
            "PLANNER_STATS_PANEL_EMPTY",
            "high",
            f"only {populated} stats fields populated (expected ≥ {_MIN_STATS_KEYS_POPULATED}) — Maxroll stats DOM may have changed",
            {"populated_count": populated},
        ))

    # Weapon damage check — required for damage simulation
    weapon = data.get("base_weapon_damage") or 0
    if weapon == 0 and items:
        warnings.append(_warn(
            "PLANNER_WEAPON_DAMAGE_MISSING",
            "medium",
            "items extracted but base_weapon_damage is 0 — weapon stat parser may be broken",
            {"weapon_damage": weapon, "item_count": len(items)},
        ))

    # Sanity range checks — values WAY outside expected ranges suggest parse bug
    cd = data.get("crit_damage_pct") or 0
    if cd > 5000:  # no real build has 5000% CSD
        warnings.append(_warn(
            "PLANNER_STAT_OUT_OF_RANGE",
            "medium",
            f"crit_damage_pct = {cd} is implausibly high (>5000%); parser may be confusing units",
            {"crit_damage_pct": cd},
        ))

    return warnings


def inspect_guide_extraction(planner_links: list, html: str | None = None) -> list[dict]:
    """Inspect a guide-page extraction (planner-URL list + raw HTML)."""
    warnings: list[dict] = []

    if html is not None and len(html) < _MIN_HTML_LENGTH:
        warnings.append(_warn(
            "GUIDE_HTML_TRUNCATED",
            "high",
            f"guide HTML is {len(html)} bytes (expected ≥ {_MIN_HTML_LENGTH}) — page fetch may have been blocked or returned an error page",
            {"html_length": len(html)},
        ))

    if len(planner_links) < _PLANNER_LINK_REASONABLE_MIN:
        warnings.append(_warn(
            "GUIDE_NO_PLANNER_URLS",
            "high",
            "no planner URLs found in guide page — Maxroll guide template may have changed (was: lazy-loaded `a[href*=\"/d4/planner/\"]`)",
            {"planner_count": len(planner_links)},
        ))

    return warnings


# --- helpers ---


def _to_dict(obj: Any) -> dict:
    if isinstance(obj, dict):
        return obj
    if is_dataclass(obj):
        return asdict(obj)
    # Fall back to instance __dict__ for plain objects
    if hasattr(obj, "__dict__"):
        return dict(obj.__dict__)
    return {}


def _warn(code: str, severity: str, message: str, context: dict) -> dict:
    return {
        "code": code,
        "severity": severity,
        "message": message,
        "context": context,
    }
