# Druid — nucleus candidates (structural scorer v1)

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

Scorer report: 31 families considered, 2296 affixes scanned, 2 complete nuclei. Token votes: {'Overpower_Power': {'Overpower': 1}, 'Spiritborn_Gorilla_Passive': {'Resolve': 3}}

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
- `OverpowerDamage_With_Bear` → Overpower_Crit_Damage_Bonus_Percent, bucket `damage_additive`, roll `(41 + (1.5 * RandomInt(1, 15))) /  100` — `[bucket:op+name-inferred]`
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

**Engine candidates** (annotation only, not scored): 14
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Ring_Unique_Druid_03_x2` grants `Ring_Unique_Druid_03_x2` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `S10_Ring_Unique_Druid_003` grants `S10_Ring_Unique_Druid_003` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Ring_Unique_Druid_03_x2` grants `Ring_Unique_Druid_03_x2` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
- `legendary_druid_062_x2` grants `legendary_druid_062_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_druid_066_x2` grants `legendary_druid_066_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123` grants `legendary_generic_123` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123_x2` grants `legendary_generic_123_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_necro_109` grants `legendary_necro_109` — `[data:Keyword-tag+grants-power]`
- `legendary_paladin_004` grants `legendary_paladin_004` — `[data:Keyword-tag+grants-power]`

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## 2. Resolve — structural score 20

Stack owner: `Spiritborn_Gorilla_Passive` (family provenance `[maxstacks-owner+name-vote]`)

**Cap raisers** (4):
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

**Engine candidates** (annotation only, not scored): 2
- `Ring_Unique_Druid_07_x2` grants `Ring_Unique_Druid_07_x2` — `[maxroll-desc:x-mark-per-stack]`
- `Talisman_Charm_Affix_Ring_Unique_Druid_07_x2` grants `Ring_Unique_Druid_07_x2` — `[maxroll-desc:x-mark-per-stack]`

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## In-game verification checklist

Playtest items that gate promotion of any candidate above:

- [ ] Overpower: does Druid GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 14 candidate(s) annotated)
- [ ] Overpower: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Overpower: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Generic_05_MaxOverpower` equipped
- [ ] Resolve: does Druid GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 2 candidate(s) annotated)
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

### `scope:damage_type:poison` — structural score 6

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
- `Ring_Unique_Druid_05_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 0.15, 0.2))*100` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_Ring_Unique_Druid_05_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(20, 0.4, 0.6))*100` — `[scope-resolved:damage_type]`
- `x1_legendary_druid_125` → scope 'Poison' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.40+(CurrentLegendaryRank()-1)*0.02)*100` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Nature_Magic_Earth` — structural score 4

Scope: `skill_tag` → `Skill_Nature_Magic_Earth` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_04_Damage_Category_Earth` → scope 'Earth' -> skill_tag Skill_Nature_Magic_Earth, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1400607680)*100` — `[scope-resolved:skill_tag]`
- `legendary_druid_023` → scope 'Earth' -> skill_tag Skill_Nature_Magic_Earth, bucket `damage_multiplicative`, roll `(50+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_druid_047_x2` → scope 'Earth' -> skill_tag Skill_Nature_Magic_Earth, bucket `damage_multiplicative`, roll `(120+(CurrentLegendaryRank()-1) * 2)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Companion` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Companion` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_117` → scope 'Companion' -> skill_tag Skill_Primary_Companion, bucket `damage_multiplicative`, roll `(15+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Druid_05_Damage_Category_Companion` → scope 'Companion' -> skill_tag Skill_Primary_Companion, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-861819035)*100` — `[scope-resolved:skill_tag]`
- `legendary_druid_075_x2` → scope 'Companion' -> skill_tag Skill_Primary_Companion, bucket `damage_multiplicative`, roll `(0.1+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Wolf` — structural score 4

Scope: `skill_tag` → `Skill_Wolf` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_02_Damage_Category_Werewolf` → scope 'Werewolf' -> skill_tag Skill_Wolf, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-465845674)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Druid04_01` → set-tier 'Your Werewolf' -> skill_tag Skill_Wolf [2pc set gate] [gated on 'target: Marked'; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `50%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Druid04_01]; set-tier-gate:2pc[SetItemBonus-109]; conditional('target: Marked')-priced-at-ceiling]`
- `legendary_druid_002` → scope 'Werewolf' -> skill_tag Skill_Wolf, bucket `damage_multiplicative`, roll `(20+CurrentLegendaryRank()-1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:fire` — structural score 4

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:lightning` — structural score 4

Scope: `damage_type` → `lightning` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Pants_Unique_Druid_001` → scope 'Lightning' -> damage_type lightning, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 80, 100))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Druid_03_Damage_Lightning` → scope 'Lightning' -> damage_type lightning, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(2)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:shadow` — structural score 4

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Druid_Ravens` — structural score 3

Scope: `specific_skill` → `Druid_Ravens` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Pants_Unique_Druid_002` → scope 'Ravens' -> specific_skill Druid_Ravens, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.8, 1))*100` — `[scope-resolved:specific_skill]`
- `S10_Pants_Unique_Druid_002` → scope 'Ravens' -> specific_skill Druid_Ravens, bucket `damage_multiplicative`, roll `(1 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 2"))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Druid_Shred_NEW` — structural score 3

Scope: `specific_skill` → `Druid_Shred_NEW` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `1HAxe_Unique_Druid_100` → scope 'Shred' -> specific_skill Druid_Shred_NEW, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 45, 60))` — `[scope-resolved:specific_skill]`
- `Legendary_Druid_119` → scope 'Shred' -> specific_skill Druid_Shred_NEW, bucket `damage_multiplicative`, roll `(55+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Bear` — structural score 3

Scope: `skill_tag` → `Skill_Bear` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_01_Damage_Category_Werebear` → scope 'Werebear' -> skill_tag Skill_Bear, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-466611592)*100` — `[scope-resolved:skill_tag]`
- `legendary_druid_038` → scope 'Werebear' -> skill_tag Skill_Bear, bucket `damage_multiplicative`, roll `(40 +(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Human` — structural score 3

Scope: `skill_tag` → `Skill_Human` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Ring_Unique_Druid_02_x2` → scope 'Human' -> skill_tag Skill_Human, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.4, 0.5))*100` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Ring_Unique_Druid_02_x2` → scope 'Human' -> skill_tag Skill_Human, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.4, 0.5))*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Nature_Magic` — structural score 3

Scope: `skill_tag` → `Skill_Nature_Magic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_03_Damage_Category_NatureMagic` → scope 'Nature Magic' -> skill_tag Skill_Nature_Magic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-935663027)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Druid_04_Damage_Category_NatureMagic` → scope 'Nature Magic' -> skill_tag Skill_Nature_Magic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-935663027)*100` — `[scope-resolved:skill_tag]`

### `scope:damage_type:cold` — structural score 3

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:physical` — structural score 3

