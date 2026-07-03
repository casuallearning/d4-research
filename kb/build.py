"""Build dataclass + JSON schema for proposed loadouts.

The validator and (eventually) the simulator both consume `Build` objects.
JSON shape mirrors how the assistant would naturally describe a build:

  {
    "class": "Barbarian",
    "items": [
      {
        "slot": "Helm",
        "item_id": "Helm_Unique_Barb_101",   # d4data file basename
        "affixes": ["AffixID1", "AffixID2"],
        "tempers": ["TemperID1", "TemperID2"],
        "gems": ["Royal_Emerald"]
      },
      ...
    ],
    "skills": ["Whirlwind", "Wrath of the Berserker", ...],
    "paragon_boards": ["Paragon_Barb_00", ...],
    "glyphs": {"Paragon_Barb_00": "GlyphID"}
  }
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ItemSpec:
    slot: str               # e.g. "Helm", "Ring", "Weapon_Main", "Weapon_Off"
    item_id: str            # d4data file basename
    # Affixes accept two shapes (same pattern as `tempers`):
    #   - list[str]   — bare affix IDs
    #   - list[dict]  — {affix_id, values, greater?, upgrade?}
    # Use `iter_affixes()` to walk in a uniform shape with rolled values.
    affixes: list = field(default_factory=list)
    # Tempers accept two shapes:
    #   - list[str]   — bare affix IDs (user-supplied, no rolled values)
    #   - list[dict]  — {affix_id, values, greater?, upgrade?} (planner JSON)
    # Use `iter_tempers()` to walk in a uniform shape.
    tempers: list = field(default_factory=list)
    gems: list[str] = field(default_factory=list)
    # Phase 7 additions: scaling context for the formula evaluator.
    item_power: int = 925           # endgame max ilvl by default
    legendary_rank: int = 16        # max legendary affix rank
    masterwork_rank: int = 12       # max MW rank
    aspect_id: str | None = None    # optional: explicit aspect attached to this slot

    @classmethod
    def from_dict(cls, d: dict) -> "ItemSpec":
        return cls(
            slot=d["slot"],
            item_id=d["item_id"],
            affixes=list(d.get("affixes") or []),
            tempers=list(d.get("tempers") or []),
            gems=list(d.get("gems") or []),
            item_power=int(d.get("item_power", 925)),
            legendary_rank=int(d.get("legendary_rank", 16)),
            masterwork_rank=int(d.get("masterwork_rank", 12)),
            aspect_id=d.get("aspect_id"),
        )

    def iter_affixes(self):
        """Yield (affix_id, rolled_value, is_greater) for each affix.

        rolled_value is None for bare-string affixes (caller falls back to
        formula eval). is_greater is True when the planner JSON marks the
        affix as a greater-affix variant (1.25× value range per LoH 1.2.0).
        """
        for a in self.affixes:
            if isinstance(a, str):
                yield a, None, False
            elif isinstance(a, dict) and a.get("affix_id"):
                vals = a.get("values") or []
                v = vals[0] if vals else None
                yield a["affix_id"], v, bool(a.get("greater"))

    def iter_tempers(self):
        """Yield (affix_id, rolled_value) for each temper.

        rolled_value is None when the temper was supplied as a bare string
        (no value info). The aggregator should fall back to formula eval in
        that case (or skip when the formula isn't catalogued — e.g.
        TemperedAffix_* aren't in attributeFormulas).
        """
        for t in self.tempers:
            if isinstance(t, str):
                yield t, None
            elif isinstance(t, dict) and t.get("affix_id"):
                vals = t.get("values") or []
                yield t["affix_id"], (vals[0] if vals else None)


@dataclass
class Build:
    class_: str
    items: list[ItemSpec] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    paragon_boards: list[str] = field(default_factory=list)
    glyphs: dict[str, str] = field(default_factory=dict)
    # LoH 3.0+ Talisman slot — list of equipped charm IDs (e.g.
    # `Talisman_Charm_Unique_Amulet_Unique_Generic_101` for Banished Lord's).
    # Set bonuses are NOT yet modeled (separate gap); this only feeds direct
    # charm-affix contributions into the aggregator.
    talisman_charms: list[str] = field(default_factory=list)
    # LoH 3.0+ Horadric Seal — the talisman item itself. The seal carries its
    # own affixes (e.g. "+9.5% Strength" on Sturdy Horadric Seal of Abundant Rage)
    # and slots charms into it. Stored as a list of {affix_id, values, greater}
    # entries similar to ItemSpec.affixes.
    talisman_seal: list[dict] = field(default_factory=list)
    # LoH Weapon Expertise / Technique slot — single skill ID like
    # 'Barbarian_WeaponExpertise_2HSword'. The aggregator walks the
    # corresponding `<technique>_Rank10` skill entry to extract the static
    # max-rank multiplicative bonus (e.g. +30%x Bleeding damage for 2HSword).
    technique: str | None = None
    # Raw skillTree.steps[0].data dict from the planner JSON ({node_id: rank}).
    # Detection-only: aggregator surfaces which skills have ranks but does NOT
    # synthesize per-rank damage values without ground truth. KNOWN_GAPS Phase 7.11.
    profile_skill_tree_data: dict = field(default_factory=dict)
    # Raw paragon.steps[0].data — list of board dicts {id, nodes, glyph, glyphLevel, ...}.
    # Detection-only for the same reason — per-node damage values vary.
    profile_paragon_data: list = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict) -> "Build":
        return cls(
            class_=d.get("class") or d.get("class_") or "",
            items=[ItemSpec.from_dict(x) for x in (d.get("items") or [])],
            skills=list(d.get("skills") or []),
            paragon_boards=list(d.get("paragon_boards") or []),
            glyphs=dict(d.get("glyphs") or {}),
            talisman_charms=list(d.get("talisman_charms") or []),
            talisman_seal=list(d.get("talisman_seal") or []),
            technique=d.get("technique"),
            profile_skill_tree_data=dict(d.get("profile_skill_tree_data") or {}),
            profile_paragon_data=list(d.get("profile_paragon_data") or []),
        )

    def to_dict(self) -> dict:
        return {
            "class": self.class_,
            "items": [
                {
                    "slot": it.slot,
                    "item_id": it.item_id,
                    "affixes": it.affixes,
                    "tempers": it.tempers,
                    "gems": it.gems,
                    "item_power": it.item_power,
                    "legendary_rank": it.legendary_rank,
                    "masterwork_rank": it.masterwork_rank,
                    "aspect_id": it.aspect_id,
                }
                for it in self.items
            ],
            "skills": self.skills,
            "paragon_boards": self.paragon_boards,
            "glyphs": self.glyphs,
            "talisman_charms": self.talisman_charms,
            "talisman_seal": self.talisman_seal,
            "technique": self.technique,
            "profile_skill_tree_data": self.profile_skill_tree_data,
            "profile_paragon_data": self.profile_paragon_data,
        }


@dataclass
class ValidationError:
    rule: str               # e.g. "slot_count", "affix_not_allowed_on_slot"
    severity: str           # "error" | "warning"
    message: str
    slot: str | None = None
    item_id: str | None = None
    affix_id: str | None = None

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v is not None}


@dataclass
class ValidationReport:
    valid: bool
    errors: list[ValidationError] = field(default_factory=list)
    warnings: list[ValidationError] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "valid": self.valid,
            "errors": [e.to_dict() for e in self.errors],
            "warnings": [w.to_dict() for w in self.warnings],
        }
