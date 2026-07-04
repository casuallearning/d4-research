# Paladin — nucleus candidates (structural scorer v1)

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

Scorer report: 31 families considered, 2102 affixes scanned, 2 complete nuclei. Token votes: {'Overpower_Power': {'Overpower': 1}, 'Spiritborn_Gorilla_Passive': {'Resolve': 4}}

## 1. Resolve — structural score 44

Stack owner: `Spiritborn_Gorilla_Passive` (family provenance `[maxstacks-owner+name-vote]`)

**Cap raisers** (10):
- `Talisman_SealAffix_Set_Paladin_01_MaximumResolve` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(FloatRandomRangeWithInterval(1, 2, 3)` `[source-truncated]` — `[data:nParam->Power-SNO]`
- `Talisman_SetPower_Pala01_02` → desc:Maximum resolve, roll `2.0` — `[maxroll-desc:max-raiser]`
- `Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier1` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Paladin_Defensive_Resolve_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier2` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Paladin_Defensive_Resolve_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier3` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Paladin_Defensive_Resolve_Tier3[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier1` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier2` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(1, 2) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier3` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(2, 3) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier3[data:manual-fUsableByClass]]`
- `UNIQUE_Special_Skill_Paladin_Resolve_MaxStacks` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `5+1*FloatRandomRangeWithInterval(4,1,5)` — `[data:nParam->Power-SNO]`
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

## 2. Overpower — structural score 39

Stack owner: `Overpower_Power` (family provenance `[keyword-tag+maxstacks-owner+name-vote]`)

**Cap raisers** (2):
- `Talisman_SealAffix_Set_Generic_05_MaxOverpower` → MaxStacks(nParam->Overpower_Power), roll `ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO]`
- `legendary_necro_109` → desc:Maximum overpower while Fortified, roll `Floor((1+(CurrentLegendaryRank()-1)*1))` — `[maxroll-desc:max-raiser]`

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

**Engine candidates** (annotation only, not scored): 9
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123` grants `legendary_generic_123` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123_x2` grants `legendary_generic_123_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_necro_109` grants `legendary_necro_109` — `[data:Keyword-tag+grants-power]`
- `legendary_paladin_004` grants `legendary_paladin_004` — `[data:Keyword-tag+grants-power]`

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## In-game verification checklist

Playtest items that gate promotion of any candidate above:

- [ ] Resolve: does Paladin GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 0 candidate(s) annotated)
- [ ] Resolve: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Resolve: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Paladin_01_MaximumResolve` equipped
- [ ] Overpower: does Paladin GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 9 candidate(s) annotated)
- [ ] Overpower: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Overpower: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Generic_05_MaxOverpower` equipped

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

### `scope:skill_tag:Skill_Zealot` — structural score 7

Scope: `skill_tag` → `Skill_Zealot` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (6; scoped ceilings, not build scores):
- `2HSword_Unique_Paladin_001` → scope 'Zealot' -> skill_tag Skill_Zealot [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(3, 12, 15))) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:2HSword_Unique_Paladin_001 buff tMaxStackCount = Affix.2HSword_Unique_Paladin_001."Static Value 2" (10); per-stack = attr 1173]]`
- `Talisman_SealAffix_Set_Paladin_02_ZealotSkillDamage` → scope 'Zealot' -> skill_tag Skill_Zealot, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-394636083)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Pala02_03` → set-tier 'Zealot' -> skill_tag Skill_Zealot [5pc set gate], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Pala02_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `legendary_paladin_003` → scope 'Zealot' -> skill_tag Skill_Zealot [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((4 + (CurrentLegendaryRank()-1) * 0.25)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_paladin_003 buff tMaxStackCount = Affix.legendary_paladin_003."Static Value 0" (10); per-stack = attr 1173]]`
- `legendary_paladin_041` → scope 'Zealot' -> skill_tag Skill_Zealot, bucket `damage_multiplicative`, roll `(0.8 + 0.01 * (CurrentLegendaryRank() - 1))` — `[scope-resolved:skill_tag]`
- `legendary_paladin_084` → scope 'Zealot' -> skill_tag Skill_Zealot, bucket `damage_multiplicative`, roll `(.125 + (CurrentLegendaryRank()-1) * 0.01)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Juggernaut` — structural score 6

Scope: `skill_tag` → `Skill_Juggernaut` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `Chest_Unique_Paladin_001` → scope 'Juggernaut' -> skill_tag Skill_Juggernaut, bucket `damage_multiplicative`, roll `((S14_Mythic_UniquePotency > 0)?(0.06*(1+S14_Mythic_UniquePotency)):FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, .04, 0.06))*100` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Chest_Unique_Paladin_001` → scope 'Juggernaut' -> skill_tag Skill_Juggernaut, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(20, .06, 0.12))*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Paladin_01_JuggernautSkillDamage` → scope 'Juggernaut' -> skill_tag Skill_Juggernaut, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1936853670)*100` — `[scope-resolved:skill_tag]`
- `legendary_paladin_011` → scope 'Juggernaut' -> skill_tag Skill_Juggernaut, bucket `damage_multiplicative`, roll `(100 + (CurrentLegendaryRank()-1) * 2)` — `[scope-resolved:skill_tag]`
- `legendary_paladin_075` → scope 'Juggernaut' -> skill_tag Skill_Juggernaut, bucket `damage_multiplicative`, roll `(55 + (CurrentLegendaryRank() - 1))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Disciple` — structural score 5

Scope: `skill_tag` → `Skill_Disciple` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Paladin_04_DiscipleSkillDamage` → scope 'Disciple' -> skill_tag Skill_Disciple, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-387701)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Pala04_03` → set-tier 'Disciple' -> skill_tag Skill_Disciple [5pc set gate], bucket `damage_multiplicative`, roll `500%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Pala04_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `legendary_paladin_012` → scope 'Disciple' -> skill_tag Skill_Disciple, bucket `damage_multiplicative`, roll `(40 + (CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`
- `legendary_paladin_044` → scope 'Disciple' -> skill_tag Skill_Disciple, bucket `damage_multiplicative`, roll `(0.1 + 0.01 * (CurrentLegendaryRank() - 1))*100` — `[scope-resolved:skill_tag]`

