# Rogue — nucleus candidates (structural scorer v1)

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

Scorer report: 33 families considered, 2347 affixes scanned, 2 complete nuclei. Token votes: {'Overpower_Power': {'Overpower': 3}, 'Spiritborn_Gorilla_Passive': {'Resolve': 3}}

## 1. Overpower — structural score 52

Stack owner: `Overpower_Power` (family provenance `[keyword-tag+maxstacks-owner+name-vote]`)

**Cap raisers** (3):
- `Talisman_SealAffix_Set_Generic_05_MaxOverpower` → MaxStacks(nParam->Overpower_Power), roll `ROUND(FloatRandomRangeWithInterval(1, 3, 4) * GetTotalAffixBonus())` — `[data:nParam->Power-SNO]`
- `Talisman_SealAffix_Set_Rogue_05_MaxOverpowerStacks` → MaxStacks(nParam->Overpower_Power), roll `ROUND(FloatRandomRangeWithInterval(1, 2, 3)` `[source-truncated]` — `[data:nParam->Power-SNO]`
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

**Engine candidates** (annotation only, not scored): 12
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Gloves_Unique_Rogue_98` grants `Gloves_Unique_Rogue_98` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Gloves_Unique_Rogue_98` grants `Gloves_Unique_Rogue_98` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_014_x2` grants `legendary_barb_014_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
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

**Engine candidates** (annotation only, not scored): 0 — the engine axis is blind to this family (no Keyword tag); sustain is UNANSWERED

Assumptions (verbatim from scorer):
- v1 scores structure (component counts), not magnitudes
- engine candidates annotated, not scored (~96% base rate, PR #19)
- name-inferred payoffs accepted for custom attrs absent from attributes.json — provenance marks each

## In-game verification checklist

Playtest items that gate promotion of any candidate above:

- [ ] Overpower: does Rogue GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 12 candidate(s) annotated)
- [ ] Overpower: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Overpower: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Generic_05_MaxOverpower` equipped
- [ ] Resolve: does Rogue GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 0 candidate(s) annotated)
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

### `scope:damage_type:poison` — structural score 9

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (8; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Rogue_04_PoisonDamage` → scope 'Poison' -> damage_type poison, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(4)*100` — `[scope-resolved:damage_type]`
- `legendary_rogue_023` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_117` → scope 'Poison' -> damage_type poison, bucket `damage_multiplicative`, roll `(20+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_138` → scope 'Non-Physical' -> damage_type poison, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:shadow` — structural score 9

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (8; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Rogue_04_ShadowDamage` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(5)*100` — `[scope-resolved:damage_type]`
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_023` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_138` → scope 'Non-Physical' -> damage_type shadow, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Trap` — structural score 8

