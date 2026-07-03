# Weekend build hunt — 2026-06-13/14

Goal (Phil): find a crazy niche build with pit-150-class ceiling. Honesty
line first: the graph ranks MULTIPLIER PACKAGES — it does not predict pit
numbers (absolute damage, defenses, and rotation feel are unmodeled).
Everything below is sim-says with listed assumptions; the weekend's job is
to validate or kill them in-game. Every check maps to a ledger/KNOWN_GAPS
entry — playing IS the audit.

## Standings going into the weekend (derived-cap, GTAB=1 honest scenario)

| class | package | core |
|---|---|---|
| Barbarian | ×40.3 @16 | 8× OP tempers + Banished + **Tidal aspect** (Phil's build + Bone Breaker seal) |
| Rogue | ×35.6 @16 | 7× OP tempers + Banished + Tidal (Gladiator NOT in this score — it's the proposed upgrade below; nucleus with it models ×57.8-68.1 @16) |
| Necromancer | ×35.6 @16 | same shape (While-Healthy amulet variant exists) |
| Druid | ×33.3 @16 | + Ahavarion legal here |
| Paladin / Warlock | ×31.0 @16 | OP core travels |

The ×44-58 @20 rows are the GTAB=2 sensitivity (seal value unanchored —
ledger). The enforced ceiling is 20 stacks [data: tMaxStackCount].

## Amendments (2026-06-12 afternoon — six findings since first writing)

1. **The Barb buff-bar read now settles THREE questions** (was one): your
   OP counter max decides (a) cap 8 vs 12, (b) where your Tidal actually
   sits — your planner export says Ring2 (+4, no doubling) but your own
   record says the 2H mace (+8); one of them is wrong — and (c) the
   model's 2H-imprint assumption. Single highest-value glance of the
   weekend.
2. **Cremator's on your amulet is FIRE-scoped** [maxroll-desc + web] —
   BUT your build is literally named Firewind and stacks fire damage on
   five pieces, so CHECK BEFORE SWAPPING (10 seconds): WW hit numbers at
   4+ OP stacks vs below 4, Cremator's equipped. No delta → it's dead on
   your damage path; swap to **Edgemaster's (legendary_generic_063)** —
   a flat unscoped ×1.6 worn in 6 of 9 meta WW variants, ≈×1.9 at the
   amulet's ×1.5 potency. Delta → it's live (~×2 conditional), keep it.
3. **Colossal uptime is probably your biggest damage lever**: Sescheron
   5pc = ×7.0 while at ≥100 Fury [web-confirmed] — and WW SPENDS Fury.
   Watch how often the Colossal buff is actually up during normal play;
   that number prices your whole set.
4. **Gladiator gloves: Astaroth is the target farm** — route: Escalation
   Sigil → Escalating Nightmare chain → Astaroth's Lair (T1+; rate
   scales with Torment) [web]. Stock sigils. Parallel routes: obol
   gambling on gloves, and Horadric Cube transmutation on a gloves base.
5. **Gladiator on multi-hit skills is better than modeled** [web,
   unmodeled]: community docs say the 90-120% bonus applies to every subsequent hit in the
   same cast after the first crit — Rapid Fire fires 5 arrows, so the
   'one-time' mult approaches full uptime. Dummy check #4 becomes:
   first arrow vs rest-of-cast vs next-cast.
6. **Nilfur set re-priced**: the 5pc is ×3.0 Marksman-scoped ON TOP of
   tier 1's per-stack ×1.6 at full Vengeance [maxroll-desc; the ×1.6 is
   hand math from desc values — the model lists per-stack pools, never
   multiplies them]. The seal-trade marginal cost is unchanged (breaking
   5pc→3pc loses exactly the ×3.0; tier 1 survives at 2pc) — the set is
   stronger overall, the trap is the same size. Don't break it. One
   caveat [reprice 3.0.3]: the 5pc power's formulas changed in the
   newest patch — verify the 200%[x] tooltip in-game once.

## Quick win first: Phil's Barb cap test (5 minutes, no farming)

Do the amendment-1 buff-bar read FIRST — the grid below assumes Tidal
contributes +8 (2H placement). If your bare cap reads 8 (Ring2 placement,
+4), subtract 4 from both decode values. Base 4 + Tidal 8 + max-OP seal
roll: the cap reads **16 if the seal roll is 4 (GTAB=1) or 20 if it's 8
(GTAB=2)** — the read settles the unanchored seal constant either way. Your talisman currently runs the STR
seal + 5× Sescheron. IF you have (or can cheaply get) the Bone Breaker
"+max Overpower" seal and 2 Bone Breaker charms: socket them (costs the
STR seal + 2 Sescheron pieces → drops the 5pc tier bonus — note what you
lose) and read the OP counter's max.
**What it settles:** the seal roll value, whether aspect+seal raises stack
additively, and (if it reads 20) the enforced ceiling.

