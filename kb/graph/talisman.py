"""Talisman set pass: set tiers + seal gating from primary data.

The real architecture (discovered 2026-06-11, supersedes the schema-archaeology
Layer 3 guess):

- **Set identity** lives in SNO group 109 (SetItemBonus, e.g. `Talisman_Barb_01`
  sno 2292501) — a type NOT included in the current d4data dump. The tier affix
  is referenced BY the SetItemBonus (visible via incomingSnoReferences), and the
  SetItemBonus sno doubles as the `nParam` in Set_Item_Count conditions.
- **Tier bonus values** are primary-sourced: the tier affix's `arStaticValues`,
  consumed by its power as `Affix.X."Static Value N"` (Sescheron tier 3:
  (50, 50, 600) — the Colossal 600% [data], previously Maxroll-only).
- **Seal stat affixes** (`Talisman_SealAffix_Set_*`) gate via
  `X2_Talisman_Set_<class>_NN_Equipped` conditions: `Set_Item_Count [op5 ≥]
  flValue` with nParam = the SetItemBonus sno [data].
- **Tier thresholds** (2/3/5 charms) are now [data] (Pipeline loop #1,
  2026-07-02): the SetItemBonus files (SNO group 109) ARE in the vendor clone —
  sparse-excluded from the working tree, so read via git (kb/graph/setbonus.py).
  `collect_set_tiers` populates `required_count` from `SetBonusTier.nRequired`;
  the 14 Small_* tiers with no group-109 gate keep `required_count=None` +
  `threshold_absent_from_setbonus`. Before this the field was always None and the
  gap read `threshold_not_in_dump` — which let a 5pc capstone (Kwatli's Grace
  Talisman_Spirit_04 _03; Everflame's Overheat) score as a free-standing charm.

Known dump gaps (PR #16 review): 13 seal AFFIXES across 5 generic-set snos lack
group-109 TOC names; 14 Small_* tiers have no incoming SetItemBonus ref at all.
Join seals to sets via condition nParam ONLY — seal filenames lie (review found
Generic_04-named seals split across two different set snos).
"""

from __future__ import annotations

from dataclasses import dataclass

from .affixes import parse_affix_file
from .conditions import load_condition, set_item_thresholds
from .d4data import (
    AFFIX_DIR,
    POWER_DIR,
    attribute_formula_entries,
    incoming_refs,
    sno_name,
    _require,
)
from .model import AffixNode, PowerNode
from .powers import parse_power_file
from .setbonus import required_pieces

SET_ITEM_BONUS_GROUP = 109


@dataclass
class SetTier:
    set_power_name: str  # e.g. Talisman_SetPower_Barb01_03
    set_name: str | None  # SetItemBonus name, e.g. Talisman_Barb_01
    set_sno: int | None  # SetItemBonus sno == condition nParam
    tier_index: int | None  # trailing _NN of the power name (ordering only)
    static_values: tuple[float, ...]  # the tier's bonus numbers [data]
    affix: AffixNode | None
    power: PowerNode | None
    required_count: float | None  # None: threshold lives in un-dumped group 109
    issues: list[str]


def collect_set_tiers(name_filter: str = "Talisman_SetPower_") -> list[SetTier]:
    """Every Talisman set-power tier in d4data, identity-resolved through
    incomingSnoReferences → SetItemBonus (group 109). No-silent-caps."""
    _require()
    formulas = attribute_formula_entries()
    tiers: list[SetTier] = []

    for power_path in sorted(POWER_DIR.glob(f"{name_filter}*.pow.json")):
        name = power_path.name.removesuffix(".pow.json")
        issues: list[str] = []
        power = parse_power_file(power_path)

        affix = None
        set_sno = set_name = None
        affix_path = AFFIX_DIR / f"{name}.aff.json"
        if affix_path.exists():
            affix = parse_affix_file(affix_path, formulas)
            owners = [
                (ref, owner_name)
                for ref in incoming_refs(affix.sno_id)
                if (owner_name := sno_name(SET_ITEM_BONUS_GROUP, ref)) is not None
            ]
            if len(owners) == 1:
                set_sno, set_name = owners[0]
            elif not owners:
                issues.append("no_setitembonus_owner")
            else:
                issues.append(f"multiple_setitembonus_owners:{len(owners)}")
        else:
            issues.append("tier_without_affix_file")

        # Piece-count gate from SetItemBonus group 109 [data] (Pipeline loop #1):
        # the SetPower name is the join key (== snoAffix.name). The 14 Small_*
        # tiers have no group-109 gate → required stays None, counted honestly.
        required = required_pieces(name, affix.sno_id if affix else None)
        if required is None:
            issues.append("threshold_absent_from_setbonus")

        suffix = name.rsplit("_", 1)[-1]
        tiers.append(
            SetTier(
                set_power_name=name,
                set_name=set_name,
                set_sno=set_sno,
                tier_index=int(suffix) if suffix.isdigit() else None,
                static_values=affix.static_values if affix else (),
                affix=affix,
                power=power,
                required_count=float(required) if required is not None else None,
                issues=issues,
            )
        )
    return tiers


@dataclass
class SealAffix:
    affix: AffixNode
    set_sno: int | None  # nParam of the Set_Item_Count gate
    set_name: str | None
    required_count: float | None  # flValue (op 5 reads >=)
    issues: list[str]


def collect_seal_affixes(
    name_filter: str = "Talisman_SealAffix_Set_",
) -> list[SealAffix]:
    """Seal stat affixes with their set gates fully resolved from conditions —
    the path where thresholds ARE primary-sourced."""
    _require()
    formulas = attribute_formula_entries()
    out: list[SealAffix] = []

    for path in sorted(AFFIX_DIR.glob(f"{name_filter}*.aff.json")):
        affix = parse_affix_file(path, formulas)
        issues: list[str] = []
        set_sno = required = None
        if not affix.conditions:
            issues.append("seal_affix_without_condition")
        for cond_name in affix.conditions:
            cond = load_condition(cond_name)
            if cond is None:
                issues.append(f"condition_file_missing:{cond_name}")
                continue
            thresholds = set_item_thresholds(cond)
            if len(thresholds) > 1:
                issues.append(f"multiple_set_item_thresholds:{len(thresholds)}")
            for param, threshold in thresholds:
                set_sno, required = param, threshold
        if affix.conditions and required is None:
            issues.append("no_set_item_threshold")
        out.append(
            SealAffix(
                affix=affix,
                set_sno=set_sno,
                set_name=sno_name(SET_ITEM_BONUS_GROUP, set_sno)
                if set_sno is not None
                else None,
                required_count=required,
                issues=issues,
            )
        )
    return out
