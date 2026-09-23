# Fire Whirlwind Barbarian — proposed build (2026-09-23)

**Status:** proposal. Sim-priced relative deltas plus one hand-priced layer. Not playtested. **Validation is inconclusive.**
- `d4_validate_build` was run against a d4data checkout at commit dated 2026-09-16. It returned the **same 17 errors** for `phil_ww_barb` and for this spec, so the Overheating swap added none.
- The error set itself isn't credible for this snapshot. It reports Barb-only Gohr's Devastating Grips as "allowed: Necromancer" and Strength affixes as Necro/Spiritborn-only, which points to a class-index shift in the newer d4data (see ledger `class-index-order`).
- The validator also crashes on `{affix_id, values}` affix dicts; it had to be fed bare IDs.
- Overheating's pants legality was checked by hand (catalog `itemLabels` + wowhead).
**Spec:** `kb/builds/specs/fire_ww_barb_proposed.json` (load with `d4_load_build_spec("fire_ww_barb_proposed")`)
**Catalog:** Maxroll `data.min.json` 3.1.3.73224, synced 2026-09-23. Live season is S15 [web: maxroll WW guide, updated 2026-09-22].

## What makes Whirlwind fire

- The **Bursting** Whirlwind upgrade (`Barb_Mod_Whirlwind_UpgradeB`, skill-tree node 397, mod 2686060810) reads: "Whirlwind also explodes, dealing Fire damage and inflicting Burning damage … Whirlwind now deals Fire damage." Its mod tags include `Damage_Override_Fire` [data: maxroll catalog `skills.Barbarian_Whirlwind.mods`, `skillTreeRewards`].
- `phil_ww_barb` already takes node 397 at rank 1 [data: spec `profile_skill_tree_data`]. So the existing spec **is** a fire WW build. `meta-baseline.md` calls it "physical WW" and prices Cremator's as dead weight there. That sentence conflicts with the spec. This doc does not resolve which one is stale.
- Gohr's Devastating Grips no longer has the fire explosion. The current text is "Whirlwind deals [75–90]% increased damage and pulls enemies to you every 2 seconds" [data: `Gloves_Unique_Barb_001_x2`; web: fextralife Gohr's page]. The only fire-conversion source is Bursting.

## The build

The chassis is `phil_ww_barb` unchanged except for one slot.

| Slot | Choice | Why |
|---|---|---|
| Skills | Rallying Cry, Whirlwind (Bursting), Challenging Shout, War Cry, Wrath of the Berserker, Iron Skin | unchanged |
| Helm | Heir of Perdition | kept: beats Ugly Bastard Helm (see below) |
| Chest | Tyrael's Might | unchanged |
| Weapons | `1HSword_Unique_Generic_002` (catalog name El'Druin; the spec's affixes are Doombringer-named) + Obsidian Blade with Cremator's; arsenal: Bonebreaker with `legendary_necro_109` (max OP while Fortified) + The Grandfather | unchanged |
| Gloves | Gohr's Devastating Grips | unchanged |
| **Pants** | **Overheating Aspect** (`legendary_burningUser_001_x2`) replaces `legendary_generic_117` (armor aspect) | the one fire-specific change |
| Boots | `legendary_generic_123_x2` (OP every 6s) | kept: it is an OP engine |
| Rings | Ring of Starless Skies + `legendary_generic_135_x2` (channeling [x]) | unchanged |
| Amulet | Melted Heart of Selig | unchanged |
| Talisman | Sescheron's Fury 5/5 + Ramaladni's Magnum Opus charm | unchanged |

### Overheating Aspect

- Text: "Slain Burning enemies have a 10% chance to grant Overpower. Your Fire damage is increased by [15–20]%[x]" [data: desc + `15+(CurrentLegendaryRank()-1)*0.5`; web: wowhead aspect 2574616 gives the 15–20 range].
- Slots: helm, chest, gloves, pants, boots, amulet, shield. Not weapons or rings [data: `itemLabels`; web: wowhead]. On this chassis, pants is the only slot that isn't a unique or an OP engine.
- **Pricing:** ×1.20 at max roll on Whirlwind damage, since Bursting WW deals all of its damage as Fire. This is **hand-priced** [synthesized]. The aggregator reads the affix as `unclassified` and prices it at ×1.00, so its sim total equals the baseline (KNOWN_GAPS, 2026-09-23 entry).
- **Cost:** the armor from `legendary_generic_117`. This is not modeled; `simulate_build` has no defense lane.
- The "10% chance to grant Overpower on Burning kills" part is a clear-speed OP engine. It is **not** counted toward bossing (claims discipline: a max-stack ceiling needs a named engine, and a kill-proc engine does nothing on a single target).

