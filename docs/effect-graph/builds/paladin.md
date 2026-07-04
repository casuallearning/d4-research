# Paladin — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

## Resolve nucleus (structural score 44, owner `Spiritborn_Gorilla_Passive`)

### Scenario: derived cap (no engine input)

Package multiplier: **×4.6** (additive 3.60, mult ×1.00) at 16 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_SealAffix_Set_Paladin_01_MaximumResolve` | 1 | cap_raiser | 3.000 | `[data:nParam->Power-SNO [source-repaired]]` |
| `Talisman_SetPower_Pala01_02` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |
| `Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier1` | 3 | cap_raiser | 3.000 | `[data:nParam->Power-SNO; recipe:Tempering_Paladin_Defensive_Resolve_Tier1[data:manual-fUsableByClass]]` |
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 6 | additive_payoff | 3.600 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- Talisman_SetPower_Pala01_02: a SET-tier bonus — active only with its charm set socketed; the set requirement is unmodeled [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 8
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×4.6** (additive 3.60, mult ×1.00) at 19 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_SealAffix_Set_Paladin_01_MaximumResolve` | 1 | cap_raiser | 3.000 | `[data:nParam->Power-SNO [source-repaired]]` |
| `Talisman_SetPower_Pala01_02` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |
| `Tempered_Defensive_Resolve_MaxStacks_Paladin_Tier1` | 3 | cap_raiser | 6.000 | `[data:nParam->Power-SNO; recipe:Tempering_Paladin_Defensive_Resolve_Tier1[data:manual-fUsableByClass]]` |
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 6 | additive_payoff | 3.600 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- Talisman_SetPower_Pala01_02: a SET-tier bonus — active only with its charm set socketed; the set requirement is unmodeled [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 11
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Overpower nucleus (structural score 39, owner `Overpower_Power`)

### Scenario: derived cap (no engine input)

Package multiplier: **×12.8** (additive 3.78, mult ×2.68) at 14 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.680 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 3.780 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (9; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion: item-locked to ['Druid', 'Sorcerer'] [data:item-fUsableByClass:power-chain]
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- legendary_necro_109: imprinted on a two-handed weapon (x2 [game-known], rolled offensive aspects only) [assumed]
- legendary_necro_109: conditional raise (desc:Maximum overpower while Fortified) assumed 100% uptime [assumed]
- stacks = base 4 [data: stack-owner power] + selected cap raises 10
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 210 resource/s [given]

Package multiplier: **×10.3** (additive 3.24, mult ×2.44) at 12 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.440 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 3.240 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (9; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion: item-locked to ['Druid', 'Sorcerer'] [data:item-fUsableByClass:power-chain]
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stacks=12 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- legendary_necro_109: imprinted on a two-handed weapon (x2 [game-known], rolled offensive aspects only) [assumed]
- legendary_necro_109: conditional raise (desc:Maximum overpower while Fortified) assumed 100% uptime [assumed]
- stacks=12.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=210.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 12 vs cap 14 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 100 resource/s [given]

Package multiplier: **×3.1** (additive 1.08, mult ×1.48) at 4 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.480 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 1.080 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (9; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion: item-locked to ['Druid', 'Sorcerer'] [data:item-fUsableByClass:power-chain]
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]
- UNIQUE_OverpowerDamage_Generic_All: item-locked to ['Necromancer'] [data:item-fUsableByClass]

Assumptions:
- stacks=4 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- legendary_necro_109: imprinted on a two-handed weapon (x2 [game-known], rolled offensive aspects only) [assumed]
- legendary_necro_109: conditional raise (desc:Maximum overpower while Fortified) assumed 100% uptime [assumed]
- stacks=4.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 6 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=100.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 4 vs cap 14 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Cross-nucleus verdict (derived caps, sim-says)

| nucleus | package | stacks |
|---|---|---|
| Overpower | ×12.8 | 14 |
| Resolve | ×4.6 | 16 |

Sim-says: **Overpower** carries the strongest scoreable package on Paladin at derived caps.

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