Scope: `damage_type` → `physical` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_03_Damage_Physical` → scope 'Physical' -> damage_type physical, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(0)*100` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Druid_04_Damage_Physical` → scope 'Physical' -> damage_type physical, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(0)*100` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Druid_Boulder` — structural score 2

Scope: `specific_skill` → `Druid_Boulder` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `S10_Amulet_Unique_Druid_100` → scope 'Boulder's' -> specific_skill Druid_Boulder, bucket `damage_multiplicative`, roll `(0.5 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 2"))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Druid_DancingBolts` — structural score 2

Scope: `specific_skill` → `Druid_DancingBolts` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_115` → scope 'Dancing Bolt' -> specific_skill Druid_DancingBolts, bucket `damage_multiplicative`, roll `(1.0+(CurrentLegendaryRank()-1)*0.03)*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Druid_Earthspike_Instant` — structural score 2

Scope: `specific_skill` → `Druid_Earthspike_Instant` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_druid_047` → scope 'Earth Spike' -> specific_skill Druid_Earthspike_Instant, bucket `damage_multiplicative`, roll `(50+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Druid_Pulverize` — structural score 2

Scope: `specific_skill` → `Druid_Pulverize` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `2HMace_Unique_Druid_100_x2` → scope 'Pulverize' -> specific_skill Druid_Pulverize, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, .5, 0.625))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Druid_Tornado` — structural score 2

Scope: `specific_skill` → `Druid_Tornado` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HMace_Unique_Druid_001` → scope 'Returning Tornadoes' -> specific_skill Druid_Tornado, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.4, 0.5))*100` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Nature_Magic_Storm` — structural score 2

Scope: `skill_tag` → `Skill_Nature_Magic_Storm` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_03_Damage_Category_Storm` → scope 'Storm' -> skill_tag Skill_Nature_Magic_Storm, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1417890049)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:skill_tag:Skill_Versatile` — structural score 2

Scope: `skill_tag` → `Skill_Versatile` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Druid_05_Damage_Category_Versatile` → scope 'Versatile' -> skill_tag Skill_Versatile, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1455363277)*100` — `[scope-resolved:skill_tag]`

### `scope:damage_type:holy` — structural score 2

Scope: `damage_type` → `holy` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
