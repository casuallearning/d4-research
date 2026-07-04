# Necromancer — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

## Overpower nucleus (structural score 52, owner `Overpower_Power`)

### Scenario: derived cap (no engine input)

Package multiplier: **×14.5** (additive 4.41, mult ×2.68) at 14 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.680 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 7 | additive_payoff | 4.410 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (9; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Generic_All: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion: item-locked to ['Druid', 'Sorcerer'] [data:item-fUsableByClass:power-chain]
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- legendary_necro_109: imprinted on a two-handed weapon (x2 [game-known], rolled offensive aspects only) [assumed]
- legendary_necro_109: conditional raise (desc:Maximum overpower while Fortified) assumed 100% uptime [assumed]
- stacks = base 4 [data: stack-owner power] + selected cap raises 10
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 7 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 210 resource/s [given]

Package multiplier: **×11.7** (additive 3.78, mult ×2.44) at 12 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.440 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 7 | additive_payoff | 3.780 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (9; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Generic_All: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion: item-locked to ['Druid', 'Sorcerer'] [data:item-fUsableByClass:power-chain]
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]

Assumptions:
- stacks=12 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- legendary_necro_109: imprinted on a two-handed weapon (x2 [game-known], rolled offensive aspects only) [assumed]
- legendary_necro_109: conditional raise (desc:Maximum overpower while Fortified) assumed 100% uptime [assumed]
- stacks=12.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 7 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=210.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 12 vs cap 14 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 100 resource/s [given]

Package multiplier: **×3.3** (additive 1.26, mult ×1.48) at 4 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.480 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 7 | additive_payoff | 1.260 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (9; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Generic_All: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion: item-locked to ['Druid', 'Sorcerer'] [data:item-fUsableByClass:power-chain]
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: item-locked to ['Druid'] [data:item-fUsableByClass]

Assumptions:
- stacks=4 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- legendary_necro_109: imprinted on a two-handed weapon (x2 [game-known], rolled offensive aspects only) [assumed]
- legendary_necro_109: conditional raise (desc:Maximum overpower while Fortified) assumed 100% uptime [assumed]
- stacks=4.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 7 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=100.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 4 vs cap 14 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Resolve nucleus (structural score 20, owner `Spiritborn_Gorilla_Passive`)

### Scenario: derived cap (no engine input)

Package multiplier: **×5.2** (additive 4.20, mult ×1.00) at 13 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 7 | additive_payoff | 4.200 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 3.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 5
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 7 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×5.2** (additive 4.20, mult ×1.00) at 16 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 7 | additive_payoff | 4.200 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 6.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 8
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 7 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Cross-nucleus verdict (derived caps, sim-says)

| nucleus | package | stacks |
|---|---|---|
| Overpower | ×14.5 | 14 |
| Resolve | ×5.2 | 13 |

Sim-says: **Overpower** carries the strongest scoreable package on Necromancer at derived caps.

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

### `scope:skill_tag:Skill_Blood` — structural score 7

Scope: `skill_tag` → `Skill_Blood` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (6; scoped ceilings, not build scores):
- `Pants_Unique_Necro_102` → scope 'Blood' -> skill_tag Skill_Blood, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(40, 20, 40))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Necromancer_03_BloodSkillDamage` → scope 'Blood' -> skill_tag Skill_Blood, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1781953454)*100` — `[scope-resolved:skill_tag]`
- `Talisman_SetPower_Necro03_01` → set-tier 'Your Blood' -> skill_tag Skill_Blood [2pc set gate] [gated on 'Fortify is actively healing you'; uptime=1.0 ceiling assumed], bucket `damage_multiplicative`, roll `60%[x]` — `[scope-resolved:skill_tag; set-tier[Talisman_SetPower_Necro03_01]; set-tier-gate:2pc[SetItemBonus-109]; conditional('Fortify is actively healing you')-priced-at-ceiling]`
- `legendary_necro_028` → scope 'Blood' -> skill_tag Skill_Blood, bucket `damage_multiplicative`, roll `(50+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_necro_108` → scope 'Blood' -> skill_tag Skill_Blood, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_necro_112` → scope 'Blood' -> skill_tag Skill_Blood, bucket `damage_multiplicative`, roll `(60+(CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Minion` — structural score 5

Scope: `skill_tag` → `Skill_Primary_Minion` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `S05_BSK_Malignant_Necro_001` → scope 'Summons' -> skill_tag Skill_Primary_Minion, bucket `damage_multiplicative`, roll `(35+(CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Necromancer_01_MinionDamage` → scope 'Minion' -> skill_tag Skill_Primary_Minion, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1745774146)*100` — `[scope-resolved:skill_tag]`
- `legendary_necro_053` → scope 'Summon' -> skill_tag Skill_Primary_Minion, bucket `damage_multiplicative`, roll `(70+(CurrentLegendaryRank()-1)*2)` — `[scope-resolved:skill_tag]`
- `legendary_necro_136` → scope 'Summon' -> skill_tag Skill_Primary_Minion, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:damage_type:shadow` — structural score 5

Scope: `damage_type` → `shadow` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (4; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_04_ShadowDamage` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(5)*100` — `[scope-resolved:damage_type]`
- `Talisman_SetPower_Necro04_03` → set-tier 'Shadow and Cold' -> damage_type shadow [5pc set gate], bucket `damage_multiplicative`, roll `175%[x]` — `[scope-resolved:damage_type; set-tier[Talisman_SetPower_Necro04_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `legendary_necro_106` → scope 'Shadow' -> damage_type shadow, bucket `damage_multiplicative`, roll `(45+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type shadow, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:skill_tag:Skill_Bone` — structural score 4

Scope: `skill_tag` → `Skill_Bone` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `legendary_necro_012` → scope 'Bone' -> skill_tag Skill_Bone, bucket `damage_multiplicative`, roll `(50+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_necro_016` → scope 'Bone' -> skill_tag Skill_Bone, bucket `damage_multiplicative`, roll `(60+(CurrentLegendaryRank()-1)*2)` — `[scope-resolved:skill_tag]`
- `x1_legendary_necro_129` → scope 'Bone' -> skill_tag Skill_Bone, bucket `damage_multiplicative`, roll `(50+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Basic` — structural score 4

Scope: `skill_tag` → `Skill_Primary_Basic` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `S05_BSK_Generic_004` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 100))` — `[scope-resolved:skill_tag]`
- `Talisman_SealAffix_Set_Generic_08_BasicSkillDamage` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-954965341)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_120` → scope 'Basic' -> skill_tag Skill_Primary_Basic, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Shadow` — structural score 4

Scope: `skill_tag` → `Skill_Shadow` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_04_DarknessSkillDamage` → scope 'Darkness' -> skill_tag Skill_Shadow, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-665034780)*100` — `[scope-resolved:skill_tag]`
- `legendary_necro_017` → scope 'Darkness' -> skill_tag Skill_Shadow, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:skill_tag]`
- `legendary_necro_104` → scope 'Darkness' -> skill_tag Skill_Shadow, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*0.5)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Subpower_DesecratedGround` — structural score 4

Scope: `skill_tag` → `Subpower_DesecratedGround` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Legendary_Necro_121` → scope 'Desecrated Ground' -> skill_tag Subpower_DesecratedGround, bucket `damage_multiplicative`, roll `(80+(CurrentLegendaryRank()-1)*2)` — `[scope-resolved:skill_tag]`
- `legendary_necro_022` → scope 'Desecrated Ground' -> skill_tag Subpower_DesecratedGround, bucket `damage_multiplicative`, roll `(80+(CurrentLegendaryRank()-1)*2)` — `[scope-resolved:skill_tag]`
- `legendary_necro_022_x2` → scope 'Desecrated Ground' -> skill_tag Subpower_DesecratedGround, bucket `damage_multiplicative`, roll `(15+(CurrentLegendaryRank()-1))` — `[scope-resolved:skill_tag]`

### `scope:damage_type:cold` — structural score 4

Scope: `damage_type` → `cold` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (3; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_04_ColdDamage` → scope 'Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(3)*100` — `[scope-resolved:damage_type]`
- `Talisman_SetPower_Necro04_03` → set-tier 'Shadow and Cold' -> damage_type cold [5pc set gate], bucket `damage_multiplicative`, roll `175%[x]` — `[scope-resolved:damage_type; set-tier[Talisman_SetPower_Necro04_03]; set-tier-gate:5pc[SetItemBonus-109]]`
- `x1_legendary_necro_128` → scope 'Shadow and Cold' -> damage_type cold, bucket `damage_multiplicative`, roll `(40+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Necromancer_BloodLance` — structural score 3

Scope: `specific_skill` → `Necromancer_BloodLance` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Chest_Unique_Necro_100` → scope 'Blood Lance' -> specific_skill Necromancer_BloodLance, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 7, 9))*10` — `[scope-resolved:specific_skill]`
- `S10_Chest_Unique_Necro_100` → scope 'Blood Lance' -> specific_skill Necromancer_BloodLance, bucket `damage_multiplicative`, roll `(4.0 * (1+ PowerTag.S10ChaosTuningPerClass."Script Formula 3"))*10` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Primary_Corpse` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Corpse` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_05_CorpseSkillDamage` → scope 'Corpse' -> skill_tag Skill_Primary_Corpse, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1393374579)*100` — `[scope-resolved:skill_tag]`
- `legendary_necro_003_x2` → scope 'Corpse' -> skill_tag Skill_Primary_Corpse, bucket `damage_multiplicative`, roll `(15+(CurrentLegendaryRank()-1)*0.5)` — `[scope-resolved:skill_tag]`

### `scope:skill_tag:Skill_Primary_Ultimate` — structural score 3

Scope: `skill_tag` → `Skill_Primary_Ultimate` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_05_UltimateSkillDamage` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(1856650534)*100` — `[scope-resolved:skill_tag]`
- `legendary_generic_126` → scope 'Ultimate' -> skill_tag Skill_Primary_Ultimate [per-stack × cap 10 ceiling], bucket `damage_multiplicative`, roll `((6+(CurrentLegendaryRank()-1)*0.2)) * 10` — `[scope-resolved:skill_tag; stack-pair-ceiling(per-stack=Affix_Value_1, cap=10)[data:legendary_generic_126 buff tMaxStackCount = Affix.legendary_generic_126."Static Value 0" (10); per-stack = attr 1173]]`

### `scope:damage_type:fire` — structural score 3

Scope: `damage_type` → `fire` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (2; scoped ceilings, not build scores):
- `legendary_sorc_100` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(25+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`
- `legendary_sorc_102` → scope 'Burning' -> damage_type fire, bucket `damage_multiplicative`, roll `(10+(CurrentLegendaryRank()-1)*1)` — `[scope-resolved:damage_type]`

### `scope:specific_skill:Necromancer_BoneSpirit` — structural score 2

Scope: `specific_skill` → `Necromancer_BoneSpirit` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Chest_Unique_Necro_101_x2` → scope 'Bone Spirit' -> specific_skill Necromancer_BoneSpirit, bucket `damage_multiplicative`, roll `(FloatRangeWithIntervalUniqueAffixPityBonus(SharedRandomFloat(),10, 30, 40))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Necromancer_CorpseExplosion` — structural score 2

Scope: `specific_skill` → `Necromancer_CorpseExplosion` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Gloves_Unique_Necro_100` → scope 'Corpse Explosion' -> specific_skill Necromancer_CorpseExplosion, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(10, 70, 90))` — `[scope-resolved:specific_skill]`

### `scope:specific_skill:Necromancer_Sever` — structural score 2

Scope: `specific_skill` → `Necromancer_Sever` (provenance `[scope-resolved:specific_skill]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Gloves_Unique_Necro_103` → scope 'Sever' -> specific_skill Necromancer_Sever, bucket `damage_multiplicative`, roll `(FloatRandomRangeWithIntervalUniqueAffixPityBonus(5, 0.1, 0.15))*100` — `[scope-resolved:specific_skill]`

### `scope:skill_tag:Skill_Primary_Core` — structural score 2

Scope: `skill_tag` → `Skill_Primary_Core` (provenance `[scope-resolved:skill_tag]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_02_CoreSkillDamage` → scope 'Core' -> skill_tag Skill_Primary_Core, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Percent_Bonus_Per_Skill_Tag(-1460542966)*100` — `[scope-resolved:skill_tag]`

### `scope:damage_type:physical` — structural score 2

Scope: `damage_type` → `physical` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Talisman_SealAffix_Set_Necromancer_01_PhysicalDamage` → scope 'Physical' -> damage_type physical, bucket `damage_multiplicative`, roll `Multiplicative_Damage_Type_Percent_Bonus(0)*100` — `[scope-resolved:damage_type]`

### `scope:damage_type:poison` — structural score 2

Scope: `damage_type` → `poison` (provenance `[scope-resolved:damage_type]`)

Priced payoffs (1; scoped ceilings, not build scores):
- `Legendary_Druid_119_x2` → scope 'Poisoning' -> damage_type poison, bucket `damage_multiplicative`, roll `(0.2+(CurrentLegendaryRank()-1)*0.01)*100` — `[scope-resolved:damage_type]`
