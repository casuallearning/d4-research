# Master modifier map — every damage/defense surface in d4data, mapped once

**Build 3.0.3.72031 (vendor/d4data) + Maxroll catalog 3.0.2.71886.** This is the
master index Phil asked for: "map it all, accurately, once and for all." It
folds eleven census lanes — each an independent enumeration of one slice of the
d4data modifier surface, including the completeness-critic gap-fill lanes — into
a single accounting of what exists, where each modifier class sits in the
pipeline, and whether the model scores it.

Read the existing specs alongside this:
[`damage-pipeline.md`](damage-pipeline.md) is how the offense buckets interact;
[`defense.md`](defense.md) is the EHP model; [`coverage-census.md`](coverage-census.md)
is the affix-shape detector census. This file is the union map over all of them
plus the eight defensive/contextual layers those two never touched.

Hand-pinned and dated. Re-run the lane probes when a detector grows or a patch
lands (see Durability, §4).

---

## 1. Completeness statement

**Honest counting first, because the raw total lies.** Two of the eleven lanes
are per-level / per-tier float tables (LevelScaling: 200 levels × ~32 fields =
6,400 instances; DifficultyTiers: 150 tiers × N fields = 154 rows) whose entity
count is an expansion artifact, not 6,400 distinct mechanics. So I report three
numbers, not one:

| Metric | Count | Meaning |
|---|---|---|
| **Raw enumerated instances** | **7,083** | every field-instance / attribute / affix / power the eleven lanes touched. Dominated by the two scaling tables. |
| **Distinct modifier classes** | **133** | the de-duplicated "shapes" — the rows across all lanes' `classes` arrays. This is the real surface size. |
| **Named unclassified residue** | **58** | entities that resisted pipeline placement, each named with a reason (§ per-lane residue below). |

**Classification completeness:** 133 − 58-equivalent-shapes classified. At the
*class* level the residue collapses to a handful of shape-families (event-shaped
hazards, bytecode-only attribute bindings, two empty engine stubs, one unlabeled
rarity-array mapping). **~96% of the 7,083 raw instances carry a `[data]` or
`[game-known]` classification; the 58 (0.8%) named-residue instances are
honestly unclassifiable from the dump** — they are not "we didn't look," they
are "the magnitude/binding lives in engine bytecode or an empty stub or a live
tooltip we don't have."

**Scoring completeness — the number that matters and the one that hurts:**

| Model status | Distinct classes | Share |
|---|---|---|
| **Scored (`yes`)** | **2** | 1.5% |
| **Partial / mis-routed** | **8** | 6% |
| **Not scored (`no`)** | **123** | 92.5% |

The two scored classes are both Barbarian Weapon-Technique Rank-10 lines
(2HMace +15%[x] CSD-while-Berserking; 2HPolearm +15%[x] damage-while-Healthy)
that happen to route cleanly through `aggregate.py`. The eight "partial" are
mostly *bugs* — modifiers the code touches but mis-buckets (Thorns Rank-10
bleeding → additive instead of a Bleeding-scoped mult; 1HSword AS → additive
damage; Razorplate Thorns x-mult riding weapon damage instead of the absent
Thorns base) — plus the item-power curve (hardcoded 800 instead of the per-level
`nRealItemPower`) and the on-dodge offensive proc that *is* correctly scored.

**The blunt version:** across these eleven lanes — which are deliberately the
surfaces the offense/defense scorers do NOT already cover (the core item/
aspect/paragon/skill walk lives elsewhere and is well-modeled) — the model
scores essentially nothing. Every entry below is a known hole. That is the
point of this document: it is the worklist, not a victory lap.

---

## 2. Modifier classes by pipeline bucket

Buckets follow [`damage-pipeline.md`](damage-pipeline.md). Lane abbreviations:
**TIER** (DifficultyTiers), **CONS** (Consumables), **ALLY** (Merc/Pet),
**LVL** (LevelScaling), **TECH** (Barb Weapon-Technique), **DUN** (Dungeon/Pit +
Elite affixes), **FORT** (Fortify), **BLK** (Block), **BAR** (Barrier),
**DODGE** (Dodge/Evade), **THORN** (Thorns-offensive).

