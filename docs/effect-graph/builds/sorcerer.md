# Sorcerer — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

## Overpower nucleus (structural score 26, owner `Overpower_Power`)

### Scenario: derived cap (no engine input)

Package multiplier: **×7.8** (additive 2.96, mult ×1.96) at 8 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.960 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 2.160 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |

Excluded (8; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 4 [data: stack-owner power] + selected cap raises 4
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×12.3** (additive 4.04, mult ×2.44) at 12 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.440 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 8.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 3.240 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |

Excluded (8; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 4 [data: stack-owner power] + selected cap raises 8
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 210 resource/s [given]

Package multiplier: **×7.8** (additive 2.96, mult ×1.96) at 8 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.960 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 2.160 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |

Excluded (8; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stacks=8 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- stacks=8.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=210.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 12 vs cap 8 → cap-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 100 resource/s [given]

Package multiplier: **×4.3** (additive 1.88, mult ×1.48) at 4 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.480 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 1.080 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |

Excluded (8; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stacks=4 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- stacks=4.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=100.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 4 vs cap 8 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Resolve nucleus (structural score 16, owner `Spiritborn_Gorilla_Passive`)

### Scenario: derived cap (no engine input)

Package multiplier: **×4.6** (additive 3.60, mult ×1.00) at 11 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 6 | additive_payoff | 3.600 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 3.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 3
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×4.6** (additive 3.60, mult ×1.00) at 14 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 6 | additive_payoff | 3.600 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 6.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 6
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Cross-nucleus verdict (derived caps, sim-says)

| nucleus | package | stacks |
|---|---|---|
| Overpower | ×7.8 | 8 |
| Resolve | ×4.6 | 11 |

Sim-says: **Overpower** carries the strongest scoreable package on Sorcerer at derived caps.

## In-game checklist (gates promotion)

- [x] Ahavarion inherent: additive [Phil-reported 2026-06-11] — and item-locked to Sorc/Druid, so it only matters in those classes' chassis (the Barb graft is retracted; item gate now enforced)
- [ ] One DamageWhenSpendingResolve temper tooltip: validates the naming-convention bucket for the Resolve family (the game's own formula group is named AdditiveDamage_DifficultConditional — strong [data] corroboration already)
- [ ] Seal cap-raise tooltip (any class): seal GTAB is UNDERIVED since the +8 anchor moved to the Tidal aspect (2026-06-12); one max-OP/Resolve seal read sets the constant
- [ ] Fortify uptime on the build: Tidal's raise is Fortify-conditioned [maxroll-desc]; the model assumes 100%
- [ ] Engine sustain: buff-bar stack count under sustained spend (validates the refresh-window assumption)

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
