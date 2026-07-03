# Season 14 Verified Board — 2026-07-02 (day 3 of the season)

The first output of the full seasonal loop: patch-day refresh (#74) → cross-class scout sweep
(42 candidates, 10 finders) → judge (9 finalists) → adversarial verification (Fable teammates,
refute-first) → this board. Every number below survived recomputation from primary d4data or is
tagged with what would falsify it. Guides had repriced none of it at time of writing (Maxroll's
own catalog still ships the pre-rework Duelist text).

Evidence tiers: [data] = computed from vendor/d4data 3.1.0.72592 · [ladder] = helltides.com/pit
observed outcomes · [playtest] = Phil's in-game observation · [assumed] = stated inference.

---

## Ladder ground truth (day 3, 43 submissions)

| Signal | Reading |
|---|---|
| #1 | Spiritborn T130 in 5:35 — the one class that **cannot** roll Duelist's Aspect |
| Fastest pace | Barbarian T120 in 4:26 (first Barb entry of the season) |
| Volume+speed meta | Druid Storm/Wolf — 2:03 @ T115 |
| S13 champion | Rogue PenShot re-flavored Cold→Poison post-Umbracrux-fix, T123 |
| **Absent** | **Paladin — zero top-15 entries, day 3, despite unanimous guide S-tier** |

**Gear pull (first of the season, via browser — the JS-wall from S13 is broken):** the fastest-pace
Druid (蓝萌, 2:03@T115, d2core planner `bd=1ZsP`, push variant) runs a **Storm/Wolf hybrid on
Waxing Gibbous** (the axe 3.1.0 doubled: 45–60% + proc 25→33%) **+ Tibault's Will** (the
Unstoppable-window engine) + storm skill core with claw generator, Moni rune in the pair.
Two takeaways: (1) the werewolf-lane item buffs are the real early Druid meta, (2) Tibault's
Unstoppable-engine pattern is meta-wide, not build-local.

**Model coverage gap exposed:** our Druid finder scored the Hunter's-Zenith storm build (×2.8)
and missed the Gibbous/wolf hybrid entirely. The clear-time blindness remains (Druid dominates
pace at modest model scores). Logged for the next pipeline work-list.

---

## VERIFIED FINDS

