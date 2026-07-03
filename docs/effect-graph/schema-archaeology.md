# d4data schema archaeology

Groundwork for the effect graph (epic #8, story #9): how the datamined files encode
powers, affixes, values, conditions, and cross-references — mapped well enough to write
the Barbarian v0 parser.

**Provenance legend** — every claim below is tagged:
- `[verified]` — read directly from the file by hand during this session
- `[agent-read]` — reported by an exploration agent from the real files; spot-checked shape, not every value
- `[inferred]` — interpretation/guess; needs verification before a parser relies on it

Source: `vendor/d4data/` (local clone of DiabloTools/d4data, gitignored, 591MB).
Counts as of 2026-06-10: 9,764 Power files, 6,127 Affix files `[verified]`.

---

## Headline finding: Banished Lord per-stack (KNOWN_GAPS Phase 7.6 LIVE flag)

The charm-form affix in d4data (`Affix/Talisman_Charm_Affix_Amulet_Unique_Generic_101.aff.json`,
snoID 2586416) `[verified]`:

```
Affix_Value_1 | eAttr 1170 | FloatRandomRangeWithIntervalUniqueAffixPityBonus(6, 6, 12)
```

Maxroll's catalog carries the same affix as `FloatRandomRangeWithInterval(6,6,12)` — it
**flattens the function name**, silently dropping the `UniqueAffixPityBonus` variant
`[verified both sides]`. The amulet (non-charm) form differs: `...PityBonus(3, 10, 12)`
`[verified]`.

What this settles and doesn't:
- The charm form is a **roll range with ceiling 12** — the "charm-form should be
  fixed 6" hypothesis in KNOWN_GAPS Phase 7.6 is unsupported by the primary source.
  `_fn_float_range` returning 12 at max roll is correct *for a max roll*. (Distribution
  within [6,12] is open — if the first arg is an interval step, rolls might be {6,12}
  only; ceiling unaffected.)
- Maxroll also loses the **charm/amulet form distinction**: both affixes share
  `snoPassivePower` → `Amulet_Unique_Generic_101`, and Maxroll's (6,6,12) row carries
  that power name even though d4data's amulet-named affix rolls (3,10,12). Cross-check
  passes (parser plan step 6) must key on affix snoID, not power name, or this surfaces
  as a false disagreement.
- The remaining 2× risk is real but different: Phil's actual charm rolled somewhere in
  [6, 12]. Sims must use the **rolled value from the planner/in-game tooltip**, not the
  formula ceiling. Action: read the tooltip once, store as the build's ground truth.
- Exact arg semantics of `(a, lo, hi)` (is `a` a step/interval? a base?) and the pity
  mechanic are still `[inferred]` — see open questions.

This is also the first concrete proof of the epic's thesis: Maxroll's dump loses
information that the primary source carries.

---

## Layer 1 — Powers (`json/base/meta/Power/*.pow.json`)

`[agent-read, Whirlwind + HotA + Rend + Fireball samples; Whirlwind shape verified]`

| What | Where |
|---|---|
| Damage payloads | `arPayloads[i].tDamage.tHitpointScalar.value` — formula string |
| Payload id | `arPayloads[i].dwPayloadId` (unique within power; not array index) |
| Local formulas | `ptScriptFormulas[N].tFormula.value` — referenced as `SF_N` |
| Level tables | `Table(34, sLevel)` → `GameBalance/PowerFormulaTables.gam.json`, entries with `szName` + `flValue[151]` (per-level values; all 39 entries are length 151) |
| Damage type | root `eDamageType` (0=Phys, 1=Fire, …); per-payload override `eForcedDamageType` (−1 = inherit) |
| Upgrade variants | `Mod.UpgradeN` ternaries inside formula strings (`Mod.Upgrade1 ? SF_35 : 0`) |
| DoTs | `arBuffs[i].bDealsDOT`, per-tick = `tDOT.tDamage.tHitpointScalar.value`, duration `tDuration.value` |
| Resource | `arResourceCosts[i].eType` + `tMinRequired` / `tChannellingCost` formulas |
| Weapon scaling | `bUsesWeaponExpertise` bool |
| Tags | `tPrimaryTag` / `arSkillTags[].gbidSkillTag.name` (`Skill_Channeled`, `Search_ResourceFury`, …) |
| Cross-power refs | `PowerTag.Barbarian_Whirlwind."Script Formula 27"` — passives reference the active's formulas |
| Linked passive | `arLinkedPassivePowers[].name` |

Example (Whirlwind payload 0) `[agent-read]`: `SF_4` → `SF_0 / SF_3`, where
`SF_0 = 1.65 * Table(34,sLevel)` and `SF_3` normalizes by attack speed. Matches the
Phase 7.14 finding (implied scalar ≈ 7.08 from payload sums) in shape.

Caution flags: the class enum order is now **derived empirically** `[verified]` from
`fAllowedForPlayerClass` across ~3,600 class-named affixes (≥95% consensus per class):
0=Sorcerer, 1=Druid, **2=Barbarian**, 3=Rogue, 4=Necromancer, 5=Spiritborn, 6=Paladin,
7=Warlock — see `kb/graph/d4data.py:CLASS_INDEX` (test-guarded). Whirlwind's
`eClassBaseDamageScalar: 2` therefore reads Barbarian, not Necromancer, assuming the
scalar field shares the order `[inferred]`. `bOverkillStacked` (true on Whirlwind) is
`[inferred]` as Overpower-related; unconfirmed.

## Layer 2 — Affixes (`json/base/meta/Affix/*.aff.json`) + value formulas

`[agent-read; Banished Lord + temper files verified]`

The node anatomy the graph needs, all in `AffixDefinition`:

- **Which attribute**: `ptItemAffixAttributes[].tAttribute.eAttribute` (+ resolved
  `__eAttribute_name__`), optional `nParam` parametrization (e.g. MaxStacks of *what*).
  Note: `szAttributeFormula` and `gbidFormula` also nest *inside* `tAttribute`.
- **Value**: either inline `tAttribute.szAttributeFormula.value` (uniques/charms) **or**
  `tAttribute.gbidFormula.name` → lookup in `GameBalance/AttributeFormulas.gam.json`,
  where each entry has `arRanges[]` segmented by `nItemPowerRangeStart` with
  `tFormula.value` + `tValueRange` (item-power breakpoints change the roll range)
  `[agent-read]`. Caution: gbid-driven affixes carry inline `"0"` as a placeholder —
  "inline present" must mean non-trivial, not non-null.
- **Restrictions**: `fAllowedForPlayerClass` (8-slot bool array), `arAllowedItemLabels`
  (item-type ids, mapping table not yet found), `dwAllowedQualityLevels` bitmask.
- **Kind**: use `bIsTemperedAffix` — review sampling (600 affixes) showed `eAffixType`
  does NOT encode tempered-ness (218/225 tempered files are type 2, not −1). The
  eAffixType value meanings remain `[inferred]`; don't key parser logic on it.
- **Conditions**: `arEnableCondition[]` → Condition SNOs (see Layer 4).
- **Attached power**: `snoPassivePower` → the `.pow` file implementing a unique's mechanic.

Verified temper example `[agent-read, central to Phil's build]`:
`Tempered_Generic_Overpower_DamagePerStack_Tier1/2/3.aff.json` →
attribute `Overpower_Damage_Bonus_Per_Stack`, formulas `RandomInt(2,4)/100`,
`RandomInt(4,7)/100`, `RandomInt(7,10)/100` — flat rolls, no item-power scaling.

Not found yet: any affix matching "Tidal" `[agent-read]` — Maxroll's display name almost
certainly differs from the internal name. A `Talisman_SealAffix_Set_Generic_05_MaxOverpower`
affix (attribute `MaxStacks`, nParam-parametrized, condition-gated on set equipped) shows
what cap-raisers look like structurally. Finding the actual Tidal entry is a story-#9 task
(grep by mechanic, not by name).

## Layer 3 — Talisman sets & paragon

- Sescheron's Fury tier data (2/3/5-charm bonuses, 5-charm Colossal 600%×) was confirmed
  by the agent **from the Maxroll catalog, not d4data** — treat as `[maxroll]`-grounded;
  the d4data-side encoding (`Talisman_SetPower_Barb01_*` affixes + set conditions) still
  needs the primary-source pass. Replace-vs-stack tier semantics remain `[inferred]`.
- ParagonNode (`*.pgn.json`): `ptAttributes[]` + `gbidFormula` budget refs;
  `ptBonusAttributeIndices` marks glyph-radius-eligible attributes `[agent-read]`.
  Board positions are implicit: flattened 21×21 array, `(idx % w, idx // w)` `[inferred]`.
- ParagonGlyph (`*.gph.json`): `arAffixes[]` (≤3) → ParagonGlyphAffix files. **No radius
  field on the glyph itself** (review checked all 161 gph files: zero hits).
- ParagonGlyphAffix (`*.gaf.json`): `base` + `perLevel` scaling (e.g.
  `MultDmgPercentAll_Legendary`: 0.005 + 0.001/level — matches the Phase 7.13 0.5%+0.1%
  finding `[agent-read]`), stat-conversion entries mapping source attribute → destination
  attribute for Seething/Dominate-style scaling. Radius candidate `unk_12a5abd` lives
  HERE, with value distribution {1: 151 files, 500: 115, 100: 48} `[verified by review]` —
  the 1s weaken the "it's a radius" hypothesis `[inferred]`; Phase 7.13 radius math is
  gated on decoding this.

## Layer 4 — Connective tissue (what makes it a graph)

`[agent-read; recipes spot-checked]`

| Mechanism | Recipe |
|---|---|
| GBID → name | `json/GBID.json[group][raw_id]` → name list (group 56 = skill tags, 18 = affix families, 45 = designer variables) |
| SNO → name | `json/base/CoreTOC.dat.json[group][sno]` (43MB); group → type via `json/snoFileInfo.json` (29=Power, 104=Affix) |
| Reverse edges | `json/incomingSnoReferences.json[sno]` / `outgoing...` — "what references Power X" in one lookup |
| Conditions | `meta/Condition/*.cnd.json`: logic trees. `GameVariableValueSubcondition` → threshold in `nValue` (829 files), **`AttributeSubcondition` → threshold in `flValue`** (260 files) — the Talisman set-equipped conditions are the latter (e.g. `X2_Talisman_Set_Generic_05_Equipped`: `eAttribute` 827 `Set_Item_Count`, `flValue` 2). Operator in `eComparisonOp` (5 = greater-than `[inferred]`), variables via GBID group 45 |
| Power tweaks | `meta/PowerModifier/*.pmd.json`: sparse field overrides; no power→modifiers index exists — discovery via incomingSnoReferences |
| Attributes | `vendor/d4data/attributes.json`: 1,389 named attributes with `eAttrib` id, datatype, combine-operator |

**Known hole**: human-readable tooltip strings are NOT in d4data (agents checked
english_dict, dict.json, definitions.json — those are dictionaries/typedefs, not
localization). Node labels can come from internal names + Maxroll `uiStrings` as the
display layer. `[agent-read]`

## Formula DSL inventory (to be supported by the evaluator)

Seen so far: `SF_N` refs · `Table(id, sLevel)` · `IPower()` · `ROUND()` ·
`RandomInt(lo, hi)` · `FloatRandomRangeWithInterval(a, lo, hi)` ·
`FloatRandomRangeWithIntervalUniqueAffixPityBonus(a, lo, hi)` · `GetTotalAffixBonus()` ·
`CurrentLegendaryRank()` · `CurrentWorldTier` · `Mod.UpgradeN` ternaries ·
`PowerTag.<Power>."Script Formula N"` cross-refs. Every file also carries a `compiled`
bytecode blob — ignorable while the string form is present.

## Parser plan for graph v0 (story #9)

1. **Resolve layer first**: load GBID.json, CoreTOC, snoFileInfo, attributes.json into
   lookup maps. Cheap, validates the linking recipes.
2. **Affix pass** (Barb-allowed + generic): emit nodes with attribute id, value source
   (inline formula or AttributeFormulas range set), restrictions, conditions, kind.
   Count + report unparsed formulas (no-silent-caps).
3. **Power pass** (Barb skills): payload formulas resolved against ptScriptFormulas +
   PowerFormulaTables; tags, resource, damage types.
4. **Talisman/paragon pass**: charms, set powers (d4data side this time), glyph affixes.
5. **Edges**: affix→attribute, affix→condition, affix→power (snoPassivePower),
   power→buff, plus incomingSnoReferences for anything unique mechanics touch.
6. **Cross-check gate**: graph values vs Maxroll catalog for the same entities;
   disagreements (like the PityBonus flattening) become KB facts.

## Open questions

| # | Question | Blocks |
|---|---|---|
| 1 | `FloatRandomRangeWithInterval*` arg semantics (`a` = step? base?) and the PityBonus mechanic | exact roll distributions (not ceilings) |
| 2 | Payload stacking model — which `dwPayloadId`s fire together (Phase 7.14 picked [0,1,3,5,6] for WW empirically) | per-skill scalar derivation from primary data |
| 3 | ~~Class array order~~ derived + test-guarded (see Layer 1); does `eClassBaseDamageScalar` share it? | cross-class scaling correctness |
| 4 | Glyph radius: is `unk_12a5abd` the radius? units? | Phase 7.13 radius math |
| 5 | `arAllowedItemLabels` id → item-type name table | item-slot restrictions in validator |
| 6 | ~~Internal name for Maxroll's "Tidal"~~ structurally forced (PR #33 review): of all 18 MaxStacks affixes, `Talisman_SealAffix_Set_Generic_05_MaxOverpower` is the only one a Barb can wear — Tidal = Generic_05 | (closed) |
| 7 | `GetTotalAffixBonus()` runtime semantics | greater-affix/masterwork interaction |
| 8 | Table id → tier mapping (which table is which DmgTier) | power scalar audit |
