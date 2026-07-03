# Meta build decompositions (issue #44 iteration 2)

Generated 2026-06-12 (PR #46 review-corrected) from KB guide artifacts
[guide-cited: Maxroll WW Barb guide] + Phil's canonical spec. Hand-pinned.
The REMAINDER column is the product: every entry is a named model gap on
a build with known ladder performance. Conservation rule: every worn
damage-relevant affix appears in selection, worn_mults, or remainder.

## Findings this corpus surfaced

1. **Meta variant 5 runs Tidal on the 2H mace** — independent guide
   confirmation of the Tidal-on-2H tech.
2. **Phil's spec CONTAINS Tidal** (Ring2, internal name legendary_necro_109
   — name-greps missed it; the absence theory is dead). His prior build
   record names 'Tidal Bonebreaker' on the 2H mace, so export-slot-error
   is the economical resolution of the slot contradiction below.
3. **SLOT CONTRADICTION (open):** ring imprints don't double → +4/cap 8;
   the recorded [Phil-tested] anchor is +8/cap 12. The ×25.9 'match' below
   holds only under the flagged universal-2H assumption (ring-correct →
   ×14.5 at 8 stacks). One buff-bar read settles cap, slot, and assumption.
4. **Sescheron's tier 3 = statics (50, 50, 600)** — the 600%[x] Colossal,
   the largest single multiplier in Phil's build, lives in set-tier descs
   as ESCAPED x-mark constants the bracket detector misses (KNOWN_GAPS).
   Set tiers are now named per decomposition with statics visible.
5. **Worn x-mark mults previously mislabeled as remainder now score-listed:**
   Heir of Perdition ×~1.8 flat, Starless ×~1.5, Cremator's conditional
   (4+ Overpower) — the detector's phrase-before-bracket gap is fixed.

