"""Section-level read/write API for build dicts.

Operates on whole build SECTIONS (items, paragon, skills, etc.) rather than
the atomic actions in modify.py. Useful for:

- Real-build overrides: extract from planner → set_section(build, "items", real_items)
- Variant testing: swap just the paragon while keeping items constant
- Section reuse: apply one paragon spec across different gear loadouts

Pure functions: never mutate the input. Always return new dicts.
"""

from __future__ import annotations

import copy
from typing import Any, Callable


class SectionError(Exception):
    """Raised when a section name is unknown or a section operation fails."""


# Each section maps a name → the build dict key (or None for sentinel sections
# like 'op_stacks' that aren't in the dict directly).
_SECTION_KEYS = {
    "class": "class",
    "items": "items",
    "skills": "skills",
    "skill_bar": "skills",  # alias for clarity — same field
    "paragon_boards": "paragon_boards",
    "glyphs": "glyphs",
    "talisman_charms": "talisman_charms",
    "technique": "technique",
    "profile_skill_tree": "profile_skill_tree_data",
    "profile_paragon": "profile_paragon_data",
}


def supported_sections() -> list[str]:
    """List of section names callers can use."""
    return sorted(_SECTION_KEYS.keys())


def get_section(build: dict, name: str) -> Any:
    """Return a deep copy of the named section. Raises on unknown name."""
    key = _SECTION_KEYS.get(name)
    if key is None:
        raise SectionError(f"unknown section {name!r}. Valid: {supported_sections()}")
    return copy.deepcopy(build.get(key))


def set_section(build: dict, name: str, value: Any) -> dict:
    """Return a new build dict with the named section replaced.

    Validation: type-checks against expected shape per section. List sections
    must receive a list, dict sections a dict, scalar sections a scalar.
    """
    key = _SECTION_KEYS.get(name)
    if key is None:
        raise SectionError(f"unknown section {name!r}. Valid: {supported_sections()}")

    out = copy.deepcopy(build)

    expected_type = _expected_type_for(name)
    if expected_type is not None and value is not None and not isinstance(value, expected_type):
        raise SectionError(
            f"section {name!r} expects {expected_type.__name__}, "
            f"got {type(value).__name__}"
        )

    out[key] = copy.deepcopy(value) if value is not None else _empty_for(name)
    return out


def update_section(build: dict, name: str, updater: Callable[[Any], Any]) -> dict:
    """Apply a callable that takes the current section value and returns a new one."""
    current = get_section(build, name)
    return set_section(build, name, updater(current))


def _expected_type_for(name: str):
    """Return the Python type the section's value should be."""
    if name in ("items", "skills", "skill_bar", "paragon_boards", "talisman_charms"):
        return list
    if name in ("glyphs", "profile_skill_tree"):
        return dict
    if name == "profile_paragon":
        return list
    if name in ("class", "technique"):
        return str
    return None


def _empty_for(name: str):
    """Return the empty/default value for a section when None is passed."""
    if name in ("items", "skills", "skill_bar", "paragon_boards", "talisman_charms", "profile_paragon"):
        return []
    if name in ("glyphs", "profile_skill_tree"):
        return {}
    if name in ("class", "technique"):
        return ""
    return None


# --- Item-level section helpers (items list is the most-edited section) ---


def find_item(build: dict, slot: str) -> dict | None:
    """Return the item dict at the given slot, or None if not found.

    Returns a DEEP COPY — caller can safely mutate without affecting build.
    Use replace_item_at_slot to write back.
    """
    for it in build.get("items") or []:
        if it.get("slot") == slot:
            return copy.deepcopy(it)
    return None


def replace_item_at_slot(build: dict, slot: str, new_item: dict) -> dict:
    """Replace the item at `slot` with `new_item`. Adds it if slot doesn't exist."""
    out = copy.deepcopy(build)
    items = out.setdefault("items", [])
    for i, it in enumerate(items):
        if it.get("slot") == slot:
            items[i] = copy.deepcopy(new_item)
            return out
    items.append(copy.deepcopy(new_item))
    return out


def remove_item_at_slot(build: dict, slot: str) -> dict:
    """Remove the item at `slot`. Raises if not found."""
    out = copy.deepcopy(build)
    items = out.get("items") or []
    for i, it in enumerate(items):
        if it.get("slot") == slot:
            del items[i]
            out["items"] = items
            return out
    raise SectionError(f"slot {slot!r} not found in build")
