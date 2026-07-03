# FRESH live-web ground-truth (2026-06-12, direct-agent pass)

The orchestrated web workflow's 6 lanes failed to return (workflow subagents
lack web tools); it fell back to summarizing our own ledger — the exact
"our-data-vs-our-data" loop Phil flagged. This doc is the REDO via direct
agents with confirmed web access. It found a verdict-changing divergence the
internal-only pass structurally could not.

## THE BIG ONE — "Overpower is the strongest nucleus on every class" is OVERFIT [verdict-changing]

Maxroll's In-Depth Damage Guide (current S13, updated 2026-05-30), verbatim:
"Overpower is a stacking buff that grants generic Additive Damage[+] for each
stack ... baseline capped at 4 ... baseline 15%[+] per stack." OP is an
**additive-bucket** mechanic with diminishing returns — in LoH it is one of
the WEAKEST scaling buckets, NOT a universal multiplicative apex.

The live S13 meta confirms: the #1 build / Pit-150 record is Ball Lightning
Sorcerer (multiplicative crit-feedback loop); OP "provides very little damage
bonus" there. OP is genuinely load-bearing on exactly TWO classes — Barb
(Banished Lord's Talisman converts it) and Necro (Blood Wave / Shadow Golems)
— and in both it is a VEHICLE that feeds multipliers, not the nucleus itself.
No Overpower Rogue or Paladin build exists in any guide.

Why our model crowned OP: (1) it ground-truthed on Phil's OP Barb (seed
bias); (2) more fundamentally — the model SEES OP well (we modeled it deeply)
and is BLIND to the multiplicative scaling the meta actually wins with
(Ball Lightning's Overwhelming Currents loop, Hammerdin's 500x Disciple mult,
conversion items, crit chains) because those sit in the unmodeled/scoped
columns. **The OP-dominant verdict is an artifact of what the model can see,
not what is strongest.** This is the completeness problem in action: an
incomplete map yields a biased cross-class verdict. The modifier-map +
audit swarms are the fix.

Our per-BUILD numbers aren't necessarily wrong (we model OP tempers as
additive [correct] and Banished as the per-stack multiplier [correct]). What
is wrong is the cross-class CROWNING and the "on every class" generalization.

## The Gladiator OP Rogue candidate is SHAKIER than presented [value/verdict]

- The "+90-120% applies to every arrow in a multi-hit cast" propagation rests
  on ONE guide line (Maxroll Arrow Storms), written for Arrow Storm, NOT
  Rapid Fire. The flagship Rapid Fire guides (Maxroll, Icy-Veins) do not run
  Gladiator's Triumph at all.
- A live Blizzard bug report (2026-05-10) shows distinct "1st crit / 2nd crit"
  damage tiers (not flat all-hits) AND an imbue-STRIPPING bug that can make
  the gloves net-NEGATIVE for imbue builds.
- per-enemy vs per-cast "first crit" is unconfirmed in any source.
Verdict: the Rogue x57-68 candidate rests on an unconfirmed propagation +
has an active bug. It's a speculative unbuilt idea, not a validated edge.
Honest framing: "no community build runs it" is the project's whole premise
(find what guides lack) — but the magnitude rested on an optimistic
assumption that live sources do not support.

## CONFIRMED correct (model matches live)
- Armor DR ceiling: 85% hard mitigation cap [model's 0.85 = correct]. Formula
  asymptotes ~90% (10/9 term), clamped to 85%; Constant 5678 @lvl70.
- No global DR cap — multiplicative stacking, asymptotes <100% [confirms
  defense.py's never-clamp choice]. Glynn's/Resolve immortality is a LIVE
  post-3.0.2 exploit (Resolve = 4%/stack [not 20%]; 40-58 stacks via Glynn's
  + defensive tempers; ~200% on paper).
- OP base cap 4, 4s duration, REQUIRES a sustain engine (Icy-Veins "8" is
  wrong) [confirms the cliff model + base-cap-4].
- Crit 50%[x] own bucket; Vulnerable 20%[x] own bucket [both confirm the
  bucket model].

## Correction: retire the GTAB constant for components [model fix]
No monolithic GetTotalAffixBonus scalar exists. Decompose:
base_roll x (GA ? 1.5 : 1) x (1 + 0.05*masterwork_rank + crit-node bonuses),
gated by Ancestral/IP tier. The [assumed-unanchored] GTAB should be replaced
with these documented multipliers.

## S13 top builds per class (live, for the meta-baseline yardstick)
Sorc: Ball Lightning (#1), Chain Lightning. Barb: Minion + WW (WW peak = OP/
Banished branch, comfort = Selig). Necro: Blood Wave, Shadow Golems, AotD.
Rogue: Penetrating Shot, Rapid Fire (NO OP build). Paladin: zDPS Support,
Auradin, Hammerdin (NOT Zealot — Zealot is C-tier; our "crit/Zealot" label
is half-right: not-OP correct, Zealot wrong). Druid: Wolf Companion.
Spiritborn: Evade/Counterswarm. Warlock: volatile (new class).

## Sources
maxroll.gg/d4/resources/in-depth-damage-guide, /tierlists/*, /build-guides/*;
icy-veins.com/d4/guides/overpower-status-effect + endgame-tier-list;
mobalytics.gg/diablo-4/tier-list; wowhead Gladiator's Triumph;
us.forums.blizzard.com (Gladiator imbue-strip bug); kami-labs/PCGamer/Kotaku
(Glynn's immortality); maxroll defenses + masterworking guides.


## Additional confirmations (full lane batch)
- **Resolve base effect DISPUTED**: 20% DR (Game8/MMOPIXEL) vs 25% armor (Icy-Veins fetched body) — unresolved across live sources; the per-stack scaling only exists via Glynn's. Resolve is Spiritborn-native (Gorilla), aspect-shared to Barb/Druid/Necro/Paladin/Rogue; Sorc+Warlock locked out.
- **Glynn's**: 2.5-4% DR/stack [data-confirmed both wikis], +50% on amulet slot; LIVE uncapped in S13, S14 PTR caps at 40%.
- **Banished Lord**: per-stack 10-18% DISPUTED (Wowhead 10-12 vs Fextralife 15-18, self-contradicting); 275 Primary Resource (class-agnostic), 4 stacks, NO cooldown; cross-class CONFIRMED (Maxroll Bone Spirit Necro runs it) but non-Barb sustain is build-dependent/optimistic.
- **Colossal (Sescheron 5pc)**: 600%[x] is the TOTAL (replaces 2pc 120%, not additive), >=100 Fury binary gate; near-100% uptime in MAPPING with the full Fury engine (Tibault's + Unstoppable + Rallying Cry), <100% uncadenced on BOSSES. Note: Maxroll's headline WW/Maelstrom guides don't even feature Sescheron/Colossal — Fextralife/Icy-Veins do. Uptime is engine-contingent (the cliff pattern).
