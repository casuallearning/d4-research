# Spiritborn — nucleus candidates (structural scorer v1)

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

Scorer report: 34 families considered, 2135 affixes scanned, 2 complete nuclei. Token votes: {'Overpower_Power': {'Overpower': 1}, 'Spiritborn_Gorilla_Passive': {'Resolve': 4}, 'Spiritborn_Plains_Passive': {'Ferocity': 1}}

## 1. Resolve — structural score 32

Stack owner: `Spiritborn_Gorilla_Passive` (family provenance `[maxstacks-owner+name-vote]`)

**Cap raisers** (7):
- `Talisman_Charm_Affix_UNIQUE_Special_Skill_Spiritborn_Resolve_MaxStacks` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO]`
- `Talisman_SealAffix_Set_Spiritborn_02_MaxResolve` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(FloatRandomRangeWithInterval(1, 2, 3)` `[source-truncated]` — `[data:nParam->Power-SNO]`
- `Tempered_Generic_ResolveStacks_Tier1` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(1 * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier2` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(1, 2) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_ResolveStacks_Tier3` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(RandomInt(2, 3) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier3[data:manual-fUsableByClass]]`
- `UNIQUE_Special_Skill_Spiritborn_Resolve_MaxStacks` → MaxStacks(nParam->Spiritborn_Gorilla_Passive), roll `ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO]`
- `legendary_paladin_031` → desc:Maximum resolve, roll `2.0` — `[maxroll-desc:max-raiser]`

**Damage payoffs** (3):
- `Tempered_Generic_DamageWhenSpendingResolve_Tier1` → Paladin_Juggernaut_Damage_When_Spending_Resolve, bucket `damage_additive`, roll `RandomInt(17,22)/100` — `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier1[data:manual-fUsableByClass]]`
- `Tempered_Generic_DamageWhenSpendingResolve_Tier2` → Paladin_Juggernaut_Damage_When_Spending_Resolve, bucket `damage_additive`, roll `RandomInt(22,40)/100` — `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier2[data:manual-fUsableByClass]]`
- `Tempered_Generic_DamageWhenSpendingResolve_Tier3` → Paladin_Juggernaut_Damage_When_Spending_Resolve, bucket `damage_additive`, roll `RandomInt(40,60)/100` — `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]`

**Recipe-gated out** (listed, never scored — item-layer class gate or no known recipe, [maxroll]): 6
- `Tempered_Offensive_Damage_After_Resolve_Paladin_Tier1` (damage_payoff) — `[bucket:data-attributes:within-op0+naming-convention; recipe-gate:no_recipe]`
- `Tempered_Offensive_Damage_After_Resolve_Paladin_Tier2` (damage_payoff) — `[bucket:data-attributes:within-op0+naming-convention; recipe-gate:no_recipe]`
- `Tempered_Offensive_Damage_After_Resolve_Paladin_Tier3` (damage_payoff) — `[bucket:data-attributes:within-op0+naming-convention; recipe-gate:no_recipe]`
- `Tempered_Special_Skill_Spiritborn_Resolve_MaxStacks_Tier1` (cap_raiser) — `[data:nParam->Power-SNO; recipe-gate:no_recipe]`
- `Tempered_Special_Skill_Spiritborn_Resolve_MaxStacks_Tier2` (cap_raiser) — `[data:nParam->Power-SNO; recipe-gate:no_recipe]`
- `Tempered_Special_Skill_Spiritborn_Resolve_MaxStacks_Tier3` (cap_raiser) — `[data:nParam->Power-SNO; recipe-gate:no_recipe]`

**Engine candidates** (annotation only, not scored): 0 — the engine axis is blind to this family (no Keyword tag); sustain is UNANSWERED

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## 2. Overpower — structural score 26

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

**Engine candidates** (annotation only, not scored): 10
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
- `legendary_fireUser_001_x2` grants `legendary_fireUser_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123` grants `legendary_generic_123` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123_x2` grants `legendary_generic_123_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_paladin_004` grants `legendary_paladin_004` — `[data:Keyword-tag+grants-power]`
- `legendary_spiritborn_050` grants `legendary_spiritborn_050` — `[data:Keyword-tag+grants-power]`

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## In-game verification checklist

Playtest items that gate promotion of any candidate above:

- [ ] Resolve: does Spiritborn GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 0 candidate(s) annotated)
- [ ] Resolve: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Resolve: check the cap raise applies (buff bar stack count) with `Talisman_Charm_Affix_UNIQUE_Special_Skill_Spiritborn_Resolve_MaxStacks` equipped
- [ ] Overpower: does Spiritborn GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 10 candidate(s) annotated)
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

### `scope:skill_tag:Skill_Spirit_Sky` — structural score 6