## Maxroll WW Barb variant 1 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'berserk': 2, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Sword: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Helm: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Polearm: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x1.60 unconditional; x2.08 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: legendary_generic_009 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: legendary_barb_057 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: legendary_barb_007 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: legendary_barb_022 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: legendary_barb_055 [voted family 'berserk' — outside the winning nucleus; unmodeled here]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 2 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'berserk': 2, 'unstoppable': 1, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Ring: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Sword: legendary_generic_114 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Helm: Helm_Unique_Barb_100 — `Affix_Value_2` = x1.50 [while already Berserk] (voted a non-winning family; x-mark mult (flat))
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - TwoHandedMace: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x3.07 unconditional; x8.99 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Polearm: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 3 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'unstoppable': 1, 'berserk': 1, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Amulet: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x3.46 unconditional; x6.74 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 4 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'unstoppable': 1, 'berserk': 1, 'overpower': 2})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: Ring_Unique_Generic_101 — `Affix_Value_1` = x1.50 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Amulet: Amulet_Unique_Generic_101 — `Affix_Value_1` (voted a non-winning family; x-mark mult (per Overpower))
- worn product: x3.24 unconditional; x6.32 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_AttackSpeed_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_CritChance_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_Luck_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_necro_109 [voted family 'overpower' — outside the winning nucleus; unmodeled here]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 5 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'berserk': 1, 'dustdevils': 1, 'overpower': 1})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: Ring_Unique_Generic_101 — `Affix_Value_1` = x1.50 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x2.00 [while at FULL pool (200)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 200 [pool = base 100 [game-known] + 0 [data]; x2 Melted Heart ('Primary Resource is doubled') [maxroll-desc]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Ring: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x2.70 unconditional; x5.40 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: legendary_generic_036 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: Amulet_Unique_Generic_100 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_Luck_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_Movement_Speed_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_PrimaryStat_Percent_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_ResourceGain_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_AttackSpeed_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_CritChance_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_Luck_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: legendary_barb_011_x2 [voted family 'berserk' — outside the winning nucleus; unmodeled here]
  - TwoHandedMace: legendary_necro_109 [voted family 'overpower' — outside the winning nucleus; unmodeled here]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 6 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'unstoppable': 1, 'berserk': 1, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Amulet: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x3.46 unconditional; x6.74 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 7 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'unstoppable': 1, 'berserk': 1, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Amulet: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x3.46 unconditional; x6.74 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 8 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'unstoppable': 1, 'berserk': 1, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Amulet: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x3.46 unconditional; x6.74 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW Barb variant 9 (DOM-era — floors) (Barbarian)

- nucleus family: **none detected** (votes: {'unstoppable': 1, 'berserk': 1, 'dustdevils': 1})
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring: legendary_generic_063 — `Affix_Value_1` = x1.60 (flat x-mark mult, worn-form raw scoreable)
  - Sword: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.50 [while at FULL pool (100)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 100 [pool = base 100 [game-known] + 0 [data]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
  - Amulet: legendary_barb_006_x2 — `Affix_Value_1` (voted a non-winning family; x-mark mult (flat); SCOPED to 'or Dust Devils' — listed, not multiplied)
- worn product: x3.46 unconditional; x6.74 with condition-gated [100% uptime assumed]
- **unmodeled remainder** (named, never silent):
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: legendary_paladin_085 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring: PassiveRankBonus_Barb_10_Wallop [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedMace: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - TwoHandedSword: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Sword: PassiveRankBonus_Druid_NatureMagic_T2_N2_CrushingEarth [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - skill bar / payload-per-cast: not extracted/empty [outside the model]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Maxroll WW 'Speedfarm Overpower' (JSON-enriched, artifact 16) (Barbarian)

- nucleus family: **overpower** (votes: {'resolve': 4, 'overpower': 7, 'fortify': 1, 'vulnerable': 3, 'unstoppable': 1, 'guardian': 1, 'berserk': 1})
- nucleus package: **×7.0** at 12 stacks [sim-says]
- top sources:
  - `legendary_necro_109` (cap_raiser) +8.00
  - `Tempered_Generic_Overpower_DamagePerStack_Tier3` (additive_payoff) +6.00
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Weapon_Alt_Off: Legendary_Barb_110 — `Affix_Value_1` = x1.03 (flat x-mark mult, worn-form raw scoreable)
  - Weapon_Main: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.90 [while at FULL pool (180)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 180 [pool = base 100 [game-known] + 80 [data]; +50 from active set tiers [maxroll-desc]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Ring1: Ring_Unique_Generic_101 — `Affix_Value_1` = x1.50 (flat x-mark mult, worn-form raw scoreable)
  - Amulet: Amulet_Unique_Generic_101 — `Affix_Value_1` (x-mark mult detected; nucleus-path rejected (per Overpower))
  - Weapon_Off: legendary_druid_049_x2 — `Affix_Value_1*100` = x1.65 [while Fortified] (voted a non-winning family; x-mark mult (flat))
  - Pants: Pants_Unique_Generic_102 — `Affix_Value_1` = x1.20 (voted a non-winning family; x-mark mult (flat))
  - Amulet: S05_BSK_Barbarian_001_x2 — `Affix_Value_1` = x1.20 [while above 50 Primary Resource] (voted a non-winning family; x-mark mult (flat))
- worn product: x3.34 unconditional; x12.55 with condition-gated [100% uptime assumed]
- **build estimate: x23.4** (nucleus x unconditional worn product) [sim-says; named remainder excluded]
- active set-tier mults:
  - Talisman: Sescheron's Fury 2pc ACTIVE: x2.20 (while at or above 100 Fury) [maxroll-desc escaped x-mark]
  - Talisman: Sescheron's Fury 5pc ACTIVE: x7.00 REPLACES lower tier [maxroll-desc escaped x-mark]
- set scenario: x7.00 (generic-scope tiers at full condition uptime [flagged]) — estimate x set scenario = x164
- **unmodeled remainder** (named, never silent):
  - Helm: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Chest: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Alt_Main: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Alt_Off: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Main: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Off: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Pants: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Ring1: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Ring2: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Amulet: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Talisman: Sescheron's Fury 3pc active — no scanned damage mult (scanner scope: escaped + bracket x-marks) [named]
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: S04_Resource_Max_AllClasses [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: S04_Life [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: S04_Resistance_All [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_DamageType_Physical [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_Life_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: X2_Slow_Weapon_Damage_2HPolearm [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: X2_Life_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_Life_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_DamageType_Physical [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_Life_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_DamageType_Physical [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_CritDamage_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_DamageType_Physical_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: S04_CritChance [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_Life [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: X2_Armor_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_Resistance_All [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_SkillRankBonus_Barb_Special_WarCry [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Movement_Speed [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Life [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: Tempered_MovementSpeed_Generic_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_AttackSpeed_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_CritChance_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_Luck_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: Tempered_Generic_LuckyHit_Resource_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: S04_CritChanceJewelry [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: X2_DamageType_Physical [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: S04_Life [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: Tempered_Generic_LuckyHit_Resource_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: S04_CritChance [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: X2_CritDamage_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: X2_DamageType_Physical_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: Tempered_Generic_LuckyHit_Resource_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Talisman: Talisman_Charm_Affix_S05_BSK_Helm_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: Tempered_Generic_ResolveStacks_Tier3 [voted family 'resolve' — outside the winning nucleus; unmodeled here]
  - Chest: legendary_paladin_031 [voted family 'resolve' — outside the winning nucleus; unmodeled here]
  - Amulet: X2_Damage_to_Vulnerable_Greater [voted family 'vulnerable' — outside the winning nucleus; unmodeled here]
  - Boots: legendary_paladin_053_x2 [voted family 'guardian' — outside the winning nucleus; unmodeled here]
  - Ring2: S04_Damage_to_Vulnerable [voted family 'vulnerable' — outside the winning nucleus; unmodeled here]
  - skill bar / payload-per-cast: 6 entries [outside the model — census gaps #2/#5]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Phil's WW Barb — LIVE (Selig + MythicUnique_01 seal) (Barbarian)

- nucleus family: **overpower** (votes: {'overpower': 11, 'berserk': 1})
- nucleus package: **×10.6** at 12 stacks [sim-says]
- top sources:
  - `Tempered_Generic_Overpower_DamagePerStack_Tier3` (additive_payoff) +9.60
  - `legendary_necro_109` (cap_raiser) +8.00
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring2: Ring_Unique_Generic_101 — `Affix_Value_1` = x1.50 (flat x-mark mult, worn-form raw scoreable)
  - Talisman: Talisman_Charm_Affix_1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x2.70 [while at FULL pool (340)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 340 [pool = base 100 [game-known] + 70 [data]; x2 Melted Heart ('Primary Resource is doubled') [maxroll-desc]; +50 from active set tiers [maxroll-desc]; UBERUNIQUE_Resource_Max_AllClasses_Grandfather=20 but d4data formula = flat 10 [spec-vs-data conflict, unexplained]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Weapon_Off: legendary_fireUser_001_x2 — `Affix_Value_1` (x-mark mult detected; nucleus-path rejected (flat; while 4 or more Overpower); SCOPED to 'your Fire Skill Casts' — listed, not multiplied)
  - Amulet: S05_BSK_Barbarian_001_x2 — `Affix_Value_1` = x1.20 [while above 50 Primary Resource] (voted a non-winning family; x-mark mult (flat))
- worn product: x2.70 unconditional; x8.75 with condition-gated [100% uptime assumed]
- **build estimate: x28.6** (nucleus x unconditional worn product) [sim-says; named remainder excluded]
- active set-tier mults:
  - Talisman: Sescheron's Fury 2pc ACTIVE: x2.20 (while at or above 100 Fury) [maxroll-desc escaped x-mark]
  - Talisman: Sescheron's Fury 5pc ACTIVE: x7.00 REPLACES lower tier [maxroll-desc escaped x-mark]
- set scenario: x7.00 (generic-scope tiers at full condition uptime [flagged]) — estimate x set scenario = x200
- **unmodeled remainder** (named, never silent):
  - Helm: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Chest: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Alt_Main: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Alt_Off: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Main: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Off: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Pants: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Ring1: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Ring2: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Amulet: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Talisman: Sescheron's Fury 3pc active — no scanned damage mult (scanner scope: escaped + bracket x-marks) [named]
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: Tempered_Generic_LifeMax_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: Chest_Unique_Generic_127 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_DamageReduction_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_Movement_Speed_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_ResistanceMax_All_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_Resistance_All_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_Life_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_Slow_Weapon_Damage_2HMace [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: 1HSword_Unique_Generic_002 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: UBERUNIQUE_CoreStats_All_Doombringer [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: UBERUNIQUE_FlatLife_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_UBERUNIQUE_Damage_All [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_UBERUNIQUE_SkillRankBonus_AllSkills [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_Life_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_Fast_Weapon_Damage_1HSword [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Barb_001_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: S04_CritChance [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: S04_SkillRankBonus_Barb_Core_Whirlwind [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_CritDamage_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: legendary_generic_117 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_Life [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_Resource_Per_Second_Fury [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: X2_Armor_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Life [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Movement_Speed [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Resource_Per_Second_Fury [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: Tempered_MovementSpeed_Generic_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: legendary_generic_135_x2 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: S04_CritChanceJewelry [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: S04_ResourceGain [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: UBERUNIQUE_AttackSpeed_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: UBERUNIQUE_CritChance_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: UBERUNIQUE_Luck_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: Amulet_Unique_Generic_100 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_Luck_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_Movement_Speed_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_PrimaryStat_Percent_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: UBERUNIQUE_ResourceGain_MeltedHeartofSelig [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Talisman_Seal: Talisman_SealAffix_Ancestral_01 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Talisman_Seal: Talisman_SealAffix_AdditionalCharmSlot [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Talisman_Seal: Talisman_SealAffix_Normal_CritChance [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - nucleus-rejected: legendary_generic_123_x2: charm semantics unestablished — per-stack is calibrated for Banished Lord only [KG-7.6], no desc shape is registered, and no x-marked per-stack mult matches this family
  - skill bar / payload-per-cast: 6 entries [outside the model — census gaps #2/#5]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]

## Phil's WW Barb — Banished era (archived; KG-7.6 anchor) (Barbarian)

- nucleus family: **overpower** (votes: {'overpower': 11, 'berserk': 1, 'vulnerable': 1})
- nucleus package: **×25.9** at 12 stacks [sim-says]
- top sources:
  - `Tempered_Generic_Overpower_DamagePerStack_Tier3` (additive_payoff) +9.60
  - `legendary_necro_109` (cap_raiser) +8.00
  - `Talisman_Charm_Affix_Amulet_Unique_Generic_101` (per_stack_mult) +1.44
- worn x-mark mults outside the nucleus:
  - Helm: Helm_Unique_Generic_004 — `Affix_Value_1` = x1.80 (flat x-mark mult, worn-form raw scoreable)
  - Ring1: Ring_Unique_Generic_101 — `Affix_Value_1` = x1.50 (flat x-mark mult, worn-form raw scoreable)
  - Weapon_Main: 1HSword_Unique_Barb_101 — `Affix_Value_1*100` = x1.90 [while at FULL pool (179)] (per point of Fury — resource/condition pool unmodeled; listed; per-resource: max-roll coeff x actual pool 179 [pool = base 100 [game-known] + 79 [data]; +50 from active set tiers [maxroll-desc]; UBERUNIQUE_Resource_Max_AllClasses_Grandfather=29 but d4data formula = flat 10 [spec-vs-data conflict, unexplained]; gear-only; talent/paragon Max-resource raises unmodeled] — CEILING, current-resource uptime flagged)
  - Amulet: legendary_fireUser_001_x2 — `Affix_Value_1` (x-mark mult detected; nucleus-path rejected (flat; while 4 or more Overpower); SCOPED to 'your Fire Skill Casts' — listed, not multiplied)
  - Boots: S05_BSK_Barbarian_001 — `Affix_Value_1` = x1.30 [while above 50 Fury] (voted a non-winning family; x-mark mult (flat))
- worn product: x2.70 unconditional; x6.65 with condition-gated [100% uptime assumed]
- **build estimate: x69.8** (nucleus x unconditional worn product) [sim-says; named remainder excluded]
- active set-tier mults:
  - Talisman: Sescheron's Fury 2pc ACTIVE: x2.20 (while at or above 100 Fury) [maxroll-desc escaped x-mark]
  - Talisman: Sescheron's Fury 5pc ACTIVE: x7.00 REPLACES lower tier [maxroll-desc escaped x-mark]
- set scenario: x7.00 (generic-scope tiers at full condition uptime [flagged]) — estimate x set scenario = x489
- **unmodeled remainder** (named, never silent):
  - Chest: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Pants: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Amulet: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Ring1: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Ring2: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Off: 1 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Alt_Main: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Weapon_Alt_Off: 2 gem/rune socket(s) [gems + runewords unmodeled]
  - Talisman: Sescheron's Fury 3pc active — no scanned damage mult (scanner scope: escaped + bracket x-marks) [named]
  - Helm: UBERUNIQUE_CritChance_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Luck_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_Movement_Speed_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_HeirOfPerdition [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Helm: Tempered_Generic_Armor_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: Chest_Unique_Generic_127 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_DamageReduction_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_Movement_Speed_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_ResistanceMax_All_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: UBERUNIQUE_Resistance_All_TyraelsMight [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Chest: Tempered_Generic_LifeMax_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: Gloves_Unique_Generic_002 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: S04_Luck [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_CritDamage_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Gloves: X2_DamageType_Fire_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: legendary_generic_117 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_Resource_Per_Second_Fury [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: X2_Armor_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: S04_LifeRegen_Lesser [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Pants: Tempered_Generic_Armor_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Armor [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Movement_Speed [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: S04_Resource_Per_Second_Fury [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Boots: Tempered_MovementSpeed_Generic_Tier3 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: X2_CritDamage_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: X2_DamageType_Fire_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Amulet: S04_CritChance [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_AttackSpeed_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_CritChance_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_Luck_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring1: UBERUNIQUE_SkillRankBonus_Generic_Category_Core_RingofStarlessSkies [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: S04_CoreStat_Strength [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: X2_Damage_DoT_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: X2_DamageType_Fire [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_Fast_Weapon_Damage_1HSword [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: S04_LifeOnKill [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Main: X2_DamageType_Fire [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: legendary_generic_channeling [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_DamageType_Fire [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Off: X2_VeryFast_Weapon_Damage_1HFlail [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: legendary_barb_limitless_rage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_CoreStat_Strength_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: S04_CritDamage [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: X2_DamageType_Fire_Greater [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Main: S04_LifeMax [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: 2HSword_Unique_Generic_001 [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: Indestructible [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_CoreStats_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_Damage_All_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_FlatLife_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Weapon_Alt_Off: UBERUNIQUE_Resource_Max_AllClasses_Grandfather [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Seal: Talisman_SealAffix_Normal_CoreStat_StrengthPercent [no graph component, no desc shape — stat line / defensive / unmodeled mechanic]
  - Ring2: X2_Damage_to_Vulnerable_Greater [voted family 'vulnerable' — outside the winning nucleus; unmodeled here]
  - skill bar / payload-per-cast: 6 entries [outside the model — census gaps #2/#5]
  - paragon boards: not extracted/empty [outside the model]
  - glyphs: not extracted/empty [outside the model]
