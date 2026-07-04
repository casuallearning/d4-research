# Warlock — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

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
| Overpower | ×12.8 | 14 |
| Resolve | ×4.6 | 11 |

Sim-says: **Overpower** carries the strongest scoreable package on Warlock at derived caps.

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
