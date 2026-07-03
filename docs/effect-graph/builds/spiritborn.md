# Spiritborn — chassis builds (build-finder v0)

**Strongest claim available: sim-says, in multiplier space.** Absolute
damage needs weapon/skill/stat layers (unbuilt). Every loadout ships
with its full assumptions and exclusions; promotion to a build claim
is gated on the in-game checklist (docs/PROCESS.md).

## Resolve nucleus (structural score 32, owner `Spiritborn_Gorilla_Passive`)

### Scenario: derived cap (no engine input)

Package multiplier: **×4.0** (additive 3.00, mult ×1.00) at 16 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_SealAffix_Set_Spiritborn_02_MaxResolve` | 1 | cap_raiser | 3.000 | `[data:nParam->Power-SNO [source-repaired]]` |
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 5 | additive_payoff | 3.000 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 3.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=1.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 8
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 5 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×4.0** (additive 3.00, mult ×1.00) at 19 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_SealAffix_Set_Spiritborn_02_MaxResolve` | 1 | cap_raiser | 3.000 | `[data:nParam->Power-SNO [source-repaired]]` |
| `Tempered_Generic_DamageWhenSpendingResolve_Tier3` | 5 | additive_payoff | 3.000 | `[bucket:data-attributes:within-op0+naming-convention; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |
| `Tempered_Generic_ResolveStacks_Tier1` | 3 | cap_raiser | 6.000 | `[data:nParam->Power-SNO; recipe:Tempering_Generic_Defensive_Simple_Tier1[data:manual-fUsableByClass]]` |
| `legendary_paladin_031` | 1 | cap_raiser | 2.000 | `[maxroll-desc:max-raiser]` |

Assumptions:
- stack sustain not modeled: package assumes the cap is reached (engine question open) [assumed]
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 8 [data: stack-owner power] + selected cap raises 11
- Tempered_Generic_DamageWhenSpendingResolve_Tier3: 5 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Overpower nucleus (structural score 26, owner `Overpower_Power`)

### Scenario: derived cap (no engine input)

Package multiplier: **×5.5** (additive 1.80, mult ×1.96) at 8 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.960 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 5 | additive_payoff | 1.800 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |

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
- stacks = base 4 [data: stack-owner power] + selected cap raises 4
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 5 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: derived cap, GetTotalAffixBonus=2 [assumed-unanchored sensitivity: the +8 that calibrated this constant was the Tidal ASPECT, re-attributed 2026-06-12; seal GTAB is underived — see KNOWN_GAPS]

Package multiplier: **×9.0** (additive 2.70, mult ×2.44) at 12 stacks (derived-cap)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 1.440 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 8.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 5 | additive_payoff | 2.700 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |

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
- GetTotalAffixBonus=2.0 [assumed]
- stacks = base 4 [data: stack-owner power] + selected cap raises 8
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 5 instances [given; slot legality unchecked]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 210 resource/s [given]

Package multiplier: **×5.5** (additive 1.80, mult ×1.96) at 8 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.960 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 5 | additive_payoff | 1.800 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |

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
- stacks=8 [engine-derived from spend_rate]
- GetTotalAffixBonus=1.0 [assumed]
- stacks=8.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 5 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=210.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 12 vs cap 8 → cap-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

### Scenario: engine-sustained at 100 resource/s [given]

Package multiplier: **×2.8** (additive 0.90, mult ×1.48) at 4 stacks (engine-sustained)

| component | n | role | value | provenance |
|---|---|---|---|---|
| `Talisman_Charm_Affix_Amulet_Unique_Generic_101` | 1 | per_stack_mult | 0.480 | `[data:Keyword-tag+grants-power [KG-7.6 charm per-stack semantics]]` |
| `Talisman_SealAffix_Set_Generic_05_MaxOverpower` | 1 | cap_raiser | 4.000 | `[data:nParam->Power-SNO]` |
| `Tempered_Generic_Overpower_DamagePerStack_Tier3` | 5 | additive_payoff | 0.900 | `[bucket:calibrated:KG-7.8; recipe:Tempering_Generic_Offensive_Damage_SkillTypes_Tier3[data:manual-fUsableByClass]]` |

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
- stacks=4.0 [given]
- PityBonus variant evaluated as plain range (pity distribution ignored; bounds from args) [assumed]
- Tempered_Generic_Overpower_DamagePerStack_Tier3: 5 instances [given; slot legality unchecked]
- Static Value 0 = spend threshold, 1 = stacks granted [KG-7.6 calibrated for the Banished Lord shape]
- spend_rate=100.0/s [given; rotation unmodeled]
- stack grants refresh a shared 4s window (accumulate while interval < duration) [assumed]; below one window the value is a transient peak, not sustained
- engine raw sustain 4 vs cap 8 → engine-bound [derived]
- engine cap input inherits the GetTotalAffixBonus assumption on selected SEAL cap raisers (seal GTAB is underived since the +8 anchor moved to the Tidal aspect, 2026-06-12) [assumed]
- conditional payoffs (on-spend / on-proc) assume 100% condition uptime [assumed; symmetric across nuclei]

## Cross-nucleus verdict (derived caps, sim-says)

| nucleus | package | stacks |
|---|---|---|
| Overpower | ×5.5 | 8 |
| Resolve | ×4.0 | 16 |

Sim-says: **Overpower** carries the strongest scoreable package on Spiritborn at derived caps.

## In-game checklist (gates promotion)

- [x] Ahavarion inherent: additive [Phil-reported 2026-06-11] — and item-locked to Sorc/Druid, so it only matters in those classes' chassis (the Barb graft is retracted; item gate now enforced)
- [ ] One DamageWhenSpendingResolve temper tooltip: validates the naming-convention bucket for the Resolve family (the game's own formula group is named AdditiveDamage_DifficultConditional — strong [data] corroboration already)
- [ ] Seal cap-raise tooltip (any class): seal GTAB is UNDERIVED since the +8 anchor moved to the Tidal aspect (2026-06-12); one max-OP/Resolve seal read sets the constant
- [ ] Fortify uptime on the build: Tidal's raise is Fortify-conditioned [maxroll-desc]; the model assumes 100%
- [ ] Engine sustain: buff-bar stack count under sustained spend (validates the refresh-window assumption)
