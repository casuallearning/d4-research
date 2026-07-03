# Pit-150 leaderboard ground truth — 2026-06-13

Scraped the ACTUAL Pit ladder (vs the guide tier lists). Primary source: **helltides.com/pit**
— 807 live Season-13 submissions, machine-extracted from the page's `__NUXT_DATA__` devalue
payload (verified current via `/api/schedule`), sorted by tier desc then `clearSeconds` asc.
Cross-referenced Maxroll push tier list, aoeah/Blizzard-forum recaps, creator videos.
Workflow `wf_5a3f55a5-f13`. **Confidence: medium** (skill cores verified; per-clear GEAR not in
payload — buildURL planner links are JS-walled).

## The actual ladder (fastest Pit-150 first)
| Rank | Class | Build | Time | T150 clears (of 178) |
|---|---|---|---|---|
| 1–15 | **Rogue** | **Penetrating Shot / Cold Imbuement** | #1 = **1:19** | 77 |
| ~19 | Sorcerer | Ball Lightning | ~1:50 | 40 |
| ~90 | Barbarian | Mighty Throw / WW shout-stack | **4:36** | 49 (volume, slow) |
| ~96 | Spiritborn | Quill Volley / Rushing Claw | 5:11 | 7 |
| ~149 | Warlock | Apocalypse | 12:09 | 2 |
| ~157 | Necromancer | Blood Lance/Wave | 12:55 | 1 |
| ~158 | Druid | Stone Burst | 12:56 | 2 |
| ~203 | **Paladin** | Condemn/Clash | **Pit 146 (NO 150 clear)** | **0** |

## Headline
**Rogue Penetrating Shot (Cold Imbuement) is a monoculture at the top** — ranks 1–15, ~19/20 of
the top 20. **BUT it leans on the Umbracrux + Sightless-clone Rain-of-Arrows interaction widely
flagged as BUGGED** (M1PY's record was pulled pending a Blizzard fix) — part tuning, part exploit,
patch-risk. **Sorc Ball Lightning is the clean, non-exploit #2** (~1:50). Everything else clears
150 far slower or not at all. **Both new LoH classes are at the bottom: Paladin has ZERO Pit-150
clears (best 146), the weakest solo pusher.**

## Vs the guides (Phil's thesis — CONFIRMED)
- Maxroll filed the dominant Rogue config in **"X-Tier (Bugged)"** and did NOT recommend it — yet
  it owns ranks 1–15. Top clears genuinely look nothing like the recommended guide builds.
- Guide "S-tier Clash/Support Paladin" = a **4-man GROUP zDPS role**, invisible on a solo time
  ladder. Paladin's real SOLO ceiling is Pit 146. The "Clash Paladin Pit-140+" guide framing does
  not translate to solo pushing.
- Guide "Warlock back, oneshots Pit 150 in 2:10" = creator hype; Warlock has 2 clears, best 12:09.

## Vs our model
Orthogonal — and it exposes the model's axis error. The model ranks Overpower #1 (coverage
artifact); the ladder's top builds (Rogue PenShot, Sorc Ball Lightning) are **not OP builds**.
OP-burst archetypes (Barb, Necro) clear the same tier 3–9× SLOWER. **The model measures peak
single-hit DAMAGE; the ladder ranks clear TIME = mobility + sustain + AoE + consistency.** An
OP build can hit the damage ceiling and still lose the ladder on traversal/uptime.

## Speed-vs-damage reframe (the crux for Phil)
The ladder ranks by **clear time at the tier**, not highest tier or biggest hit. This resolves the
"near-BiS underperformance vs guide Pit-138 claims" frustration: guides quote a TIER ceiling, the
ladder quotes TIME — a build can reach a tier and still feel terrible (slow/clunky), and the guide
number hides that. To merely *complete* 150, a slow tanky OP build works (Barb at 4:36). To
*compete*, you need a mobile spam build (Rogue/Sorc), not an OP nucleus.

## Phil's gear observation (Heir of Perdition / Griswold's / Seal of Second Trumpet)
PARTIALLY confirmed in spirit, REFUTED on specifics. No scrape got per-clear itemized gear (payload
exposes skills + a JS-walled buildURL). "Top clears run off-guide configs" = TRUE (the bugged
Umbracrux Rogue). But: Heir of Perdition is article-sourced for **Barb** (mid-pack, not a top clear);
Griswold's Opus not found as a top-clear item; Seal of the Second Trumpet is the Paladin Judgement
ring but Paladin has zero T150 clears, so it can't be on a top config. The specific trio isn't
verifiable from these sources — it lives in the JS-walled planner/video links (or in-game inspect).

## Revised weekend recommendation (SUPERSEDES the re-score's "Clash Paladin")
- **To actually clear Pit 150 this weekend: Sorc Ball Lightning** — the cleanest legit top build
  (#2, ~1:50, not exploit-dependent, well-documented, forgiving).
- **Rogue PenShot is #1 but bugged/patch-risk** — don't sink a weekend into a config that may get
  hotfixed.
- **Paladin canNOT solo Pit 150 right now** (best 146). Spend the whisper caches on Paladin for
  fun/collection, but push 150 on Sorc. If committed to Paladin, set the bar at ~146 and treat it
  as a genuine break-the-meta theorycraft project (the repo's north star) — pioneering, not
  following a proven clear.
