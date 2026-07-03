# Meta baseline — the yardstick v1 (issue #44 iteration 3)

Generated 2026-06-12 (PR #47 review-corrected: scope extraction, ramp
ceilings, amulet potency). Same-units comparison through kb/graph/decompose.
build_estimate = nucleus x UNCONDITIONAL worn product [sim-says]; scoped
mults (Fire-Skill-only etc.) and the named remainder are EXCLUDED. Meta-
variant numbers are FLOORS (guide extractor lacks tempers/affix lines).

| build | nucleus | package | worn product | estimate | remainder entries |
|---|---|---|---|---|---|
| variant 1 | — | — | ×1.60 | — | 12 |
| variant 2 | — | — | ×3.07 | — | 8 |
| variant 3 | — | — | ×3.46 | — | 18 |
| variant 4 | — | — | ×3.24 | — | 22 |
| variant 5 | — | — | ×2.70 | — | 23 |
| variant 6 | — | — | ×3.46 | — | 18 |
| variant 7 | — | — | ×3.46 | — | 18 |
| variant 8 | — | — | ×3.46 | — | 18 |
| variant 9 | — | — | ×3.46 | — | 18 |
| Phil's WW Barb | overpower | ×25.9 | ×2.70 | ×69.8 | 76 |

## The first HONEST meta row (JSON-enriched extraction, artifact 13)

| build | nucleus | package | worn (uncond/cond) | estimate | set scenario |
|---|---|---|---|---|---|
| Maxroll WW "Speedfarm Overpower" (artifact 16) | overpower | ×7.0 @12 | ×3.34 / ×6.61 | **×23.4** | ×7.0 → ×164 |
| Phil LIVE (Selig era, planner-refreshed) | overpower | ×10.6 @12 | ×2.70 / ×3.24 | **×28.6** | ×7.0 → ×200 |
| Phil Banished era (archived spec) | overpower | ×25.9 @12 | ×2.70 / ×3.24 | **×69.8** | ×7.0 → ×489 |

**The drift finding (PR #50): Phil's live build RETIRED Banished Lord**
(Melted Heart amulet + MythicUnique_01 seal — the Selig archetype he
reported as meta). Sim-says his Banished-era loadout out-multiplied the
live one ×69.8 vs ×28.6 — but the live build trades damage for the Selig
defense layer, which the damage yardstick does not price (issue #42's
trade reports exist for exactly this). The Ring2-vs-2H Tidal contradiction
is SETTLED: the live planner imprints Tidal on the 2H mace; cap 12 stands.

Same yardstick, same flags: **Phil's build beats the meta speedfarm variant
~3×** (8 OP tempers vs 6; Tidal+seal stack; better worn mults). Caveats:
the guide embeds only profile #7 of 10 — "Push Overpower" (#8) is the
fairer endgame comparison and is unprofiled; the meta runs ResolveStacks
tempers + Glynn's Anvil on the BARB (cross-class defense, issue #42's
package, already in the meta) which the damage yardstick doesn't price.

## Our candidates on the same yardstick

| candidate | number | status |
|---|---|---|
| OP Marksman Rogue | nucleus-only ×35.6 @16 / ×57.8-68.1 gloves+charm combo | no spec yet — nucleus-to-nucleus comparisons only |
| Phil's WW Barb | nucleus ×25.9 → **estimate ×69.8**; ×90.8 with the boots conditional; **set scenario ×7.0 (Sescheron Colossal) → ×489 at full ≥100-Fury uptime [flagged: WW drains Fury — uptime is THE question; -50% Cast Speed cost unmodeled]** | fully decomposed; paragon + skills still outside |

## What the yardstick says so far [sim-says]

1. Worn unique mults nearly TRIPLE Phil's nucleus (×25.9 → ×69.8): Heir ×1.8,
   Starless ×1.5 (ramp ceiling). Cremator's on his amulet is FIRE-scoped —
   dead weight on physical WW; a fire-skill build would get ×2.5 there
   (amulet potency). That is itself a finding: his amulet aspect slot is
   worth up to ×2.5 to the right build and ~×1.0 to his.
2. Meta damage = nucleus × worn uniques × set tiers × skill payloads; the
   model now prices THREE of four (set tiers landed: 51 set-tier mults
   game-wide, scope/condition/replaces semantics). Skill payloads remain.
3. Rogue candidate comparisons stay nucleus-to-nucleus until a spec exists.

## Full decompositions: docs/effect-graph/decompositions.md