### 1. Cain's Wild Lightning — Ball Lightning Sorcerer · **CONFIRMED ≈ ×9** · unpriced
- Set `Talisman_Sorc_03` (scout's "Delsere's Wild Strikes" was a stale internal dev name).
- **5-piece capstone** (full talisman commitment): every Shock-tagged hit rolls a
  `Uniform(1%, 750%)`[x] damage bonus **twice, keeps the higher** [data: roll-twice in official
  desc; SF_7 = 3pc? 2 : 1]. Ceiling 400→750 this patch [data: aff arStaticValues=[750];
  reprice :5558] — a clean ~1.6× buff to the mean, **no paired nerf** (SF_6 change verified as a
  benign ratio→absolute refactor).
- E[max-of-2] = 1 + 749·⅔ = **500.33% → ×6.003 sustained average**. Distribution shape uniform
  is [assumed] — desc-consistent, not bytecode-proven.
- Carrier: **Ball Lightning** (many pulses/cast → tight convergence to the mean; Chain Lightning
  legal but higher variance). Bolts an unpriced ×6 onto the S13-proven clean #2 archetype.
- - reworked **Duelist's Aspect** on a no-swap wand: ×1.45–1.65 [data, twice-verified] →
  **package ≈ ×9**.
- 2-piece consolation while assembling: single roll U(1,125) → ×1.63.
- In-game checks: per-hit swing ≈ 8.5× between floor/ceiling rolls; live 5pc tooltip reads ~750
  (catalog's 400 is stale); Duelist buff = stacking *weapon damage* ×10 (clears on swap).

### 2. No-Swap Duelist Overpower (Double Swing) Barbarian · **DOWNGRADED ×20.2 → ×8–14** · mechanism real
The clever core survives adversarial review: a genuinely no-swap chassis hosting three
independent multiplier systems simultaneously —
- **OP nucleus** [data, post-nerf figures verified correct]: stack cap 14, per-stack tempers
  RandomFloat(3.0–4.5)/100, Banished-Lord-style spend-triggered fill (no swap required).
- **Parked-2H Tidal** [data + validated arsenal rule]: Tidal imprinted on an arsenal-parked 2H
  keeps its doubled +6 max-OP while you swing 1H — inactive-weapon legendary powers apply.
- **Duelist** [data]: for Barbarian, `Active_Weapon_Slot` = the arsenal slot; Double Swing's
  hand alternation does **not** clear stacks. ×1.45–1.65 holds on a pure 1H loop.

The inflation was in the OP leg, three cuts:
1. Assumed **8** `Overpower_Damage_Bonus_Per_Stack` temper instances; realistic slot legality
   ≈ 3–4 → additive 1.6–2.2, not 4.32. **Biggest single swing (~2×) — first in-game check.**
2. The Banished-Lord charm's ×2.44 is **crit-only** [data: "Your Critical Strikes deal…"], not
   an all-hits multiplier.
3. 12 sustained OP stacks assumes ~210 Fury/s churn; at 100/s the doc's own curve gives 4 stacks
   (×3.6). Rotation unvalidated.
- In-game deciders, in order: temper-manual slot count → charm crit-gating vs actual crit rate →
  live OP stack counter on a real Frenzy→Double Swing loop → Duelist holds 10 through spam →
  parked Tidal registers + Fortify uptime.

### 3. Phil's Zealous Joust (Zealot Divine Lance Paladin) · modeled + partially playtest-validated
Full model in session scratch (`/tmp/zealot_lance_model.md`); highlights, all [data] unless noted:
- **Converted Divine Lance is PHYSICAL** (mod adds `Damage_Override_Physical`) — Holy%/Ruby lines
  are dead; temper Physical.
- **Cathan's Dauntless Faith 5pc = "Zealot Skills deal 200%[x]" = ×3.0**, the build's anchor
  multiplier. Gate = all five charms [playtest-confirmed]. Chase the **Ancestral_03 Mythic seal**
  (reduces set requirement by 1 → 4 charms + 1 unique charm slot, keeps both Physical +
  Zealot-damage Legendary-pool seals) over the +1-charm-slot seal (which costs a damage seal).
- Aspect core (all owned): 036 (Zealot payload ×2 + Fervor), 084, 038 + Duelist ×1.45–1.65 into
  the open helm slot. Chain product ≈ ×16 always-on at destination (before crit + flail debuff);
  per-cast payload stacking remains the open `skill_coef.py` problem.
- **Faith engine solved** [playtest + data-reconciled]: Moni (DL itself is `Skill_Mobility`-tagged
  → ~100 offering/s from lance spam alone) → Ner (rune-native Concealment: Unstoppable+Stealth,
  no upgrade-gating — verified structurally unlike the Que/Bulwark trap) → Tibault's Will
  (+50 Faith/s + 15–20%[x] in the window+5s tail). Set-agnostic → survives the Iron Conviction →
  Dauntless swap. Residual: Ner's post-patch offering cost (tell: firing rhythm vs its 6s CD).
- Boards Preacher → Fervent (Oath-wired 35%[x] crit dmg + 3% CC per Fervor stack) → Shield Bearer
  (only after Herald returns; block-node = MIN(1,block), everything over 100% block is dead).
- **The ladder's Paladin-shaped hole is unexplained by the data** — Paladin got the biggest buff
  pass and can host Duelist+Cathan stacks. Either the crowd hasn't solved it (opportunity) or an
  unmodeled constraint (defense/clear-time) is binding. Phil is the live experiment.

---

## GRAVEYARD (killed in verification — do not spend a weekend here)

| Claim | Killed by |
|---|---|
| **Arms of Arreat "Resolve × swap" ×29** | Phantom nucleus: Resolve→damage converters exist for SB/Paladin/Druid/Necro — **Barbarian has zero**; Resolve on Barb is pure DR. Honest value ×2.2 sustained swap set (~×4 peak on swap-casts). Also the structural anti-build to no-swap Duelist. |
| Aura-set "CC a boss → 500%[x]" tip | Wrong set (Resolve set `Pala_01`); Phil's interim set is Iron Conviction `Pala_05`. Retracted same-day. |
| Boulder Druid "STRONG tailwind" | Amulet payload flat→coeff rework computes to 0.14–0.42× at reachable ranks — a 60–85% stealth nerf. |
| Oath_Judgement "+900%" | Stack-collapse rescale, product preserved — a wash. |
| "2,877 affix deltas" headline | ~95% schema renumber; real balance ≈150 touches + 18 new. |

---

## Method notes (what this exercise proved)

1. **Raw deltas lie; compute the full term.** Three sign-inversions in two days (Judgement,
   Boulder, OP double-count) + two stale-catalog traps (Duelist twice — once by the verifier that
   had just diagnosed the same trap on another item). KB lesson id 1; stale-catalog check is now
   mandatory before any "fabricated" verdict.
2. **Rune invocations run the un-upgraded base skill**; the rune *tooltip* is the authoritative
   effect list (Que/Bulwark = Barrier only; Ner = Unstoppable explicit).
3. **The browser breaks the planner JS-wall** — per-clear gear is now extractable ground truth
   (d2core needs `www.` + JS rendering).
4. Verification pattern that worked: Sonnet breadth (cheap sweeps) → Fable judge/verifiers →
   live supervision catching the verifiers' own errors. Trust lives in the loop, not the tier.

## Next work-list (from this exercise)
1. Payload-level NET repricer (headline = evaluated old→new at fixed sLevel; field diffs demoted).
2. Per-stack × max-stack auto-pairing in the chain extractor (KB lesson 1).
3. Wolf/hybrid Druid coverage (the missed Gibbous meta build) + clear-time modeling (standing gap).
4. CI: provision vendor/d4data so reprice tests stop silently skipping.
5. Calibration-anchor fixture restore (data-root injection point in decompose).
6. Stale-catalog guard: name/desc lookups must check vendor-vs-catalog version skew before verdicts.
