# Cross-class re-score on corrected buckets — 2026-06-13

Run after PRs #57/#58/#59 fixed the damage buckets (crit/vuln/damage-type/all-damage →
additive; op-7 `Multiplicative_*` + named aspect `[x]` → multiplicative; Vs_CC/DOT_DPS
under-count fixed). 8 per-class agents paired the corrected-bucket MODEL view against the
live S13/LoH META (guide sources), + synthesis. Source: workflow `wf_6fbdd721-7ef`.

## Headline
**"Overpower leads every class" is REFUTED as a scaling claim — it is a coverage artifact.**
The structural scorer ranks OP #1 on 6/8 classes because OP affixes/tempers/seals are densely
catalogued, but the SAME generic ~25.9× OP package transplants onto *any* class (on Sorc/Rogue/
Spiritborn every OP payoff is generic tempers/jewelry/ubers — zero class-native OP engine; Rogue
`mult_product=1.0`, pure additive). OP genuinely wins on **Necromancer** (Blood Wave scaled by OP
via Kessime's/Hematolagnia) and is the shared **foundation** on **Barbarian** (Banished Lord 216%
+ Tidal cap-12 = Phil's WW core). Everywhere else the season is decided by named `[x]` multiplier
chains the model still cannot see. OP = the strongest thing the model can MEASURE, not the strongest
that EXISTS.

## Per-class: model nucleus vs meta win condition
| Class | Model #1 | Meta top build | Win condition | Verdict |
|---|---|---|---|---|
| Sorcerer | OP 25.9× (generic) | Ball Lightning | crit-mult × instance-count × Boundless `[x]` | blind |
| Druid | OP 25.9× (generic) | Companion/Wolf | Storm's×Shepherd's×Stampede×Accord×Ursine `[x]` | blind |
| Barbarian | OP 25.9× | Minion / Call of Ancients | OP foundation **+** summon-mult layer + WW freeze-snapshot | partial |
| Rogue | OP 10.6× (additive only) | Penetrating Shot | imbuement `[x]` + Eaglehorn double-hit + ~100% crit | blind |
| Necromancer | OP | Blood Wave (Hematolagnia) | OP-scaled **+** Kessime's/Hematolagnia conversions | partial (right nucleus) |
| Spiritborn | Resolve 32 / OP 1.8× | Evade Counterswarm | poison/swarm `[x]` (Writhing/Pestilence) — entire build invisible | blind |
| Paladin | Resolve 44 ✓ / OP 39 | Clash | **uncapped** Resolve 70+ stacks (model caps at 11 → ~10× undercount) | agree (family) |
| Warlock | OP (non-Warlock items) | Apocalypse | Sigil-cast `[x]` (Rite of the Nameless) — **data hole** | blind + incomplete |

## Weekend pick (Phil: whisper caches on Paladin, chasing Pit 150)
> **SUPERSEDED 2026-06-13 by the actual Pit ladder — see `pit-leaderboard-groundtruth-2026-06-13.md`.**
> The Clash Paladin pick below was from GUIDE-meta; the live leaderboard shows Paladin has ZERO
> Pit-150 clears (best 146, weakest solo pusher). Real Pit-150: Rogue Penetrating Shot dominates
> (but bugged/patch-risk); **Sorc Ball Lightning is the clean #2 and the actual weekend pick.**

- **SAFE: Clash Paladin.** The one class where model (Resolve #1) and meta agree, top solo pusher,
  zero power-level friction (his caches are on Paladin). Build uncapped Resolve (Seize Them /
  Sentinel / Resolve Damage Bonus → 70+), Paingorger's Gauntlets, Griswold's Opus. Model's 1.6×
  is a ~10× undercount — trust the meta, not the package number.
- **NICHE EDGE (same class): Judgement + Radiant Fire charm set** — just buffed, first real
  itemization path to the top, not yet meta-mapped = a "before the guides" window, low friction.
- **BREAK-THE-META EXPERIMENT: Phil's own Zealot Divine Lance OP spec** — model's off-meta #2
  Paladin nucleus nobody runs. Gated entirely on the unresolved OP-stack sustain question (KG-7.7);
  treat as a science run, not the Pit-150 plan.
- **AVOID this weekend: Warlock** — KB data hole (5 Sigil refs, 0 set-mult families); no Warlock
  magnitude is trustworthy until a patch-day ingestion pass.

## CAVEAT: meta source = GUIDES, which diverge from actual leaderboards [Phil-reported]
The meta column above is from Maxroll/icy-veins/d4builds GUIDES. Phil's own prior observation:
actual tower leaderboard top clears "look nothing like the Maxroll guides" — different helm/shield/
items (Heir of Perdition, Griswold's, Seal of the Second Trumpet in configs the guides don't
recommend), and the "Pit 138" guide claims are suspect vs his near-BiS underperformance. So the
Pit numbers here are guide-claims (many single-source/video, flagged in the run), NOT leaderboard
truth. **The authoritative next step is scraping the actual top-clear leaderboard, not trusting
guides.**

## Remaining model gaps (the next epic)
1. **Named class `[x]` multiplier CHAINS** — the headline gap. No node for aspect/conversion mult
   chains (Boundless, companion-damage stack, imbuement, poison-swarm, Sigil-cast). This is what
   the whole meta wins through.
2. **Crit-mult feedback loops mis-read as flat additive** — crit→additive is per-bucket correct but
   now under-weights the crit-rate→instance-count engine carrying Sorc/Rogue.
3. **Skill-conversion multipliers** in the own-factor reject pile (Hematolagnia 300%, Kessime's).
4. **Summon/minion damage-mult layer** (Barb Minion, Druid companion, Necro orbs) — unmodeled remainder.
5. **Snapshot/freeze-detonation** (WW Barb Pelhane/Azurewrath/Gohr) — no desc-shape; the quadrillion burst.
6. **Uncapped-stack mechanics** — Paladin Resolve capped at 11 in `nucleus_magnitude`; real build 70+.
7. **Cross-class graph hygiene leaks** — Spiritborn_Gorilla_Passive Resolve token bleeds into
   Druid/Barb/Necro/Warlock as spurious #2 nuclei; Paladin_Juggernaut tempering leaks into Necro.
8. **Warlock data-currency hole** — Sigil/set content missing; needs patch-day ingestion.