### `scope:specific_skill:Keyword_Judgement` — structural score 4

Scope: `specific_skill` → `Keyword_Judgement` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Ring_Unique_Paladin_002` → scope 'Judgement' -> specific_skill Keyword_Judgement, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 1, 1.5))*100` — `[scope-resolved:specific_skill]`
- `Talisman_Charm_Affix_Ring_Unique_Paladin_002` → scope 'Judgement' -> specific_skill Keyword_Judgement, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(20, 1.5, 2.5))*100` — `[scope-resolved:specific_skill]`
- `legendary_paladin_061` → scope 'Judgement' -> specific_skill Keyword_Judgement, bucket `damage_multiplicative`, roll `(60 + (CurrentLegendaryRank() - 1) * 2)` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Divine` — structural score 4

Scope: `skill_tag` → `Skill_Divine` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Paladin_03_JudicatorSkillDamage` → scope 'Judicator' -> skill_tag Skill_Divine, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1250119683)*100` — `[scope-resolved:skill_tag]`
- `legendary_paladin_001` → scope 'Judicator' -> skill_tag Skill_Divine, bucket `damage_multiplicative`, roll `(30+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_paladin_049` → scope 'Judicator' -> skill_tag Skill_Divine, bucket `damage_multiplicative`, roll `(45 + (CurrentLegendaryRank() - 1))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:fire` — structural score 4

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `legendary_paladin_082` → scope 'Holy and Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `(.4 + (CurrentLegendaryRank()-1) * 0.01)*100` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Paladin_BlessedShield` — structural score 3

Scope: `specific_skill` → `Paladin_BlessedShield` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `1HFlail_Unique_Paladin_001` → scope 'Blessed Shield' -> specific_skill Paladin_BlessedShield, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 20, 25))` — `[scope-resolved:specific_skill]`
- `1HShield_Unique_Paladin_003` → scope 'Blessed Shield' -> specific_skill Paladin_BlessedShield, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10,  0.77, 0.99))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Paladin_SpearOfTheHeavens` — structural score 3

Scope: `specific_skill` → `Paladin_SpearOfTheHeavens` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `1HShield_Unique_Paladin_005` → scope 'Spear of the Heavens' -> specific_skill Paladin_SpearOfTheHeavens, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(),10, 80.0, 100.0))` — `[scope-resolved:specific_skill]`
- `Talisman_Charm_Affix_1HShield_Unique_Paladin_005` → scope 'Spear of the Heavens' -> specific_skill Paladin_SpearOfTheHeavens, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(),20, 60.0, 100.0))` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Primary_Core` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Core` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Ring_Unique_Paladin_001` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 5, 15))` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Ring_Unique_Paladin_001` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(20, 40, 60))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Paladin_04_UltimateSkillDamage` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1856650534)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:damage_type:holy` — structural score 3

Scope: `damage_type` → `holy` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Paladin_03_HolyDamage` → scope 'Holy' -> damage_type holy, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(6)*100` — `[scope-resolved:damage_type]`
- `legendary_paladin_082` → scope 'Holy and Fire' -> damage_type holy, bucket `damage_multiplicative`, roll `(.4 + (CurrentLegendaryRank()-1) * 0.01)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:shadow` — structural score 3

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Paladin_Advance_lunge` — structural score 2

Scope: `specific_skill` → `Paladin_Advance_lunge` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Boots_Unique_Paladin_001` → scope 'Advance' -> specific_skill Paladin_Advance_lunge, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.6, 0.8))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Paladin_BlessedHammer` — structural score 2

Scope: `specific_skill` → `Paladin_BlessedHammer` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HMace_Unique_Paladin_001` → scope 'Blessed Hammer' -> specific_skill Paladin_BlessedHammer, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.8, 1))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Paladin_ShieldBash` — structural score 2

Scope: `specific_skill` → `Paladin_ShieldBash` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HShield_Unique_Paladin_002` → scope 'Shield Bash' -> specific_skill Paladin_ShieldBash, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10,  0.8, 1))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Paladin_Zeal` — structural score 2

Scope: `specific_skill` → `Paladin_Zeal` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `2HSword_Unique_Paladin_002` → scope 'Zeal' -> specific_skill Paladin_Zeal, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.5, 0.6))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:S12_Wanderer_Paladin_FallingStar` — structural score 2

Scope: `specific_skill` → `S12_Wanderer_Paladin_FallingStar` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HFlail_Unique_Paladin_002` → scope 'Falling Star' -> specific_skill S12_Wanderer_Paladin_FallingStar, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 50, 100))` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Primary_Justice` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Justice` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_paladin_007` → scope 'Justice' -> skill_tag Skill_Primary_Justice, bucket `damage_multiplicative`, roll `(60 + (CurrentLegendaryRank()-1) * 1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:cold` — structural score 2

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:lightning` — structural score 2

Scope: `damage_type` → `lightning` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Gloves_Unique_Paladin_001` → scope 'Lightning's' -> damage_type lightning, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(25, 100, 125))` — `[scope-resolved:damage_type]`

### `scope:damage_type:physical` — structural score 2

Scope: `damage_type` → `physical` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Paladin_02_PhysicalDamage` → scope 'Physical' -> damage_type physical, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(0)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:poison` — structural score 2

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
