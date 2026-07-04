# Barbarian — nucleus candidates (structural scorer v1)

**Strongest claim available: structure-says.** Nothing here is a build
recommendation; magnitudes are unscored, engines unmodeled, conditions
unevaluated. See assumptions on each candidate and the checklist at the
bottom — playtest answers gate any promotion to a build claim
(docs/PROCESS.md claims discipline).

**Class gates:** tempers are gated at the RECIPE layer
(kb/graph/tempers.py — primary source: manual items' fUsableByClass
[data]; Maxroll as fallback/cross-check): allowed tempers carry their
granting manual in provenance;
excluded/no-recipe tempers appear under 'Recipe-gated out', never
scored. no_recipe ≠ unobtainable (coverage caveats in KNOWN_GAPS).
Non-temper components still ride the affix-layer gate only.

Scorer report: 34 families considered, 2331 affixes scanned, 2 complete nuclei. Token votes: {'Spiritborn_Gorilla_Passive': {'Resolve': 4}, 'Overpower_Power': {'Overpower': 1}}

## 1. Overpower — structural score 42

Stack owner: `Overpower_Power` (family provenance `[keyword-tag+maxstacks-owner+name-vote]`)

**Cap raisers** (2):
- `Talisman_SealAffix_Set_Generic_05_MaxOverpower` → MaxStacks(nParam->Overpower_Power), roll `ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO]`
- `legendary_necro_109` → desc:Maximum overpower while Fortified, roll `Floor((1+(CurrentLegendaryRank()-1)*1))` — `[maxroll-desc:max-raiser]`

