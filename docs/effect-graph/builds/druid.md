# Druid — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

## Overpower nucleus (structural score 42, owner `Overpower_Power`)

### Scenario: derived cap (no engine input)

Package multiplier: **×14.9** (additive 4.58, mult ×2.68) at 14 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.680 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 3.780 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (10; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_With_Bear: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- Talisman_Charm_Affix_Ring_Unique_Druid_03_x2: charm semantics unestablished — per-stack is calibrated for Banished Lord only [KG-7.6], no desc shape is registered, and no x-marked per-stack mult matches this family
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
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

Package multiplier: **×12.3** (additive 4.04, mult ×2.44) at 12 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.440 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 3.240 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (10; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_With_Bear: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- Talisman_Charm_Affix_Ring_Unique_Druid_03_x2: charm semantics unestablished — per-stack is calibrated for Banished Lord only [KG-7.6], no desc shape is registered, and no x-marked per-stack mult matches this family
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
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

Package multiplier: **×4.3** (additive 1.88, mult ×1.48) at 4 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.480 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 6 | additive_payoff | 1.080 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `UBERUNIQUE_INHERENT_CritDamage_VulnerableDamage_OverpowerDamage_Ahavarion` | 1 | additive_payoff | 0.797 | `[bucket:Phil-reported:2026-06-11]` |
| `legendary_necro_109` | 1 | cap_raiser | 6.000 | `[maxroll-desc:max-raiser [rank=3 for roll=max; catalog maximumRank, web-validated 4/4 PR #40]]` |

Excluded (10; listed, never scored):
- INHERENT_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Double_UNIQUE: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_Jewelry: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- OverpowerDamage_With_Bear: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- S04_OverpowerDamage: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- Talisman_Charm_Affix_Ring_Unique_Druid_03_x2: charm semantics unestablished — per-stack is calibrated for Banished Lord only [KG-7.6], no desc shape is registered, and no x-marked per-stack mult matches this family
- UBERUNIQUE_OverpowerDamage_Generic_All_NesekemTheHerald: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
- UNIQUE_OverpowerDamage_Druid_Tag_Bear: attribute has own-factor semantics in the calibrated sim (not global additive) — unvalidated here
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

## Resolve nucleus (structural score 20, owner `Spiritborn_Gorilla_Passive`)

### Scenario: derived cap (no engine input)

Package multiplier: **×4.6** (additive 3.60, mult ×1.00) at 13 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 6 | additive_payoff | 3.600 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 3.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Excluded (1; listed, never scored):
- Talisman_Charm_Affix_Ring_Unique_Druid_07_x2: x-mark per-stack mult DETECTED (per resolve) but value units are unresolved — raw roll vs display scaling, see KNOWN_GAPS; listed, not scored

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 5
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×4.6** (additive 3.60, mult ×1.00) at 16 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 6 | additive_payoff | 3.600 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 6.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Excluded (1; listed, never scored):
- Talisman_Charm_Affix_Ring_Unique_Druid_07_x2: x-mark per-stack mult DETECTED (per resolve) but value units are unresolved — raw roll vs display scaling, see KNOWN_GAPS; listed, not scored

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 8
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 6 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Cross-nucleus verdict (derived caps, sim-says)

| nucleus | package | stacks |
|---|---|---|
| Overpower | ×14.9 | 14 |
| Resolve | ×4.6 | 13 |

Sim-says: **Overpower** carries the strongest scoreable package on Druid at derived caps.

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