Scope: `skill_tag` → `Skill_Spirit_Sky` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Spiritborn_04_EagleDamage` → scope 'Eagle' -> skill_tag Skill_Spirit_Sky, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1691089489)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Spiritborn_05_EagleDamage` → scope 'Eagle' -> skill_tag Skill_Spirit_Sky, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1691089489)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Spirit04_01` → set-tier 'Eagle' -> skill_tag Skill_Spirit_Sky [2pc set gate], bucket `damage_multiplicative`, roll `60%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Spirit04_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `Talisman_SetPower_Spirit04_03` → set-tier 'Your Eagle' -> skill_tag Skill_Spirit_Sky [5pc set gate] [gated on 'moving'; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Spirit04_03]; set-tier-gate:5pc[SetItemBonus-109]; conditional('moving')-priced-at-ceiling]`
- `legendary_spiritborn_024_x1` → scope 'Eagle' -> skill_tag Skill_Spirit_Sky, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Potency` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Potency` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Quarterstaff_Unique_Spiritborn_001` → scope 'Potency' -> skill_tag Skill_Primary_Potency [per-stack × cap 5 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 20, 25))) * 5` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=5)[data:Quarterstaff_Unique_Spiritborn_001 buff tMaxStackCount = Affix.Quarterstaff_Unique_Spiritborn_001."Static Value 1" (5); per-stack = attr 1173]]`
- `S10_Quarterstaff_Unique_Spiritborn_001` → scope 'Potency' -> skill_tag Skill_Primary_Potency [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((25 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 6"))) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:S10_Quarterstaff_Unique_Spiritborn_001 buff tMaxStackCount = Affix.S10_Quarterstaff_Unique_Spiritborn_001."Static Value 1" (10); per-stack = attr 1173]]`
- `Talisman_Charm_Affix_Quarterstaff_Unique_Spiritborn_001` → scope 'Potency' -> skill_tag Skill_Primary_Potency [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 15, 25))) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:Quarterstaff_Unique_Spiritborn_001 buff tMaxStackCount = Affix.Talisman_Charm_Affix_Quarterstaff_Unique_Spiritborn_001."Static Value 1" (10); per-stack = attr 1173]]`

### `scope:skill_tag:Skill_Spirit_Forest` — structural score 4

Scope: `skill_tag` → `Skill_Spirit_Forest` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Spiritborn_02_GorillaDamage` → scope 'Gorilla' -> skill_tag Skill_Spirit_Forest, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(600118123)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Spiritborn_05_GorillaDamage` → scope 'Gorilla' -> skill_tag Skill_Spirit_Forest, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(600118123)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Spirit02_03` → set-tier 'Your Gorilla' -> skill_tag Skill_Spirit_Forest [5pc set gate], bucket `damage_multiplicative`, roll `125%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Spirit02_03]; set-tier-gate:5pc[SetItemBonus-109]]`

### `scope:skill_tag:Skill_Spirit_Plains` — structural score 4

Scope: `skill_tag` → `Skill_Spirit_Plains` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Spiritborn_03_JaguarDamage` → scope 'Jaguar' -> skill_tag Skill_Spirit_Plains, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(987307551)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Spiritborn_05_JaguarDamage` → scope 'Jaguar' -> skill_tag Skill_Spirit_Plains, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(987307551)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Spirit03_03` → set-tier 'Jaguar' -> skill_tag Skill_Spirit_Plains [5pc set gate] [gated on '5 stacks of Prowess'; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `25%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Spirit03_03]; set-tier-gate:5pc[SetItemBonus-109]; conditional('5 stacks of Prowess')-priced-at-ceiling]`

### `scope:skill_tag:Skill_Spirit_Soil` — structural score 4

Scope: `skill_tag` → `Skill_Spirit_Soil` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Spiritborn_01_CentipedeDamage` → scope 'Centipede' -> skill_tag Skill_Spirit_Soil, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(28625647)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Spiritborn_05_CentipedeDamage` → scope 'Centipede' -> skill_tag Skill_Spirit_Soil, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(28625647)*100` — `[scope-resolved:skill_tag]`
- `legendary_spiritborn_018_x1` → scope 'Centipede' -> skill_tag Skill_Spirit_Soil, bucket `damage_multiplicative`, roll `(0.3+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:skill_tag]`

### `scope:damage_type:fire` — structural score 4

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:poison` — structural score 4

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Spiritborn_01_PoisonDamage` → scope 'Poison' -> damage_type poison, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(4)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:shadow` — structural score 4

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Spiritborn_05_UltimateDamage` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1856650534)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:damage_type:cold` — structural score 3

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:lightning` — structural score 3

Scope: `damage_type` → `lightning` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Spiritborn_04_LightningDamage` → scope 'Lightning' -> damage_type lightning, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(2)*100` — `[scope-resolved:damage_type]`

### `scope:specific_skill:S12_Wanderer_Spiritborn_RushingClaw` — structural score 2

Scope: `specific_skill` → `S12_Wanderer_Spiritborn_RushingClaw` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_spiritborn_050` → scope 'Rushing Claw' -> specific_skill S12_Wanderer_Spiritborn_RushingClaw, bucket `damage_multiplicative`, roll `(0.1+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Fire` — structural score 2

Scope: `skill_tag` → `Skill_Fire` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_fireUser_001_x2` → scope 'Fire Skill Casts' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(45 + ((CurrentLegendaryRank()-1) * 2/3))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Incarnate` — structural score 2

Scope: `skill_tag` → `Skill_Incarnate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Spiritborn_05_IncarnateDamage` → scope 'Incarnate' -> skill_tag Skill_Incarnate, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(256351827)*100` — `[scope-resolved:skill_tag]`

### `scope:specific_skill:Spiritborn_Soar_Override` — structural score 2

Scope: `specific_skill` → `Spiritborn_Soar_Override` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Boots_Unique_Spiritborn_008_x1` → scope 'Soar' -> specific_skill Spiritborn_Soar_Override, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 1.25, 1.5))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Spiritborn_Swarm` — structural score 2

Scope: `specific_skill` → `Spiritborn_Swarm` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_spiritborn_016_x1` → scope 'Pestilent Swarms' -> specific_skill Spiritborn_Swarm, bucket `damage_multiplicative`, roll `(30+(CurrentLegendaryRank()-1))` — `[scope-resolved:specific_skill]`

### `scope:damage_type:holy` — structural score 2

Scope: `damage_type` → `holy` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
