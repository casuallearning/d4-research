# Warlock — nucleus candidates (structural scorer v1)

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

Scorer report: 37 families considered, 1889 affixes scanned, 2 complete nuclei. Token votes: {'Overpower_Power': {'Overpower': 1}, 'Spiritborn_Gorilla_Passive': {'Resolve': 3}}

## 1. Overpower — structural score 39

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

**Engine candidates** (annotation only, not scored): 12
- `Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `S10_Amulet_Unique_Generic_101` grants `S10_Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_Charm_Affix_Amulet_Unique_Generic_101` grants `Amulet_Unique_Generic_101` — `[data:Keyword-tag+grants-power]`
- `Talisman_SetPower_Small_Generic05_01` grants `Talisman_SetPower_Small_Generic05_01` — `[data:Keyword-tag+grants-power]`
- `legendary_barb_104` grants `legendary_barb_104` — `[data:Keyword-tag+grants-power]`
- `legendary_fireUser_001_x2` grants `legendary_fireUser_001_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123` grants `legendary_generic_123` — `[data:Keyword-tag+grants-power]`
- `legendary_generic_123_x2` grants `legendary_generic_123_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_necro_109` grants `legendary_necro_109` — `[data:Keyword-tag+grants-power]`
- `legendary_paladin_004` grants `legendary_paladin_004` — `[data:Keyword-tag+grants-power]`
- `legendary_warlock_008_x2` grants `legendary_warlock_008_x2` — `[data:Keyword-tag+grants-power]`
- `legendary_warlock_025_x2` grants `legendary_warlock_025_x2` — `[data:Keyword-tag+grants-power]`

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

- [ ] Overpower: does Warlock GENERATE Overpower stacks at a rate that sustains a raised cap? (engine question; 12 candidate(s) annotated)
- [ ] Overpower: read one payoff tooltip in-game and record the rolled value vs the formula ceiling shown above
- [ ] Overpower: check the cap raise applies (buff bar stack count) with `Talisman_SealAffix_Set_Generic_05_MaxOverpower` equipped
- [ ] Resolve: does Warlock GENERATE Resolve stacks at a rate that sustains a raised cap? (engine question; 0 candidate(s) annotated)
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

### `scope:skill_tag:Skill_Primary_Basic` — structural score 6

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (5; scoped ceilings, not build scores):
- `2HAxe_Unique_Warlock_001` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.004, 0.005))*100` — `[scope-resolved:skill_tag]`
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_2HAxe_Unique_Warlock_001` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.02, 0.03))*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Demonology` — structural score 5

Scope: `skill_tag` → `Skill_Demonology` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `Amulet_Unique_Warlock_001` → scope 'Demonology' -> skill_tag Skill_Demonology, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.004, 0.005))*100` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Amulet_Unique_Warlock_001` → scope 'Demonology' -> skill_tag Skill_Demonology, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.02, 0.03))*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Warlock_01_DemonologyDamage` → scope 'Demonology' -> skill_tag Skill_Demonology, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(850110203)*100` — `[scope-resolved:skill_tag]`
- `legendary_warlock_009_x2` → scope 'Demonology' -> skill_tag Skill_Demonology [per-stack × cap 20 ceiling], bucket `damage_multiplicative`, roll `((2.25+(CurrentLegendaryRank()-1)*0.05)) * 20` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=20)[data:legendary_warlock_009_x2 buff tMaxStackCount = Affix.legendary_warlock_009_x2."Static Value 0" (20); per-stack = attr 1173]]`

### `scope:skill_tag:Skill_Abyss` — structural score 4

Scope: `skill_tag` → `Skill_Abyss` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Warlock_03_AbyssDamage` → scope 'Abyss' -> skill_tag Skill_Abyss, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1780419200)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Warlock03_03` → set-tier 'Your Abyss' -> skill_tag Skill_Abyss [5pc set gate] [gated on 'Shadowform'; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `350%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Warlock03_03]; set-tier-gate:5pc[SetItemBonus-109]; conditional('Shadowform')-priced-at-ceiling]`
- `legendary_warlock_003_x2` → scope 'Abyss' -> skill_tag Skill_Abyss, bucket `damage_multiplicative`, roll `(60+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Hellfire` — structural score 4

Scope: `skill_tag` → `Skill_Hellfire` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Amulet_Unique_Warlock_002` → scope 'Hellfire' -> skill_tag Skill_Hellfire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.13, 0.2))*100` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Amulet_Unique_Warlock_002` → scope 'Hellfire' -> skill_tag Skill_Hellfire, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.08, 0.1))*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Warlock_02_HellfireDamage` → scope 'Hellfire' -> skill_tag Skill_Hellfire, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1835365385)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Sigil` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Sigil` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Chest_Unique_Warlock_001` → scope 'Sigil' -> skill_tag Skill_Primary_Sigil, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.7, 0.9))*100` — `[scope-resolved:skill_tag]`
- `Talisman_Charm_Affix_Chest_Unique_Warlock_001` → scope 'Sigil' -> skill_tag Skill_Primary_Sigil, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.4, 0.6))*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Warlock_04_SigilDamage` → scope 'Sigil' -> skill_tag Skill_Primary_Sigil, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-934530247)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `2HMace_Unique_Warlock_001` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 20 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.04, 0.05))*100) * 20` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1*100, cap=20)[data:2HMace_Unique_Warlock_001 buff tMaxStackCount = Affix.2HMace_Unique_Warlock_001."Static Value 0" (20); per-stack = attr 1173]]`
- `Talisman_Charm_Affix_2HMace_Unique_Warlock_001` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 20 ceiling], bucket `damage_multiplicative`, roll `((FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.08, 0.1))*100) * 20` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1*100, cap=20)[data:2HMace_Unique_Warlock_001 buff tMaxStackCount = Affix.Talisman_Charm_Affix_2HMace_Unique_Warlock_001."Static Value 0" (20); per-stack = attr 1173]]`
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:damage_type:fire` — structural score 4

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Warlock_02_FireDamage` → scope 'Fire' -> damage_type fire, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(1)*100` — `[scope-resolved:damage_type]`
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:shadow` — structural score 4

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Warlock_03_ShadowDamage` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(5)*100` — `[scope-resolved:damage_type]`
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Lesser_Demon` — structural score 3