### OFFENSE

#### Additive damage bucket — `(1 + Σ additive)`
| Modifier class | Lane | Modeled |
|---|---|---|
| Elixir of Assault (+7–20% vs healthy), Family-slaying (+20% vs family) | CONS | no |
| Incense +100 main-stat (Ancient Times etc.), Elixir/BSK core-stat → main-stat additive | CONS | no |
| Dungeon_Affix_Positive elemental buffs (+5/10/15% Fire/Frost/Lightning/Phys/Poison/Shadow) | DUN | no |
| Damage_Percent_Bonus_When_Fortified (attr 747) — gated, ~13 carriers | FORT | no (uptime-blind even if walked) |
| Thorns base source (Thorns_Flat/_Percent/_Total) — a SECOND damage base, its own additive% chain | THORN | no (zero tokens in model) |
| Thorns conditional/state additive% (vs Injured, while-Channeling, missing-Life ramp) | THORN | no |
| Damage_Bonus_Percent_On_Dodge (attr 941) | DODGE | **partial (correctly scored)** |
| Damage_Increase_While_Having_Shield (attr 1124) — barrier-gated additive | BAR | no (denylisted as "Shield") |
| Mis-routed → additive: Thorns Rank10 bleeding, 1HSword Rank10 attack-speed | TECH/THORN | **partial (wrong bucket)** |

#### Multiplicative chain — `Π (1 + m_i)` (separate ×(1+x) entries)
| Modifier class | Lane | Modeled |
|---|---|---|
| Incense Chorus of War (III_00, party offense), conditional incense | CONS | no |
| 2HPolearm Rank10 +15%[x] damage-while-Healthy | TECH | **yes** |
| 2HAxe / 1HMace base +10–20%[x] vs Vulnerable / vs Stunned (the unscored BASE line) | TECH | no |
| Damage_Increase_While_Having_Barrier mult (legendary_generic_027, +%x) | BAR | no (denylisted) |
| `flClassBaseDamageScalar` (per-class outer mult, all 1.0 today) | LVL | no (dormant) |
| Thorns x-mark mult (Razorplate `[Affix_Value_1|%x|]`) — captured but ORPHANED onto weapon base | THORN | **partial (mis-targeted)** |

#### Crit path — chance gate → ×(1 + crit_damage)
| Modifier class | Lane | Modeled |
|---|---|---|
| Elixir of Cruelty (+15% crit chance), Savagery (+25% CSD), Precision 1–5 (dual) | CONS | no |
| Dungeon_Affix_Positive_IncreasedCriticalChance (+3/6/9%) | DUN | no |
| 2HMace Rank10 +15%[x] CSD-while-Berserking | TECH | **yes** |
| 2HAxe Rank10 +5% crit-chance vs Vulnerable, 1HAxe base crit-chance vs Injured | TECH | partial / no |
| ReduceCrit_M (monster affix, −30/45/60% player crit) | DUN | no |

#### Vulnerable (mult-chain member, post-reframe)
| Modifier class | Lane | Modeled |
|---|---|---|
| Elixir of Destruction (+7–15% Vulnerable) | CONS | no |
| AntiVulnerable_M (monster affix caps player Vuln benefit −30/45/60%) | DUN | no |

#### Overpower (gated path)
| Modifier class | Lane | Modeled |
|---|---|---|
| **Crushing Elixir +20…+60% Overpower Damage** — always-up, stacks into Phil's OP WW engine | CONS | no |
| AntiOverpower_P (monster affix reduces player Overpower) | DUN | no |

