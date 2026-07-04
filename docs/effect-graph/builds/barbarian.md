# Barbarian — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

## Overpower nucleus (structural score 42, owner `Overpower_Power`)

### Scenario: derived cap (no engine input)

Package multiplier: **×16.2** (additive 5.04, mult ×2.68) at 14 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.680 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 8 | additive_payoff | 5.040 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (10; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Weapon_2HBludgeon: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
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
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 8 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 210 resource/s [given]

Package multiplier: **×13.0** (additive 4.32, mult ×2.44) at 12 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.440 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 8 | additive_payoff | 4.320 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (10; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Weapon_2HBludgeon: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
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
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 8 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=210.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 12 vs cap 14 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 100 resource/s [given]

Package multiplier: **×3.6** (additive 1.44, mult ×1.48) at 4 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.480 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 8 | additive_payoff | 1.440 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (10; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Weapon_2HBludgeon: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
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
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 8 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=100.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 4 vs cap 14 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Resolve nucleus (structural score 24, owner `Spiritborn_Gorilla_Passive`)

### Scenario: derived cap (no engine input)

Package multiplier: **×5.8** (additive 4.80, mult ×1.00) at 16 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_SealAffix_Set_Barbarian_03_MaxResolve` | 1 | cap_raiser | 3.000 | `[data:nParam->Power-SNO [source-repaired]]` |
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 8 | additive_payoff | 4.800 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 3.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 8
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 8 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×5.8** (additive 4.80, mult ×1.00) at 19 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_SealAffix_Set_Barbarian_03_MaxResolve` | 1 | cap_raiser | 3.000 | `[data:nParam->Power-SNO [source-repaired]]` |
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 8 | additive_payoff | 4.800 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 6.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 11
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 8 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Cross-nucleus verdict (derived caps, sim-says)

| nucleus | package | stacks |
|---|---|---|
| Overpower | ×16.2 | 14 |
| Resolve | ×5.8 | 16 |

Sim-says: **Overpower** carries the strongest scoreable package on Barbarian at derived caps.

## Anchor comparison — Phil's WW Barb (calibrated)

Calibrated OP package from his build [KG-7.8/7.6]: **×51.3** at 12 stacks.
Graph package at HIS loadout shape and 12 stacks: **×13.0** (ratio 3.95, LOW as predicted — masterwork/greater scaling absent from graph rolls; PR #28).

The optimizer's best 12-stack Barb loadout IS his real build: core + the TIDAL ASPECT (his +8, re-attributed from the seal 2026-06-12 — rank 3 × 2H imprint [game-known]): **×13.0**. An earlier report grafted the Ahavarion inherent on top — RETRACTED 2026-06-11: the staff is item-locked to Sorc/Druid [data:item-fUsableByClass; Phil-reported], a gate the affix-level class array does not carry.

His real cap 12 = base 4 + Tidal aspect 8 — no max-OP seal
(his talisman seal is a STR stat seal [Phil-spec]). Derived
scenarios above that ALSO stack the Bone Breaker seal show
the theoretical ceiling, clamped at the enforced 20.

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