Scope: `skill_tag` → `Skill_Trap` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (7; scoped ceilings, not build scores):
- `1HSword_Unique_Rogue_001_x2` → scope 'Trap' -> skill_tag Skill_Trap [per-stack × cap 5 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 9, 12))) * 5` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=5)[data:1HSword_Unique_Rogue_001_x2 buff tMaxStackCount = Affix.1HSword_Unique_Rogue_001_x2."Static Value 3" (5); per-stack = attr 1173]]`
- `Talisman_Charm_Affix_1HSword_Unique_Rogue_001_x2` → scope 'Trap' -> skill_tag Skill_Trap [per-stack × cap 5 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 9, 12))) * 5` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=5)[data:1HSword_Unique_Rogue_001_x2 buff tMaxStackCount = Affix.Talisman_Charm_Affix_1HSword_Unique_Rogue_001_x2."Static Value 3" (5); per-stack = attr 1173]]`
- `Talisman_SealAffix_Set_Rogue_03_TrapSkillDamage` → scope 'Trap' -> skill_tag Skill_Trap, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-465950571)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Rogue03_01` → set-tier 'Your Grenade and Trap' -> skill_tag Skill_Trap [2pc set gate], bucket `damage_multiplicative`, roll `60%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue03_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `Talisman_SetPower_Rogue03_03` → set-tier 'Grenade and Trap' -> skill_tag Skill_Trap [5pc set gate], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue03_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `legendary_rogue_144_x2` → scope 'Trap and Grenade' -> skill_tag Skill_Trap, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_146_x2` → scope 'Trap' -> skill_tag Skill_Trap, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:cold` — structural score 8

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (7; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Talisman_SealAffix_Set_Rogue_04_ColdDamage` → scope 'Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(3)*100` — `[scope-resolved:damage_type]`
- `legendary_rogue_023` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_138` → scope 'Non-Physical' -> damage_type cold, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:fire` — structural score 8

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (7; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `legendary_rogue_023` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_138` → scope 'Non-Physical' -> damage_type fire, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Cutthroat` — structural score 6

Scope: `skill_tag` → `Skill_Cutthroat` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Rogue_02_CutthroatSkillDamage` → scope 'Cutthroat' -> skill_tag Skill_Cutthroat, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(308759772)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Rogue02_01` → set-tier 'Cutthroat' -> skill_tag Skill_Cutthroat [2pc set gate], bucket `damage_multiplicative`, roll `45%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue02_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `legendary_rogue_011` → scope 'Cutthroat' -> skill_tag Skill_Cutthroat, bucket `damage_multiplicative`, roll `(39.25+CurrentLegendaryRank()*0.75)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_108` → scope 'Cutthroat' -> skill_tag Skill_Cutthroat, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_131` → scope 'Cutthroat' -> skill_tag Skill_Cutthroat, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Marksman` — structural score 6

Scope: `skill_tag` → `Skill_Marksman` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `Legendary_Rogue_124` → scope 'Marksman' -> skill_tag Skill_Marksman, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Rogue_01_MarksmanSkillDamage` → scope 'Marksman' -> skill_tag Skill_Marksman, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-457591688)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Rogue01_01` → set-tier 'Marksman' -> skill_tag Skill_Marksman [2pc set gate] [proc-gated; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `12%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue01_01]; set-tier-gate:2pc[SetItemBonus-109]; proc-priced-at-ceiling]`
- `Talisman_SetPower_Rogue01_03` → set-tier 'Marksman' -> skill_tag Skill_Marksman [5pc set gate] [gated on 'Vengeance'; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue01_03]; set-tier-gate:5pc[SetItemBonus-109]; conditional('Vengeance')-priced-at-ceiling]`
- `legendary_rogue_100` → scope 'Marksman' -> skill_tag Skill_Marksman, bucket `damage_multiplicative`, roll `(39.25+CurrentLegendaryRank()*0.75)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:holy` — structural score 6

Scope: `damage_type` → `holy` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `legendary_rogue_023` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_138` → scope 'Non-Physical' -> damage_type holy, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:lightning` — structural score 6

Scope: `damage_type` → `lightning` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `Legendary_Druid_116_x2` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1))` — `[scope-resolved:damage_type]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_003_x2` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:damage_type]`
- `legendary_rogue_023` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`
- `legendary_rogue_138` → scope 'Non-Physical' -> damage_type lightning, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Grenade` — structural score 5

Scope: `skill_tag` → `Skill_Grenade` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `Talisman_SetPower_Rogue03_01` → set-tier 'Your Grenade and Trap' -> skill_tag Skill_Grenade [2pc set gate], bucket `damage_multiplicative`, roll `60%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue03_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `Talisman_SetPower_Rogue03_03` → set-tier 'Grenade and Trap' -> skill_tag Skill_Grenade [5pc set gate], bucket `damage_multiplicative`, roll `200%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue03_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `legendary_rogue_144_x2` → scope 'Trap and Grenade' -> skill_tag Skill_Grenade, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_147_x2` → scope 'Grenade' -> skill_tag Skill_Grenade, bucket `damage_multiplicative`, roll `(34.25+CurrentLegendaryRank()*0.75)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 5

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Rogue_01_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Core` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Core` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `1HDagger_Unique_Rogue_001` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:skill_tag]`
- `S10_1HDagger_Unique_Rogue_001` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(70 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 4"))` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_1HDagger_Unique_Rogue_001` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 45, 60))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Rogue_05_UltimateSkillDamage` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1856650534)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Rogue05_01` → set-tier 'Ultimate' -> skill_tag Skill_Primary_Ultimate [2pc set gate], bucket `damage_multiplicative`, roll `60%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Rogue05_01]; set-tier-gate:2pc[SetItemBonus-109]]`
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:skill_tag:Subpower_StunGrenades` — structural score 4