**Damage payoffs** (13):
- `INHERENT_OverpowerDamage` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `0.65` — `[bucket:op+name-inferred]`
- `OverpowerDamage` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(41 + (1.5 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
- `OverpowerDamage_Double_UNIQUE` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(81 + (3 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
- `OverpowerDamage_Jewelry` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(152 + (0.5 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
- `OverpowerDamage_Weapon_2HBludgeon` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(41 + (1.5 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
- `S04_OverpowerDamage` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive` — `[bucket:op+name-inferred]`
- `Tempered_Generic_Overpower_DamagePerStack_Tier1` → Overpower_Damage_Bonus_Per_Stack [per-stack], bucket `damage_additive`, roll `RandomFloat(0.7,1.5)/100` — `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_Overpower_DamagePerStack_Tier2` → Overpower_Damage_Bonus_Per_Stack [per-stack], bucket `damage_additive`, roll `RandomFloat(1.5,3.0)/100` — `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_Overpower_DamagePerStack_Tier3` → Overpower_Damage_Bonus_Per_Stack [per-stack], bucket `damage_additive`, roll `RandomFloat(3.0,4.5)/100` — `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]`
- `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` → UBERUNIQUE_Ahavarion_CritDamage_VulnDamage_OverpowerDamage_Combined, bucket `damage_additive`, roll `0.7975` — `[bucket:Phil-reported:2026-06-11]`
- `UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `2.25` — `[bucket:op+name-inferred]`
- `UNIQUE_OverpowerDamage_Druid_Tag_Bear` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive` — `[bucket:op+name-inferred]`
- `UNIQUE_OverpowerDamage_Generic_All` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(85+(3*FloatRandomRangeWithInterval(9,1,10)))/100` — `[bucket:op+name-inferred]`

**Support** (2):
- `OverpowerChance` → Overpower_Chance_Bonus, bucket `non_damage`, roll `(6.5 + (0.5 * RandomInt(1, 15))) /  100` — `[name:token+chance]`
- `zzQA_CrushingBlow` → Overpower_Chance_Bonus, bucket `non_damage`, roll `.2` — `[name:token+chance]`

**Engine candidates** (annotation only, not scored): 15
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `S05_BSK_Barbarian_003` grants `S05_BSK_Barbarian_003` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_001_x2` grants `legendary_barb_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_014_x2` grants `legendary_barb_014_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_113` grants `legendary_barb_113` — `[data:Keyword-tag+grants-power]`
- `legendary_burningUser_001_x2` grants `legendary_burningUser_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_fireUser_001_x2` grants `legendary_fireUser_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123` grants `legendary_generic_123` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123_x2` grants `legendary_generic_123_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_necro_109` grants `legendary_necro_109` — `[data:Keyword-tag+grants-power]`
- `legendary_paladin_004` grants `legendary_paladin_004` — `[data:Keyword-tag+grants-power]`

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## 2. Resolve — structural score 24

Stack owner: `Spiritborn_Gorilla_Passive` (family provenance `[maxstacks-owner+name-vote]`)

**Cap raisers** (5):
- `Talisman_SealAffix_Set_Barbarian_03_MaxResolve` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(FloatRandomRangeWithInterval(1, 2, 3)` `[source-truncated]` — `[data:nParam->Power-SNO]`
- `Tempered_Generic_ResolveStacks_Tier1` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier2` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(1, 2) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier3` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(2, 3) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier3[data:manual-fUsableByClass]]`
- `legendary_paladin_031` → desc:Maximum resolve, roll `2.0` — `[maxroll-desc:max-raiser]`

**Damage payoffs** (3):
- `Tempered_Generic_DamageWhenSpendingResolve_Tier1` → Paladin_Juggernaut_Damage_When_Spending_Resolve, bucket `damage_additive`, roll `RandomInt(17,22)/100` — `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_DamageWhenSpendingResolve_Tier2` → Paladin_Juggernaut_Damage_When_Spending_Resolve, bucket `damage_additive`, roll `RandomInt(22,40)/100` — `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_DamageWhenSpendingResolve_Tier3` → Paladin_Juggernaut_Damage_When_Spending_Resolve, bucket `damage_additive`, roll `RandomInt(40,60)/100` — `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]`

**Recipe-gated out** (listed, never scored — item-layer class gate or no known recipe, [maxroll]): 3
- `Tempered_Offensive_Damage_After_Resolve_Paladin_Tier1` (damage_payoff) — `[bucket:data-attributes:within-op0+naming-convention; recipe-gate:no_recipe]`
- `Tempered_Offensive_Damage_After_Resolve_Paladin_Tier2` (damage_payoff) — `[bucket:data-attributes:within-op0+naming-convention; recipe-gate:no_recipe]`
- `Tempered_Offensive_Damage_After_Resolve_Paladin_Tier3` (damage_payoff) — `[bucket:data-attributes:within-op0+naming-convention; recipe-gate:no_recipe]`

**Engine candidates** (annotation only, not scored): 0 — the engine axis is blind to this family (no Keyword tag); sustain is UNANSWERED

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## In-game verification checklist

Playtest items that gate promotion of any candidate above:

- [ ] Overpower: does Barbarian GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 15 candidate(s) annotated)
- [ ] Overpower: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Overpower: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Generic_05_MaxOverpower` equipped
- [ ] Resolve: does Barbarian GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 0 candidate(s) annotated)
- [ ] Resolve: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Resolve: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Barbarian_03_MaxResolve` equipped

## Scoped surfaces (scope-resolved named-[x] ceilings — NOT build scores, NOT in the ranking above)

Per-skill / skill-tag / damage-type mult surfaces the scorer resolved
from the named-[x], escaped-x and set-tier chains the stack-family
model is blind to (scorer PASS 2.7-2.9). Each is a SEPARATE scope-keyed
nucleus: it carries no cap raiser, so it is never `complete`, never
enters the ranking above, and never folds into any aggregate number.
Its 'structural score' is `(1 + payoff count)` — a COUNT of how many
priced mult surfaces share the scope, a ceiling inventory, NOT a
magnitude and NOT a build score. Conditional / proc / ramp payoffs are
priced at their uptime=1.0 CEILING with the gate tagged verbatim in
detail + provenance (the scorer has no conditional lane — the same
discipline as the main payoffs), never laundered as unconditional;
set-tier payoffs carry their SetItemBonus piece gate, so a capstone is
one payoff, never a free-standing charm.

### `scope:damage_type:fire` — structural score 7

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (6; scoped ceilings, not build scores):
- `Helm_Unique_Barb_101_x1` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(),20, 40, 60))` — `[scope-resolved:damage_type]`
- `Helm_Unique_Barb_101_x2` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.45, 0.60))*100` — `[scope-resolved:damage_type]`
- `S10_Helm_Unique_Barb_101_x1` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(60 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 1"))` — `[scope-resolved:damage_type]`
- `legendary_burningUser_001_x2` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(15 + (CurrentLegendaryRank()-1) * 0.5)` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 5

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Barbarian_03_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Ancient` — structural score 4

Scope: `skill_tag` → `Skill_Ancient` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Barbarian_05_AncientSkillDamage` → scope 'Ancient' -> skill_tag Skill_Ancient, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-2005545408)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Barb05_01` → set-tier 'Ancient' -> skill_tag Skill_Ancient [2pc set gate], bucket `damage_multiplicative`, roll `50%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Barb05_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `Talisman_SetPower_Barb05_03` → set-tier 'Ancient' -> skill_tag Skill_Ancient [5pc set gate], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Barb05_03]; set-tier-gate:5pc[SetItemBonus-109]]`

### `scope:specific_skill:Barbarian_Earthquake` — structural score 3

Scope: `specific_skill` → `Barbarian_Earthquake` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `S05_BSK_Barbarian_003` → escaped-x -> specific_skill Barbarian_Earthquake [ramp ceiling 100%[x], sustained], bucket `damage_multiplicative`, roll `100%[x]` — `[scope-resolved:specific_skill; escaped-x[aspect]; value static_index:0; ramp-ceiling(sustained-uptime=1.0)]`
- `legendary_barb_117` → scope 'Earthquakes' -> specific_skill Barbarian_Earthquake, bucket `damage_multiplicative`, roll `(40+CurrentLegendaryRank()-1)` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Primary_Core` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Core` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Amulet_Unique_Barb_104_x2` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.30, 0.40))*100` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Amulet_Unique_Barb_104_x2` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.30, 0.40))*100` — `[scope-resolved:skill_tag]`

### `scope:damage_type:shadow` — structural score 3

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Barbarian_DustDevils` — structural score 2

Scope: `specific_skill` → `Barbarian_DustDevils` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_barb_006_x2` → scope 'or Dust Devils' -> specific_skill Barbarian_DustDevils, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Barbarian_GroundStomp` — structural score 2

Scope: `specific_skill` → `Barbarian_GroundStomp` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Boots_Unique_Barb_100_x2` → scope 'Ground Stomp's' -> specific_skill Barbarian_GroundStomp, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.2, 0.25))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Barbarian_HammeroftheAncients` — structural score 2

Scope: `specific_skill` → `Barbarian_HammeroftheAncients` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Chest_Unique_Barb_102_x2` → scope 'Hammer of the Ancients' -> specific_skill Barbarian_HammeroftheAncients [per-stack × cap 3 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.225, 0.30))*100) * 3` — `[scope-resolved:specific_skill; stack-pair-ceiling(per-stack=Affix_Value_1*100, cap=3)[data:Chest_Unique_Barb_102_x2 buff tMaxStackCount = Affix.Chest_Unique_Barb_102_x2."Static Value 0" (3); per-stack = attr 1173]]`

### `scope:specific_skill:Barbarian_IronMaelstrom` — structural score 2

Scope: `specific_skill` → `Barbarian_IronMaelstrom` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Amulet_Unique_Barb_101_x2` → scope 'Iron Maelstrom' -> specific_skill Barbarian_IronMaelstrom, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.25, 0.3))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Barbarian_Kick` — structural score 2

Scope: `specific_skill` → `Barbarian_Kick` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_barb_040` → scope 'or Kick' -> specific_skill Barbarian_Kick, bucket `damage_multiplicative`, roll `(3.6+CurrentLegendaryRank()*0.4)` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Barbarian_Rupture` — structural score 2

Scope: `specific_skill` → `Barbarian_Rupture` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Barbarian_04_RuptureDamage` → scope 'Rupture' -> specific_skill Barbarian_Rupture, bucket `damage_multiplicative`, roll `Multiplicative_Power_Damage_Percent_Bonus(215027)*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Barbarian_Upheaval` — structural score 2

Scope: `specific_skill` → `Barbarian_Upheaval` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `2HMace_Unique_Barb_001` → scope 'Upheaval' -> specific_skill Barbarian_Upheaval, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(),15, 0.75, 1.5))*100` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Fire` — structural score 2

Scope: `skill_tag` → `Skill_Fire` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_fireUser_001_x2` → scope 'Fire Skill Casts' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(45 + ((CurrentLegendaryRank()-1) * 2/3))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Brawling` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Brawling` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_barb_020` → scope 'Brawling' -> skill_tag Skill_Primary_Brawling, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:skill_tag:Skill_Primary_Weapon_Mastery` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Weapon_Mastery` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Barbarian_03_WeaponMasteryDamage` → scope 'Weapon Mastery' -> skill_tag Skill_Primary_Weapon_Mastery, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-2052962417)*100` — `[scope-resolved:skill_tag]`

### `scope:specific_skill:X1_Barbarian_WeaponThrow` — structural score 2

Scope: `specific_skill` → `X1_Barbarian_WeaponThrow` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_barb_117_x1` → scope 'Mighty Throw' -> specific_skill X1_Barbarian_WeaponThrow, bucket `damage_multiplicative`, roll `(.25+(CurrentLegendaryRank()-1)*.01)*100` — `[scope-resolved:specific_skill]`

### `scope:damage_type:bleed` — structural score 2

Scope: `damage_type` → `bleed` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Barbarian_04_BleedDamage` → scope 'Bleeding' -> damage_type bleed, bucket `damage_multiplicative`, roll `Multiplicative_DOT_DPS_Bonus_Percent_Per_Damage_Type(0)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:cold` — structural score 2

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:poison` — structural score 2

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
