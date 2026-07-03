# Roadmap

**The dream: no matter what class or build, we find the edge and break the meta — every season.**

Not one build, not one season. A machine with a cadence: each patch is an input, each season is a release cycle, and the output is a build the guide sites don't have yet, validated in-game, written up in a build log.

## The seasonal loop

```
patch notes drop
      │
      ▼
 REPRICE ─────► KB + graph current within 24h:  (epics #8, #2)
      │         what the patch actually changed
      ▼
 CALIBRATE ───► sim trusted to ±25% on anchors  (epic #1)
      │
      ▼
 FIND EDGE ───► nucleus search over the graph,  (epics #8, #3)
      │         constraint-solve the chassis
      ▼
 VALIDATE ────► playtest protocol: sim claim    (epic #4)
      │         → verified claim, provenanced
      ▼
 PUBLISH ─────► season build log: prediction    (epic #6)
                vs reality, lessons → KB
```

The loop runs on the **effect graph** ([#8](https://github.com/casuallearning/d4Research/issues/8)): a typed graph of every damage-relevant modifier, parsed from the datamined `d4data` primary source rather than Maxroll's interpretation of it. Edges are formula truth — mispriced multipliers, super-linear interactions, hidden caps — and formula truth is exactly what guide-site data flattens. Once #8 lands, Maxroll demotes to cross-check + planner I/O (today the aggregator still runs on the Maxroll catalog).

Epic [#5](https://github.com/casuallearning/d4Research/issues/5) (all-class coverage) cuts across the loop — "no matter what class" means the loop runs for any of the 8, not just the Barb it was ground-truthed on.

## Epics

| # | Epic | Win condition |
|---|------|---------------|
| [#1](https://github.com/casuallearning/d4Research/issues/1) | Calibration to trust threshold | Sim within ±25% of in-game anchor, every contribution grounded |
| [#2](https://github.com/casuallearning/d4Research/issues/2) | Patch-day ingestion machine | KB current within 24h of a patch, unattended |
| [#3](https://github.com/casuallearning/d4Research/issues/3) | Edge finder | Machine-proposed build beats the meta reference in sim |
| [#4](https://github.com/casuallearning/d4Research/issues/4) | Validation protocol | Documented loop from sim claim to verified in-game claim |
| [#5](https://github.com/casuallearning/d4Research/issues/5) | All-class coverage | Any class's meta build sims within the calibration band |
| [#6](https://github.com/casuallearning/d4Research/issues/6) | Season ops | Every season ends with a build log: predicted vs real |
| [#8](https://github.com/casuallearning/d4Research/issues/8) | Effect graph (foundation) | Every damage-relevant modifier as a typed node, grounded in d4data |

**Milestone: [Season 14 ready](https://github.com/casuallearning/d4Research/milestone/1)** — the first season where the full loop runs end-to-end. Season 13 (Lord of Hatred, patch 3.0.0, 2026-04-28) was the prototype run, done by hand; its retro-log is the first entry in `docs/build-logs/`.

## Sequencing

1. **#8 Effect graph** is the foundation and starts first. First story ([#9](https://github.com/casuallearning/d4Research/issues/9)): Barbarian vertical slice — the nucleus scorer must rediscover the known OP-stack nucleus (Tidal × Banished Lord × DamagePerStack tempers) without being hand-seeded. A scorer that can't re-find a known edge can't be trusted to find unknown ones.
2. **#1 Calibration** and **#4 Validation** run alongside — an edge finder on an untrusted sim produces confident nonsense. The known live bugs (alt-weapon double-count, Banished Lord 2× question) block absolute claims; #9 should settle the Banished Lord question from primary data.
3. **#3 Edge finder** re-shapes on top of #8: nucleus search over the graph finds the interaction, the optimizer constraint-solves the chassis around it (fill mult chains, meet defense floors, name the stack-sustaining engine — no engine, no build).
4. **#2 Ingestion** and **#6 Season ops** ramp toward the Season 14 patch drop; patch-day repricing becomes a graph diff once #8 lands.
5. **#5 All-class** expands opportunistically: each new anchored build is a story under it.

What we do NOT rebuild from scratch: the KB (unregenerable testimony + lessons; durability tracked in [#10](https://github.com/casuallearning/d4Research/issues/10)) and the sim's bucket math (the 177,000×→3.3× calibration lessons are encoded there). Scratch where the edges live, preserve where the blood was spilled.

## Where the debt lives

`KNOWN_GAPS.md` is the ledger of deferred work, organized by phase, each entry with a reactivation trigger. Epics pull from it; PRs that defer scope add to it. The two files stay consistent: an epic's "workstreams" checklist is the curated view, KNOWN_GAPS is the raw record.