Scope: `skill_tag` → `Subpower_StunGrenades` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `legendary_rogue_018` → scope 'Stun Grenades' -> skill_tag Subpower_StunGrenades, bucket `damage_multiplicative`, roll `(78+CurrentLegendaryRank()*2)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_109` → scope 'Stun Grenades' -> skill_tag Subpower_StunGrenades, bucket `damage_multiplicative`, roll `(88.5+CurrentLegendaryRank()*1.5)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_127` → scope 'Stun Grenades' -> skill_tag Subpower_StunGrenades, bucket `damage_multiplicative`, roll `(24.75+CurrentLegendaryRank()*0.25)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Keyword_Reload` — structural score 3

Scope: `skill_tag` → `Keyword_Reload` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `2HCrossbow_Unique_Rogue_100` → scope 'Reload' -> skill_tag Keyword_Reload, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 40, 50))` — `[scope-resolved:skill_tag]`
- `S10_2HCrossbow_Unique_Rogue_100` → scope 'Reload' -> skill_tag Keyword_Reload, bucket `damage_multiplicative`, roll `(300 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 4"))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Agility` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Agility` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Rogue_02_AgilitySkillDamage` → scope 'Agility' -> skill_tag Skill_Primary_Agility, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1643567244)*100` — `[scope-resolved:skill_tag]`
- `legendary_rogue_119` → scope 'next Agility' -> skill_tag Skill_Primary_Agility, bucket `damage_multiplicative`, roll `(58.5+CurrentLegendaryRank()*1.5)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Subpower_ArrowStorm` — structural score 3

Scope: `skill_tag` → `Subpower_ArrowStorm` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `legendary_rogue_105` → scope 'Arrow Storms' -> skill_tag Subpower_ArrowStorm, bucket `damage_multiplicative`, roll `(88.5+CurrentLegendaryRank()*1.5)` — `[scope-resolved:skill_tag]`
- `legendary_rogue_149_x2` → scope 'Arrow Storms' -> skill_tag Subpower_ArrowStorm, bucket `damage_multiplicative`, roll `(15+(CurrentLegendaryRank()-1)*0.5)` — `[scope-resolved:skill_tag]`

### `scope:specific_skill:Rogue_DanceOfKnives` — structural score 2

Scope: `specific_skill` → `Rogue_DanceOfKnives` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Pants_Unique_Rogue_100` → scope 'Dance of Knives' -> specific_skill Rogue_DanceOfKnives [per-stack × cap 3 ceiling], bucket `damage_multiplicative`, roll `((FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 25, 30))) * 3` — `[scope-resolved:specific_skill; stack-pair-ceiling(per-stack=Affix_Value_1, cap=3)[data:Pants_Unique_Rogue_100 buff tMaxStackCount = Affix.Pants_Unique_Rogue_100."Static Value 1" (3); per-stack = attr 1173]]`

### `scope:specific_skill:Rogue_DeathTrap` — structural score 2

Scope: `specific_skill` → `Rogue_DeathTrap` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Pants_Unique_Rogue_004` → scope 'Death Trap' -> specific_skill Rogue_DeathTrap, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 75, 90))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Rogue_RapidFire` — structural score 2

Scope: `specific_skill` → `Rogue_RapidFire` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `2HBow_Unique_Rogue_001` → scope 'Rapid Fire' -> specific_skill Rogue_RapidFire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 40, 50))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Rogue_ShadowImbue` — structural score 2

Scope: `specific_skill` → `Rogue_ShadowImbue` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_rogue_013` → escaped-x -> specific_skill Rogue_ShadowImbue, bucket `damage_multiplicative`, roll `10%[x]` — `[scope-resolved:specific_skill; escaped-x[aspect]; value static_index:0]`

### `scope:specific_skill:Rogue_SmokeBomb` — structural score 2

Scope: `specific_skill` → `Rogue_SmokeBomb` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `x1_unique_rogue_128` → scope 'Smoke Grenade's' -> specific_skill Rogue_SmokeBomb, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 3.75, 5))*2` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Shade` — structural score 2

Scope: `skill_tag` → `Skill_Shade` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_rogue_151_x2` → scope 'Shade' -> skill_tag Skill_Shade, bucket `damage_multiplicative`, roll `(39+CurrentLegendaryRank()*1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:physical` — structural score 2

Scope: `damage_type` → `physical` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Rogue_03_PhysicalDamage` → scope 'Physical' -> damage_type physical, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(0)*100` — `[scope-resolved:damage_type]`
