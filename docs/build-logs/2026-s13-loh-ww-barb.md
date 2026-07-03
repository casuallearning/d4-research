# Season 13 — Lord of Hatred: Overpower WW Barb

**Patch / season:** 3.0.0 (Lord of Hatred expansion), season start 2026-04-28
**Class / build:** Barbarian, Overpower Whirlwind (planner `x33ep40u`, KB artifact 16)
**Status:** in-progress — retro-log seeded 2026-06-10, before the repo process existed; this season is the hand-run prototype of the loop

## The edge we hunted

LoH 3.0 rewrote the damage formula: gear damage affixes, gems, and Vulnerable Damage moved from the additive bucket to multiplicative, and "Damage with X" (Fire/Mace/etc.) became separate multiplicative-chain entries [guide-cited + catalog-grounded]. The hypothesis: OP-stack scaling through tempers + Talisman charms is mispriced relative to how the community is building, and a WW Barb stacking OP cap-raisers (Tidal +8) with per-stack payoffs (Banished Lord's charm, OP DamagePerStack tempers) rides the new multiplicative chains harder than the guides assume.

Build shape: skill bar matches the Icy-Veins WW guide (Mathris) [guide-cited]; the OP-stack gearing is ours. Talisman loadout: 5/5 Sescheron's Fury + Banished Lord's charm [Phil-tested, in-game].

## Predictions

- Sim, fully auto-walked from the planner JSON: **3.3× short** of Phil's 1.4T single-hit crit anchor; **1.7× short** with the Ramaladni per-Fury manual override [catalog-grounded model vs Phil-tested anchor]. Within one order of magnitude — theorycraft-grade for relative comparisons, not yet for absolute claims.
- Calibration journey: session start 177,000× short → 3.3× honest auto. Every over-count found was removed even when it made the number look worse (greater-affix 1.25× double-count, pre-LoH OP math double-count).

## Playtest results

- **1.4T single-hit crit** observed in-game — the standing calibration anchor [Phil-tested]. No DPS-over-time anchor collected yet (open: KNOWN_GAPS Phase 8).
- **Barb arsenal mechanic validated** [Phil-tested, 2026-05-08]: only the active weapon's weapon-damage contributes; affixes + unique powers from all 4 arsenal weapons stack regardless of which is active. Aggregator updated to match.
- **The Banished Lord cliff** [Phil-tested]: the model assumed max OP stacks and rated a Blood-Mad Idol swap at +30.8%; in playtest it cratered, because Banished Lord's burst-fill is the *engine* that sustains the stacks. Ceiling without engine = cliff. This became a standing modeling rule.
- **Maxroll's gem catalog is pre-LoH stale** [Phil-tested vs catalog]: Diamond in jewelry shows resistance in-game, not the stats the catalog claims.

## Lessons

- Max-stack ceilings need a named engine before they count (→ KB lesson; now in `docs/PROCESS.md` claims discipline).
- The planner snapshot is build *shape*, not gear truth — Phil's real amulet had Cremator's imprinted, the planner JSON didn't. In-game stat panel is the calibration anchor, planner is the skeleton.
- Trust rolled values as-is: planner JSON already bakes greater-affix/masterwork scaling; re-applying it double-counts.
- Open mystery: ~3,330% Crit Strike Damage in-game vs model — unresolved, tracked under epic #1.

## Open threads at season close

(Season still running.) Carrying: the 3,330% CSD mystery, Banished Lord per-stack 2× DSL question, alt-weapon double-count live bug, no sustained-DPS anchor. All tracked in epic [#1](https://github.com/casuallearning/d4Research/issues/1) and `KNOWN_GAPS.md`.