**Also check (2 seconds):** how many charm sockets does the talisman UI
actually show? The ledger says 5 [game-known]; your planner export lists
6 charm entries (5 Sescheron + Banished). One of our records is wrong —
the count gates the Rogue socket math below.

## The niche build: OP Marksman Rogue ("blue-collar Gladiator")

Why it's open meta space: post-rework OP is a stack resource; Rogue has no
native stack generation — Gladiator's Triumph IS the generation (1 OP per
Marksman first-crit, stacking 4 OVER the cap). Nobody on the S13 tier
lists runs OP Rogue.

### Chassis: Icy-Veins S13 Rapid Fire Rogue, skills & paragon as-is
Skill bar: Heartseeker / Rapid Fire / Dash / Dark Shroud / Cold Imbuement /
Shadow Clone. Rapid Fire = Marksman tag (Gladiator trigger) + fast energy
SPEND (feeds Banished). Keep the guide's paragon to start — the graph has
no paragon model yet (census gap #5). One paragon TODO while leveling:
grab any Fortify nodes you pass (Tidal's raise is Fortify-gated).

### The nucleus (swap into the chassis)
1. **Gladiator's Triumph — wear as GLOVES** (not charm: gloves + Banished
   charm scores ~2.5× the charm-only shape). Costs the guide's Shivering
   Aspect slot.
2. **Banished Lord's Talisman — as the unique CHARM** (engine: 275 energy
   spent → 4 stacks; per-stack ×0.12 at max roll).
3. **Tidal aspect on the BOW** (+8 at rank 3 ×2H; codex-imprintable).
   Edgemaster moves to a 1H/ring at half value.
4. **Tempers:** OP DamagePerStack Tier 3 in every temperable slot —
   **6 with Gladiator worn** (Rogue budget is 7 INCLUDING gloves
   [slots.py]; unique gloves are untemperable). If Banished rides as the
   amulet (below), 5.
5. **Talisman sockets — depends on the count you just checked:**
   - **5 sockets [ledger]:** Banished as CHARM + 4 Nilfur only reaches the
     3pc tier; better: **wear Banished as the AMULET** (same power
     in-game; the amulet slot cost = 1 temper, modeled ×57.8 vs ×68.1)
     and keep 5 Nilfur charms + any stat seal.
   - **6 sockets [your spec]:** Banished CHARM + 5 Nilfur = the full 5pc +
     the better temper count, ×68.1. This is why the UI check matters.
   - **The max-OP-seal route is a TRAP for Rogue**: Nilfur's 5pc is
     **+200%[x] Marksman damage** [maxroll-desc] plus the Heartseeker
     automation — ×3.0 on your Marksman skills (effectively global for
     this all-Marksman build). The seal's stacks buy ~×1.4. Don't trade
     a ×3 for a ×1.4; the seal experiment belongs on the Barb.

### Chase list, priority order
Gladiator gloves → Banished Lord (either form) → Tidal codex (salvage any
drop) → tempers (mats only). The max-OP seal + set charms: Barb only.

## The dummy protocol (run BEFORE farming — 20 minutes, gates everything)

1. **Baseline**: Rapid Fire on dummy, zero OP stacks, note hit range.
2. **Generation**: equip Gladiator gloves; crit — does the OP buff-bar
   counter climb? Does it exceed the displayed max (+4 over-cap claim)?
3. **Per-stack scaling**: hits at N stacks vs 0 — each stack ≈ +15% +
   temper bonus? (validates the LoH passive-amp model)
4. **First-crit mult**: first crit on a fresh enemy vs later crits —
   ~2× delta? Per-enemy or per-cast reset?
5. **Engine**: spam Rapid Fire — do stacks sustain inside the 4s window
   at your real energy spend (Banished threshold 275)?
6. **Tidal**: with the aspect imprinted + Fortify up — max shown +8?
   What's your actual Fortify uptime?

**Decision gates:** (2) fails → the build dies, save your weekend, the
model learns Rogue OP generation reality. (5) fails → drop Banished,
Gladiator-only shape (still ×23-29 modeled). (6) weak → Tidal value
scales with your Fortify uptime; build still works at 12 stacks.

## What each observation closes (the audit map)

| check | closes |
|---|---|
| over-cap counter | Gladiator [maxroll-desc] → [Phil-tested]; charm-registry claim |
| first-crit delta | one-time-mult reading (vs per-stack) |
| stack sustain | engine refresh-window assumption (KNOWN_GAPS) |
| seal max read | seal roll value — re-anchors the GTAB constant |
| cap-20 | enforced tMaxStackCount ceiling [data] |
| Fortify uptime | Tidal condition assumption |
