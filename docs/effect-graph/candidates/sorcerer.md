# Sorcerer — nucleus candidates (structural scorer v1)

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

Scorer report: 32 families considered, 2241 affixes scanned, 2 complete nuclei. Token votes: {'Overpower_Power': {'Overpower': 1}, 'Spiritborn_Gorilla_Passive': {'Resolve': 3}}

## 1. Overpower — structural score 26

Stack owner: `Overpower_Power` (family provenance `[keyword-tag+maxstacks-owner+name-vote]`)

**Cap raisers** (1):
- `Talisman_SealAffix_Set_Generic_05_MaxOverpower` → MaxStacks(nParam->Overpower_Power), roll `ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO]`

**Damage payoffs** (12):
- `INHERENT_OverpowerDamage` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `0.65` — `[bucket:op+name-inferred]`
- `OverpowerDamage` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(41 + (1.5 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
- `OverpowerDamage_Double_UNIQUE` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(81 + (3 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
- `OverpowerDamage_Jewelry` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(152 + (0.5 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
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

**Engine candidates** (annotation only, not scored): 12
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Helm_Unique_Sorc_100` grants `Helm_Unique_Sorc_100` — `[data:Keyword-tag+grants-power]`
- `Pants_Unique_Necro_102` grants `Pants_Unique_Necro_102` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
- `legendary_burningUser_001_x2` grants `legendary_burningUser_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_fireUser_001_x2` grants `legendary_fireUser_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123` grants `legendary_generic_123` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123_x2` grants `legendary_generic_123_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_paladin_004` grants `legendary_paladin_004` — `[data:Keyword-tag+grants-power]`

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## 2. Resolve — structural score 16

Stack owner: `Spiritborn_Gorilla_Passive` (family provenance `[maxstacks-owner+name-vote]`)

**Cap raisers** (3):
- `Tempered_Generic_ResolveStacks_Tier1` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier2` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(1, 2) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier3` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(2, 3) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier3[data:manual-fUsableByClass]]`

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

- [ ] Overpower: does Sorcerer GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 12 candidate(s) annotated)
- [ ] Overpower: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Overpower: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Generic_05_MaxOverpower` equipped
- [ ] Resolve: does Sorcerer GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 0 candidate(s) annotated)
- [ ] Resolve: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Resolve: check the cap raise applies (buff bar stack count) with `Tempered_Generic_ResolveStacks_Tier1` equipped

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

### `scope:skill_tag:Skill_Fire` — structural score 9

Scope: `skill_tag` → `Skill_Fire` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (8; scoped ceilings, not build scores):
- `Amulet_Unique_Sorc_103_x2` → scope 'Pyromancy' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithInterval(5, 13.333, 16.666))` — `[scope-resolved:skill_tag]`
- `S05_BSK_Sorcerer_003_x2` → scope 'Pyromancy' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Amulet_Unique_Sorc_103_x2` → scope 'Pyromancy' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithInterval(5, 20, 25))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Sorcerer_01_PyromancyDamage` → scope 'Pyromancy' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-466462940)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Sorc01_03` → set-tier 'Pyromancy' -> skill_tag Skill_Fire [5pc set gate], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Sorc01_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `legendary_fireUser_001_x2` → scope 'Fire Skill Casts' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(45 + ((CurrentLegendaryRank()-1) * 2/3))` — `[scope-resolved:skill_tag]`
- `legendary_sorc_008` → scope 'Pyromancy' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_sorc_008_x2` → scope 'Pyromancy' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(50 + (CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`

### `scope:damage_type:fire` — structural score 8

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (7; scoped ceilings, not build scores):
- `Ring_Unique_Sorc_104_x2` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithInterval(5, 200, 250))` — `[scope-resolved:damage_type]`
- `S05_BSK_Sorcerer_003` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(0.1+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_Ring_Unique_Sorc_104_x2` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithInterval(50, 200, 250))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Sorcerer_01_FireDamage` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(1)*100` — `[scope-resolved:damage_type]`
- `legendary_burningUser_001_x2` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(15 + (CurrentLegendaryRank()-1) * 0.5)` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Lightning` — structural score 7

Scope: `skill_tag` → `Skill_Lightning` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (6; scoped ceilings, not build scores):
- `Ring_Unique_Sorc_102` → scope 'Shock' -> skill_tag Skill_Lightning, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 40, 60))` — `[scope-resolved:skill_tag]`
- `S05_BSK_Sorcerer_002_x2` → scope 'Shock' -> skill_tag Skill_Lightning, bucket `damage_multiplicative`, roll `(30 + (CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Sorcerer_03_ShockSkillDamage` → scope 'Shock' -> skill_tag Skill_Lightning, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(332737186)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Sorc03_01` → set-tier 'Shock' -> skill_tag Skill_Lightning [2pc set gate], bucket `damage_multiplicative`, roll `1%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Sorc03_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `legendary_sorc_117_x2` → scope 'Shock' -> skill_tag Skill_Lightning, bucket `damage_multiplicative`, roll `(2 + (CurrentLegendaryRank()-1) * 0.1)` — `[scope-resolved:skill_tag]`
- `legendary_sorc_121_x2` → scope 'Shock' -> skill_tag Skill_Lightning, bucket `damage_multiplicative`, roll `(120 +(CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:cold` — structural score 4

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Sorcerer_02_ColdDamage` → scope 'Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(3)*100` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Sorcerer_02_FrostSkillDamage` → scope 'Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-466564416)*100` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Cold` — structural score 3

Scope: `skill_tag` → `Skill_Cold` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `S05_BSK_Sorcerer_001_x2` → scope 'Frost' -> skill_tag Skill_Cold, bucket `damage_multiplicative`, roll `(60 + (CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Sorc02_03` → set-tier 'Frost' -> skill_tag Skill_Cold [5pc set gate], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Sorc02_03]; set-tier-gate:5pc[SetItemBonus-109]]`

### `scope:specific_skill:Sorcerer_Meteor` — structural score 3

Scope: `specific_skill` → `Sorcerer_Meteor` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Helm_Unique_Sorc_100` → scope 'Meteor' -> specific_skill Sorcerer_Meteor, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 80, 100))` — `[scope-resolved:specific_skill]`
- `legendary_sorc_116_x2` → scope 'Ice Spikes and Meteorites' -> specific_skill Sorcerer_Meteor, bucket `damage_multiplicative`, roll `(60+ (CurrentLegendaryRank()-1))` — `[scope-resolved:specific_skill]`

### `scope:damage_type:lightning` — structural score 3

Scope: `damage_type` → `lightning` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `S10_Ring_Unique_Sorc_102` → scope 'Lightning' -> damage_type lightning, bucket `damage_multiplicative`, roll `(60 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 5"))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Sorcerer_03_LightningDamage` → scope 'Lightning' -> damage_type lightning, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(2)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:shadow` — structural score 3

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Enchantment` — structural score 2

Scope: `skill_tag` → `Skill_Enchantment` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Sorcerer_05_EnchantmentDamage` → scope 'Enchantment' -> skill_tag Skill_Enchantment, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1152941299)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Conjuration` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Conjuration` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_sorc_039_x2` → scope 'Conjuration' -> skill_tag Skill_Primary_Conjuration, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Core` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Core` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Sorcerer_05_CoreSkillDamage` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1460542966)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Mastery` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Mastery` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_sorc_107_x2` → scope 'Mastery' -> skill_tag Skill_Primary_Mastery, bucket `damage_multiplicative`, roll `(20 + (CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Summoning` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Summoning` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_necro_136` → scope 'Summon' -> skill_tag Skill_Primary_Summoning, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:specific_skill:Sorcerer_BallLightning` — structural score 2

Scope: `specific_skill` → `Sorcerer_BallLightning` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HFocus_Unique_Sorc_100` → scope 'Ball Lightning' -> specific_skill Sorcerer_BallLightning, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 40, 60))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Sorcerer_ChargedBolt` — structural score 2

Scope: `specific_skill` → `Sorcerer_ChargedBolt` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `2HStaff_Unique_Sorc_100` → scope 'Charged Bolts' -> specific_skill Sorcerer_ChargedBolt, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 55, 80))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Sorcerer_Fireball` — structural score 2

Scope: `specific_skill` → `Sorcerer_Fireball` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `2HStaff_Unique_Sorc_002` → scope 'Fireball' -> specific_skill Sorcerer_Fireball, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 90))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Sorcerer_Hydra` — structural score 2

Scope: `specific_skill` → `Sorcerer_Hydra` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_sorc_039` → scope 'Hydra' -> specific_skill Sorcerer_Hydra, bucket `damage_multiplicative`, roll `(0.3+(CurrentLegendaryRank()-1)*0.01)` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Sorcerer_IceShards` — structural score 2

Scope: `specific_skill` → `Sorcerer_IceShards` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Helm_Unique_Sorc_101` → scope 'Ice Shards' -> specific_skill Sorcerer_IceShards, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(),10, 0.30, 0.50))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Sorcerer_IceSpike` — structural score 2

Scope: `specific_skill` → `Sorcerer_IceSpike` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_sorc_116_x2` → scope 'Ice Spikes and Meteorites' -> specific_skill Sorcerer_IceSpike, bucket `damage_multiplicative`, roll `(60+ (CurrentLegendaryRank()-1))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Sorcerer_LightningSpear` — structural score 2

Scope: `specific_skill` → `Sorcerer_LightningSpear` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_sorc_121` → scope 'Lightning Spear' -> specific_skill Sorcerer_LightningSpear, bucket `damage_multiplicative`, roll `(0.2 +(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:specific_skill]`

### `scope:damage_type:poison` — structural score 2

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