Scope: `skill_tag` → `Skill_Lesser_Demon` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Warlock_01_LesserDemonDamage` → scope 'Lesser Demon' -> skill_tag Skill_Lesser_Demon, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(2004895518)*100` — `[scope-resolved:skill_tag]`
- `legendary_warlock_026_x2` → scope 'Lesser Demon' -> skill_tag Skill_Lesser_Demon, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*0.5)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Occult` — structural score 3

Scope: `skill_tag` → `Skill_Occult` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Amulet_Unique_Warlock_004` → scope 'Occult' -> skill_tag Skill_Occult, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.2, 0.3)/1.5)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Warlock_04_OccultDamage` → scope 'Occult' -> skill_tag Skill_Occult, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-827415672)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Keyword_Brimstone` — structural score 2

Scope: `skill_tag` → `Keyword_Brimstone` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Helm_Unique_Warlock_005` → scope 'Brimstones' -> skill_tag Keyword_Brimstone, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 1.6, 2))*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Fire` — structural score 2

Scope: `skill_tag` → `Skill_Fire` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_fireUser_001_x2` → scope 'Fire Skill Casts' -> skill_tag Skill_Fire, bucket `damage_multiplicative`, roll `(45 + ((CurrentLegendaryRank()-1) * 2/3))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Archfiend` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Archfiend` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HFocus_Unique_Warlock_001` → scope 'Archfiend' -> skill_tag Skill_Primary_Archfiend, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.5, 0.7))*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_SoulShard` — structural score 2

Scope: `skill_tag` → `Skill_Primary_SoulShard` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Warlock_05_SoulShardDamage` → scope 'Soul Shard' -> skill_tag Skill_Primary_SoulShard, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1948798998)*100` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Summoning` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Summoning` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `legendary_necro_136` → scope 'Summon' -> skill_tag Skill_Primary_Summoning, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:specific_skill:Warlock_DemonicBombard` — structural score 2

Scope: `specific_skill` → `Warlock_DemonicBombard` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HSword_Unique_Warlock_002` → scope 'Bombardment' -> specific_skill Warlock_DemonicBombard, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 1,1.2))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_DemonicGrasp` — structural score 2

Scope: `specific_skill` → `Warlock_DemonicGrasp` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Ring_Unique_Warlock_003` → scope 'Tyrant's Grasp' -> specific_skill Warlock_DemonicGrasp, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 1, 1.2))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_DemonicSlash` — structural score 2

Scope: `specific_skill` → `Warlock_DemonicSlash` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Ring_Unique_Warlock_001` → scope 'Rampage' -> specific_skill Warlock_DemonicSlash, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 2, 2.4))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_Demonic_Drain` — structural score 2

Scope: `specific_skill` → `Warlock_Demonic_Drain` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Ring_Unique_Warlock_004` → scope 'Profane Sentinel' -> specific_skill Warlock_Demonic_Drain, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 2.3, 2.7))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_Fissure` — structural score 2

Scope: `specific_skill` → `Warlock_Fissure` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HMace_Unique_Warlock_001` → scope 'Hell Fracture' -> specific_skill Warlock_Fissure, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 1, 1.2))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_HexCast` — structural score 2

Scope: `specific_skill` → `Warlock_HexCast` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Helm_Unique_Warlock_002` → scope 'Doom' -> specific_skill Warlock_HexCast, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(), 10, 0.8, 1))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_ShadowShred` — structural score 2

Scope: `specific_skill` → `Warlock_ShadowShred` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `1HDagger_Unique_Warlock_001` → scope 'Dread Claws' -> specific_skill Warlock_ShadowShred, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 1, 1.2))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_SigilOfShadows` — structural score 2

Scope: `specific_skill` → `Warlock_SigilOfShadows` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Ring_Unique_Warlock_007` → scope 'Sigil of Subversion' -> specific_skill Warlock_SigilOfShadows, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 1.6, 2))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_SigilOfSummons` — structural score 2

Scope: `specific_skill` → `Warlock_SigilOfSummons` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Ring_Unique_Warlock_005` → scope 'Sigil of Summons' -> specific_skill Warlock_SigilOfSummons, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 1, 1.4))*100` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Warlock_TailWhip` — structural score 2

Scope: `specific_skill` → `Warlock_TailWhip` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Helm_Unique_Warlock_001` → scope 'Hellion Sting' -> specific_skill Warlock_TailWhip, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 0.6, 0.8))*100` — `[scope-resolved:specific_skill]`

### `scope:damage_type:cold` — structural score 2

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:damage_type:poison` — structural score 2

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