### Rejected: Ugly Bastard Helm

"While Wrath of the Berserker is active, you deal [45–60]%[x] increased Fire damage" [data: `Helm_Unique_Barb_101_x2`; web: wowhead item 1788901].

- Swapping Heir of Perdition for it at a max 60% roll priced at **×0.897** vs baseline [sim-says: `simulate_build`, `target_overpower=True`, `skill_coefficient=3.54`].
- That figure is optimistic for Ugly Bastard in two ways:
  - It assumes 100% Wrath uptime.
  - It does not count the Core skill ranks Heir provides, which feed the WW coefficient.
- No current guide found uses Ugly Bastard with WW [web: maxroll S15 WW guide, diablobytes S14 WW guide].

## Sim numbers

All numbers use the scenario `target_overpower=True`, `skill_coefficient=3.54`. They are relative only. The sim's absolute calibration is still open (epic #1; last honest figure: 3.3× short of the 1.4T anchor).

| Variant | Sim total | vs baseline |
|---|---|---|
| `phil_ww_barb` (baseline) | 421,508 | 1.000 |
| Pants → Overheating (sim) | 421,508 | 1.000 (affix unclassified) |
| Pants → Overheating (hand-priced ×1.20) | ~505,800 | **~1.20** [synthesized] |
| Helm → Ugly Bastard (60% roll) | 378,200 | 0.897 |

## Open question that decides the build's ceiling: does Cremator's apply?

Cremator's reads: "While you have 4 or more Overpower, your Fire **Skill Casts** deal X%[x] increased damage." It resolves to scope `skill_tag:Skill_Fire` (see `docs/effect-graph/builds/barbarian.md`).

- Whirlwind's catalog tags are `Skill_Channeled`, `Skill_Whirlwind`, `Skill_Martial`.
- The Bursting mod's tags are `Search_Damage`, `Search_Fire`, `Damage_Override_Fire`, `Search_Burn`.
- So Bursting changes Whirlwind's **damage type**. The catalog does not show it adding a Fire **skill tag** [data: maxroll catalog].

The repo's two models already disagree on this:
- The effect-graph decompose path treats WW as base-Physical and gates Cremator's **out** (ledger `scope-fold-2c-conservative-separation-2026-06-16`).
- The `simulate_build` aggregator prices Cremator's **in** at +55%[x] on this build. If the aspect gates on the skill tag, the true figure is ×1.00, and both baseline and proposal drop by ×0.645.

- No web source settles it. Wowhead, fextralife and maxroll all state the text without a ruling, and the only forum thread is about Warlock OP timing [web].
- Verified from data only: the tag layout above. Not verified: how the game resolves "Fire Skill Casts".

**In-game test:** use a training dummy with OP ≥ 4 and Bursting WW. Compare crit ticks with Cremator's equipped and swapped for any non-damage aspect.
- If the damage drops by roughly the Cremator's roll, it applies.
- If nothing changes, it doesn't. In that case its offhand slot is free, and Overheating is not legal there (weapon). An offensive weapon aspect replaces it; this doc doesn't price that follow-up.

## Where this sits against the meta

The S15 Maxroll endgame WW guide runs **Tornado** (Dust Devils), not Bursting. Its core is Gohr's, Ramaladni's, Tibault's Will, Grandfather and Tuskhelm, with the Anger Management, Channeling, Crushing, Heavenly Strength and Heavy Hitting aspects [web: maxroll, 2026-09-22]. No current top-site guide runs fire/Bursting WW [web].

The fire route's case rests on three [x] layers the physical route can't use:
- Overheating (×1.20)
- Challenging Shout's +20%[x] vs Burning, which the sim applies unconditionally (KNOWN_GAPS)
- Cremator's, if it applies

No head-to-head against the Tornado meta was run. The sim doesn't gate its fire assumptions on node 397, so a Tornado variant of this spec would sim the same and a comparison would be meaningless until that gap closes.