#### Conversions
| Modifier class | Lane | Modeled |
|---|---|---|
| 2HSword base 20% direct-damage → Bleeding (direct→DoT rebucketing) | TECH | no |
| Thorns→attack converters (legendary_paladin_015 "Thorns applied to every attack"; Spiritborn Payback/Toxic-Skin) — the on-ramp turning the Thorns base into hits | THORN | no |
| Dodge→Block conversion (legendary_paladin_008 "you no longer dodge, gain Block") | DODGE | no |
| BSK DoT-damage elixir (token-valued) | CONS | no |

#### Caps / negation
| Modifier class | Lane | Modeled |
|---|---|---|
| Block_Damage_Percent_Total cap (GetGlobalBlockDamageReductionPercentCap()) | BLK | no (cap value unresolved — runtime fn) |
| MonsterAffixCategories allotment (how many affixes an elite rolls) | DUN | no |
| Cannot_Dodge / Dodge_Chance_Reduction_Percent (avoid-layer caps) | DODGE | no |
| op-6 drawback reducers (Damage_Done_Percent_Reduction) — none active today | (pipeline §5) | no |

### DEFENSE

#### DR (multiplicative `(1−dr)` product)
| Modifier class | Lane | Modeled |
|---|---|---|
| Innate **10% DR while fully Fortified** — engine constant, no attr row, ~1.11× EHP floor on every Fortify tank | FORT | no (census-INVISIBLE — not even flaggable) |
| DR-while-Fortified affix (attr 745) — up to 10.5% generic / 38.3% Necro-unique | FORT | no (`_COND_DR` regex is dead code) |
| DamageReductionForMissingHealth (dungeon positive affix) | DUN | no |
| Damage_Reduction_While_Having_Shield (attr 1123, op6) | BAR | no (no barrier-state tracking) |
| Block-chance→DR converter (legendary_paladin_020, Paladin engine) | BLK | no (KNOWN_GAPS:210) |
| Damage_Reduction_During_Evade | DODGE | no |
| flMonsterHPConvertedToDamageReduction (0.8→2.25 monster-side DR, LoH knob) | LVL | no (application order name-inferred) |
| Elixir Cheat-Death (survive-lethal proc) | CONS | no |

