"""Effect-graph node types (v0: affix nodes).

Values are kept as formula STRINGS plus the catalog's own roll bounds —
evaluation is a later layer. v0's job is faithful extraction with explicit
issue reporting (no-silent-caps).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ValueRange:
    """One item-power-segmented range from AttributeFormulas.gam.json."""

    item_power_start: int
    formula: str
    lo: float | None
    hi: float | None


@dataclass(frozen=True)
class ValueSpec:
    """Where an affix attribute's value comes from.

    kind names the AUTHORITATIVE source: 'gbid' (named entry in
    AttributeFormulas, item-power-segmented live roll) wins whenever it
    resolves — when both exist, the inline string is a flat designer default
    (e.g. CoreStat_StrengthPercent: inline .02 vs an IP-scaled gbid roll) and
    is retained in inline_formula for cross-checks. 'inline' (uniques/charms)
    is authoritative only when no gbid resolves. 'none' = no non-trivial
    source (counted upstream). gbid-driven affixes carry a placeholder inline
    "0" — inline means non-trivial, not non-null (schema-archaeology Layer 2).
    """

    kind: str
    inline_formula: str | None = None
    gbid: str | None = None
    ranges: tuple[ValueRange, ...] = ()


@dataclass(frozen=True)
class AffixAttribute:
    attr_id: int
    attr_name: str | None
    n_param: int
    value: ValueSpec


@dataclass
class AffixNode:
    sno_id: int
    name: str  # filename stem, the stable internal name
    attributes: list[AffixAttribute]
    classes: tuple[str, ...]  # allowed classes; empty = unrestricted
    item_labels: tuple[int, ...]
    is_tempered: bool
    affix_type_raw: int | None
    magic_type_raw: int | None
    conditions: tuple[str, ...]  # enable-condition names
    passive_power: str | None
    family: str | None
    item_power_min: int | None
    item_power_max: int | None
    static_values: tuple[float, ...] = ()  # arStaticValues — consumed by the
    # attached power as Affix.X."Static Value N" (e.g. Sescheron tier 3:
    # (50, 50, 600) = +50 Max Fury, +50% Size, 600% Colossal damage)
    tags: tuple[str, ...] = ()  # arAffixSkillTags names (Keyword_Overpower, …)
    issues: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class PayloadSpec:
    """One damage payload of a power. dwPayloadId is NOT the array index."""

    payload_id: int
    damage_formula: str | None  # raw string, e.g. "SF_4" — resolve via expand_sf
    forced_damage_type: int  # -1 = inherit the power's eDamageType
    buff_ids_applied: tuple[int, ...]


@dataclass(frozen=True)
class BuffSpec:
    dw_id: int  # the join key: PayloadSpec.buff_ids_applied references THIS
    buff_id_raw: int  # dwBuffId — not unique per file, NOT a join key
    deals_dot: bool
    dot_formula: str | None
    duration_formula: str | None


@dataclass(frozen=True)
class ResourceCost:
    type_raw: int  # eType; 1 = Fury (only value observed on Barb powers)
    min_required: str | None
    channel_cost: str | None


@dataclass
class PowerNode:
    sno_id: int
    name: str  # filename stem
    primary_tag: str | None
    tags: tuple[str, ...]
    damage_type: int | None  # eDamageType enum, raw
    uses_weapon_expertise: bool
    overkill_stacked: bool
    class_scalar_raw: int | None  # eClassBaseDamageScalar (order [inferred])
    payloads: list[PayloadSpec]
    script_formulas: dict[int, str]  # SF_N -> formula string (positional)
    buffs: list[BuffSpec]
    resource_costs: list[ResourceCost]
    linked_passives: tuple[str, ...]
    # clear-time / uptime axis raw fields (loop 2 #16 slice 2) — RAW strings/enum,
    # never evaluated here (the powers pass stays extraction-only; evaluation lives
    # in power_shape.py). Defaulted so the pre-existing keyword constructors (and
    # the payload_eval / stackpair test fixtures) that don't set them keep working.
    cooldown_formula: str | None = None  # tCooldownTime raw [data]; the granting-power
    # cooldown that turns a proc's buff duration into burst(window, cooldown)
    targeting_type: int | None = None  # ePowerTargetingType enum raw [data] — a
    # targeting MECHANISM (actor / self / ground / cone), a partial aoe signal only
    attack_radius_formula: str | None = None  # tAttackRadius raw [data]; the declared
    # search/area radius (often a Mod-flag formula, so not always evaluable)
    issues: list[str] = field(default_factory=list)


@dataclass
class AffixPassReport:
    """No-silent-caps accounting for one parse run."""

    total_files: int = 0
    parsed: int = 0
    parse_errors: int = 0
    filtered_out_by_class: int = 0
    issue_counts: dict[str, int] = field(default_factory=dict)

    def count_issue(self, key: str) -> None:
        self.issue_counts[key] = self.issue_counts.get(key, 0) + 1

    def summary(self) -> str:
        lines = [
            f"files: {self.total_files}, parsed: {self.parsed}, "
            f"parse errors: {self.parse_errors}, "
            f"filtered (class): {self.filtered_out_by_class}"
        ]
        for key, n in sorted(self.issue_counts.items(), key=lambda kv: -kv[1]):
            lines.append(f"  issue {key}: {n}")
        return "\n".join(lines)