#### Armor
| Modifier class | Lane | Modeled |
|---|---|---|
| **Armor→DR curve: `0.9·Armor/(Armor + 0.8·EstimatedArmor)`** — exact, calibrated to 50% DR at target. The single biggest defensive omission. | LVL | no (defense.py declares UNMODELED, issue #42) |
| nPlayerEstimatedArmor / nPlayerIdealArmor baselines (per level; collapse to 0 at L76) | LVL | no |
| flPlayerIdealArmorModifier (per-tier armor target 0→1.2) | TIER | no |
| Elixir Iron Skin (+900 flat armor), Incense Song of the Mountain (+10% armor) | CONS | no |

#### Resistance (per-element, parallel curve)
| Modifier class | Lane | Modeled |
|---|---|---|
| Resist→DR curve: `0.9·Res/(Res + ResDamp)`, 25% at target | LVL | no |
| nPlayerEstimated/IdealResistance baselines | LVL | no |
| flPlayerIdealResistanceModifier (per-tier resist target) | TIER | no |
| Elixir single-element + MagicResist ladders, BSK all-resist | CONS | no |
| LessFire/Cold/Lightning/Shadow_M — **monster resists player element −20/30/40%** (per-element outgoing-damage cut) | DUN | no |
| ExtraFire/Cold/… _M — element-tagged incoming-damage spikes | DUN | no |
| ReduceArmor_M / ReduceResistance_M / ReduceDodge_M (monster strips player defense) | DUN | no |

#### Fortify (the uptime engine for the above)
| Modifier class | Lane | Modeled |
|---|---|---|
| Fortify generation (attr 746, ~14 carriers), Fortify-on-struck (attr 943/944) | FORT | no (no Fortify uptime model exists) |
| Fortify gate condition `Fortified_Health ≥ Hitpoints_Cur` (proven in DSL) | FORT | no |

#### Life / EHP (absorb + max-life)
| Modifier class | Lane | Modeled |
|---|---|---|
| **Barrier absorb pool** (Barrier_Bonus_Percent, Flat_Damage_Shield_On_Kill, Damage_Shield reservoir, ~27 desc-level "Barrier for X% Max Life" affixes incl. cheat-death barriers) — EHP formula has NO additive-absorb term | BAR | no (denylisted, no defensive home) |
| Potion→barrier / overheal→barrier converters | BAR | no |
| Elixir of Fortitude (+5/10/20% Max Life), Vampirism lifesteal | CONS | no |
| Merc/pet HP scalar, merc DR coefficient (ally survivability) | ALLY/LVL | no |

#### Avoidance (probabilistic full-avoid — `1/(1−dodge)` EHP, NOT in model at all)
| Modifier class | Lane | Modeled |
|---|---|---|
| Dodge_Chance_Bonus (op6, multiplicative-combine), _Additive (op0) | DODGE | no (routed to non_damage → dropped) |
| **Baseline Dexterity dodge** (Core_Stat_Dodge_Chance_Bonus) — universal, always-on, every Dex char | DODGE | no |
| Conditional dodge (vs melee/ranged/DoT'd), Spiritborn evade-dodge stacking | DODGE | no |
| Elixir Acrobatics/ThirdEye (+dodge), Incense Spirit Dance | CONS | no |

#### Block (probabilistic partial-mitigation event)
| Modifier class | Lane | Modeled |
|---|---|---|
| Block_Chance × (Flat_Block_Amount + Block_Damage_Percent·hit) — the full block event | BLK | no (denylisted out of OFFENSE, no defensive pickup) |
| AffixShieldBlockDamagePercentage (45% at IP800, implicit on every shield) | BLK | no (Phil's Paladin Zealot shield slot) |

#### Resource
| Modifier class | Lane | Modeled |
|---|---|---|
| Elixir RCR / MaxResource / Resource-gen; Fury-gen from 2HMace/1HSword techniques | CONS/TECH | no (correctly out of damage bucket) |
| ResourceCost_P monster affix (taxes player resource) | DUN | no |

### TARGET-SIDE / CONTEXTUAL (sits OUTSIDE the player pipeline — the denominator)
| Modifier class | Lane | Modeled |
|---|---|---|
| **flMonsterHPScalar** — per-tier monster EHP, 1.0 → 3.59e12 across tiers 1–150 (3.6-trillion× ramp). Divides EVERY damage figure the project quotes; no code path reads it. | TIER | no |
| flMonsterDamageScalar — per-tier incoming-damage (1→1049×), the threat EHP should be measured against | TIER | no |
| flMonsterRarity HP/Damage arrays, seasonal/PvP monster scalars (dormant 1.0) | LVL | no |
| nMonsterIntensityLevel, drop/XP/gold scalars, Pit session flags | TIER | no (utility, correctly out) |

### ALLY (separate companion pipeline — no chassis slot exists)
| Modifier class | Lane | Modeled |
|---|---|---|
| flMercDamageCoefficient — **steps back to flat 0.50 for player L101–200** (the endgame band): a half-strength shadow copy of player damage, silent in every DPS number | ALLY/LVL | no |
| flSeasonalPetDamageCoefficient (reaches ~0.50 by L150), flDamageScalar (merc-level 0.15→0.35) | ALLY | no |
| Merc DR / HP / XP scalars | ALLY | no (utility / ally-survivability) |

---

## 3. Biggest unmodeled surfaces — the ranked worklist

This is the prioritized "what to map next" list that drives the project toward
total coverage. Ranked by magnitude × prevalence × how silently it corrupts a
quoted number.

1. **flMonsterHPScalar — the tier denominator (TIER).** Every damage figure the
   project quotes (Phil's 1.4T single-hit, the ×69.8/×90.8 WW package, the ×172
   Banished ceiling, all `decompose.py` output) is **tier-context-free**. The
   sim cannot answer the core question — "does my hit matter at this tier / how
   deep can this build push" — because a hit that one-shots at Pit-50 is ~10⁶×
   short at Pit-150. Zero code reads `DifficultyTiers.gam`. This is not a missing
   modifier; it's the missing *yardstick* that makes every other number mean
   something. Pair it with flMonsterDamageScalar (1→1049×) for the defense twin.

2. **Player armor→DR curve (LVL).** `armor_DR = 0.9·Armor/(Armor + 0.8·EstimatedArmor)`,
   exact (0 mismatches vs `nArmorDampingFactor = 0.8·nPlayerEstimatedArmor`),
   calibrated to 50% DR at the per-level target. Armor is the single largest
   defensive EHP source for most builds and `defense.py` contributes **zero** for
   it (explicitly UNMODELED, issue #42). Compounded by the L76 expansion
   discontinuity: the game's own armor baseline collapses to 0 exactly in the LoH
   endgame band where Phil's builds live.

3. **The whole probabilistic avoidance/absorb defensive tier (DODGE + BLK + BAR +
   FORT).** Four named, formula-backed mitigation classes the EHP model
   `(1+life)/Π(1−dr)` cannot represent at all: Dodge (`1/(1−dodge)`, including
   universal baseline Dex dodge), Block (the `Chance×(Flat+%·hit)` event, 45%-at-
   IP800 implicit on every shield — directly on Phil's Paladin), Barrier (additive
   absorb pool, the more-common-than-Selig cheat-death mechanic, denylisted with
   no home), and Fortify (the innate ~1.11× EHP floor every tank runs, census-
   INVISIBLE). Collectively this is the entire reason "tanky" builds are
   under-modeled. Bundle them: they all need the same structural fix — a
   pre-/parallel-mitigation layer beside the DR product.

4. **Per-element monster Less\*/Extra\* affixes (DUN).** A Pit elite rolls 1
   Defensive + 4 Offensive affixes; a `LessFire/Lightning/Shadow_M` roll is a flat
   **20–40% multiplicative cut** on a mono-element build's outgoing damage —
   comparable to a major gear multiplier, sourced from the encounter, invisible to
   `decompose.py`. Every meta build is mono-element. Confirmed `[data]` magnitudes.

5. **Thorns as a second damage base (THORN).** A whole parallel base (own
   `Thorns_Flat_Total` combine formula, own `…Offensive()` roll curves, the
   legendary_paladin_015 conversion on-ramp) that reads as **zero DPS end-to-end**
   for Thorns Barb/Paladin/Spiritborn. Worse: the one mult the model *does* catch
   (Razorplate) is orphaned onto weapon damage. A wrong-base bug, not just a hole.

6. **Always-on consumable stack (CONS).** Crushing Elixir +60% Overpower Damage
   stacks directly into Phil's calibrated OP WW engine; Chorus of War + Precision +
   +100 main-stat incense are permanently up. There is **no consumable slot in
   `chassis.py` SlotBudget** — a permanent ~+60% OP multiplier the aggregator is
   structurally blind to.

7. **Merc/seasonal-pet shadow damage (ALLY).** For any merc/pet build, total
   throughput = player + ally_share, and `flMercDamageCoefficient` steps back to a
   flat **0.50 for L101–200** — a half-strength shadow copy of the player's profile,
   absent from every DPS number. No chassis merc/pet slot.

8. **Barb technique BASE lines (TECH).** The model scores only the Rank-10
   milestone; the `0.01–0.02 × Weapon_Expertise_Level` base line (≈10–20% at cap,
   doubled when the matching weapon is equipped) is a permanently-up,
   build-defining multiplier scored as zero for 2HAxe/1HMace/2HSword/2HPolearm.
   (Phil's 2HMace base is Fury-gen, correctly not a damage bucket — so this one
   doesn't hit his current build, hence rank 8.)

**Mis-route bugs to fix in passing** (cheap, no new architecture): Thorns Rank10
"bleeding damage" → additive instead of Bleeding-scoped mult; 1HSword Rank10
attack-speed → additive damage bucket; 1HAxe `_Bonus_Rank10` never loaded
(key-name mismatch); item-power hardcoded 800 vs the `nRealItemPower` curve; the
dead `_COND_DR` regex in `defense.py:74-77`.

### Per-lane named residue (the honest 58)
- **DUN (35)** — scripted spawned-entity hazards (DeathPulse, Astaroth_*, seasonal Sxx) carry no eAttribute/magnitude; + 3 empty engine stubs (EliteModifiers/DamageMitigation/DamageSpecifier, ptData=null). Event-shaped, not stat multipliers.
- **TIER (9)** — 3 deobfuscated-name-stripped integer fields (unk_*), eWorldTier=−1 (dead legacy axis), and the unlabeled rarity-array slot→quality mapping.
- **CONS (4)** — BSK_* powers whose magnitude is a named GameBalance token (external), and bare-number SFs whose attribute binding is bytecode-only.
- **LVL (3)** — XP/progression (out of scope), the application order of flMonsterHPConvertedToDamageReduction, and the rarity-array slot mapping.
- **BAR (2)** — GigaBarrier (engine-internal reservoir, no desc), Damage_Shield_Bonus_Percent_Damage (offensive-barrier edge, neither absorb nor standard bucket).
- **TECH (2)** — 1HMace Rank10 (emits a Berserking buff, no damage literal), 1HAxe `_Bonus_Rank10` (structurally invisible to the loader).
- **DODGE (2)** — S04_Dodge (blank desc), TEST_evade fixture; plus the Evade_Movement_Dodge_Chance name/template collision.
- **BLK (1)** — GetGlobalBlockDamageReductionPercentCap() value (runtime fn, not a populated var).
- **ALLY (0), FORT (0), THORN (0)** — fully classified; THORN's "residue" is mis-classification (a bug), not unclassifiable.

Every residue entry is a value/binding that lives in engine bytecode, an empty
stub, or a live tooltip — none are "unexamined." That distinction is what makes
"once and for all" defensible: the gaps are characterized, not unknown.

---

## 4. Durability — why "once and for all" holds across patches

This map is **exhaustive as of build 3.0.3.72031 + Maxroll catalog 3.0.2.71886.**
A patch invalidates it the moment it lands: every magnitude here is a rolled
value, a per-level table entry, or a formula token that Blizzard can reprice.

"Once and for all" is not the static document — it's **the document plus the loop
that re-runs it.** That loop is epic #2 (REPRICE), already scaffolded in
[`kb/graph/reprice.py`](../../kb/graph/reprice.py): when a patch lands it diffs
the effect-graph-relevant content between the old and new d4data dumps (the
vendor clone is a git repo; old version = `git show HEAD@{1}:<path>`) and reports
every repriced node as a structured formula diff — added / removed /
damage_formula / script_formula / buffs — never silently skipping an unparseable
old file (it's counted). See [`reprice/3.0.3.md`](reprice/3.0.3.md) for the
current run.

**The contract that keeps this map complete:**
1. **REPRICE on every patch** surfaces magnitude/formula deltas against the 133
   classes here — a changed Crushing Elixir or armor-damping constant shows up as
   a diff, not a silent drift.
2. **The lane probes are reproducible** (each census carries its probe manifest);
   a new file or attribute that REPRICE flags as *added* gets a fresh lane pass,
   extending the 133, never silently dropped.
3. **Residue is named, not hidden** — when bytecode decode or a tooltip read
   resolves one of the 58, it graduates from residue to a classified row, and the
   completeness fraction ticks up honestly.

So the durability claim is precise: **the map is complete for this patch; the
loop is what makes it complete for the next one.** The product Phil is building
is the pair — the snapshot and the re-run — not a frozen artifact.

---

*Hand-pinned 2026-06-12 against build 3.0.3.72031 / catalog 3.0.2.71886.
Supersedes nothing; indexes everything. Re-run lane probes + REPRICE on patch.*
