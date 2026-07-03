# Meta-build validation scorecard — 2026-06-16

The off-season program's gauge: does the model **reproduce** the known meta builds —
i.e. does it PRICE each build's carry mechanism, or is it blind? Turns the
cross-class re-score thesis ("the season is decided by named `[x]` chains the
model can't see") into a **re-runnable number** that roadmap #3–7 progress is
measured against.

- **Substrate:** workflow `wf_db882415-02d` — 8 ground agents (one per class) +
  8 adversarial verifiers, all `grounded=true`. Each class's carry mechanisms
  (from `cross-class-rescore-2026-06-13.md`, grounded in leaderboard + d4data,
  **not guides**) were resolved to concrete d4data SNOs and checked against the
  current model. Harness: `kb/graph/meta_validation.py`; lock: `tests/test_meta_build_validation.py`; fixture: `tests/data/meta_build_validation.json`.
- **Status taxonomy** (objective, re-runnable): **scored** = the scorer prices it
  as a real damage component (`damage_payoff`/`cap_raiser`/`per_stack_mult`/`support`);
  **remainder** = a scanned damage mult the graph KNOWS but does not price (the
  named-`[x]`-chain gap — `tagged_mechanic` tag-association or no multiplicative
  bucket); **absent** = the model never sees it (script-formula-only mechanic, or
  a label that resolves to no SNO).

## The headline number

**6 / 8 classes BLIND, 2 PARTIAL (Barbarian, Paladin), 0 fully reproduced.**

| status | count | meaning |
|---|---|---|
| **scored** | **3** | the scorer prices it — and ALL 3 are OP/Resolve (Barb OP cap-raiser, 2× Paladin Resolve). The scorer's bias, not the meta. |
| **remainder** | **23** | graph-known but unpriced — **the named-`[x]`-chain gap.** The dominant work-list. |
| absent | 9 | script-formula-only (Ball Lightning pulses, crit→instance, Eaglehorn double-hit) or item-affix/attribute the scorer's catalogs don't carry |
| unresolved | 8 | cross-class-doc *descriptive labels* (Boundless, Hematolagnia, Writhing) + family-name/no-SNO rows that resolve to no real affix SNO — the real carries resolved to other SNOs |

The model prices the carry on **zero** of the 8 meta builds. The 2 "partial" are
the OP/Resolve nuclei it already over-indexes on — exactly the coverage artifact
the cross-class re-score named.

## Per-class

| Class | Build | Verdict | Carry statuses |
|---|---|---|---|
| Sorcerer | Ball Lightning | **blind** | 1 remainder (`1HFocus_Unique_Sorc_100` BL-`[x]` focus, graph-linked, bucket-unassigned), 3 unresolved (crit-mult/instance-count/Boundless) |
| Druid | Companion/Wolf | **blind** | 6 remainder — the ENTIRE companion `[x]` chain (Storm's/Shepherd's/Stampede/Accord/Ursine + companion-count) exists, graph-links, none priced |
| Barbarian | Minion / CotA | partial | 1 scored (OP cap-raiser `legendary_necro_109`), 3 remainder (summon-mult + WW snapshot), 4 absent. Banished Lord charm shows **remainder at the SCORER level** (decompose prices it via per-stack — separate layer) |
| Rogue | Penetrating Shot / Cold Imbue | **blind** | 1 remainder (Eaglehorn), 2 absent (imbuement scaling = attribute; crit→instance = script-formula) |
| Necromancer | Blood Wave (Hematolagnia) | **blind** | 3 remainder (Blood-conversion `[x]` mults exist, unpriced), 1 absent (Kessime's), 1 unresolved (Hematolagnia label) |
| Spiritborn | Evade Counterswarm | **blind** | 3 remainder (swarm/Rushing-Claw/poison aspects), 1 absent, 1 unresolved (Writhing). Model's #1 nucleus is a **cross-class Resolve LEAK**, not a real SB engine |
| Paladin | Clash / Condemn | partial | 2 scored (Resolve cap-raiser + per-stack payoff — priced kinds), 2 absent (Condemn skill, uncapped-stack `[x]`), 1 unresolved. The Resolve owner is the gap-#7 cross-class leak |
| Warlock | Apocalypse (Sigil) | **blind** | 6 remainder (Rite-of-the-Nameless set + Seed/Dirge + Worldbreaker/Fleshwrit), 1 absent. The whole Sigil-`[x]` engine is unpriced |

## Ranked work-list (by leverage = builds unblocked)

The 23 remainder carries do NOT all unblock from one fix — they split into three
distinct scorer gaps (decomposed below; PR #70 review caught the original
"#1 unblocks all 23" overclaim). Unblock leverage in carry-count:

1. **Named-`[x]`-chain scorer pricing — 13 carries.** Price the **scope-matched**
   `desc_has_xmult` affixes the graph already links to a build's skill but leaves
   bucket-unassigned (Sorc BL focus; Druid Storm's/Storm-seal/Stampede; Necro
   Blood-conversion trio; Spiritborn swarm/Rushing-Claw aspects; Warlock
   Fleshwrit/Seed/Dirge). 2b/2c already RESOLVE these scopes (specific_skill /
   skill_tag / damage_type) — the missing piece is `score_nuclei` pricing them
   (2c wired the resolver into decompose, not the scorer). The dominant single
   fix, but it is 13/23, not all of them. (gap #1; roadmap #3)
1b. **Set-tier scorer consumption — 3 carries.** The scorer never reads
   `scan_set_tier_mults()`, so set-tier `[x]` carries stay remainder regardless of
   #1 (Barb Call-of-the-Ancients set `Talisman_SetPower_Barb05_01`; Warlock Rite
   of the Nameless 2pc/5pc `Talisman_SetPower_Warlock04_01/_03`). Distinct fix:
   feed set-tier mults into the nucleus scorer.
1c. **Oblique-subject scope recovery — 6 carries.** The carry's skill name is a
   disconnected sentence subject descshapes never connected, so the mult has
   `scope=None` → resolves global → list-don't-fold (Druid Accord/Ursine/
   companion-count, Rogue Eaglehorn `2HBow_Unique_Rogue_100`, Warlock Worldbreaker,
   Barb Frozen-amp). #1 is scope-*matched* and cannot flip a None scope. This is
   the deferred roadmap-#2 oblique-subject-recovery item (KNOWN_GAPS).
2. **Cross-class graph-hygiene** — `Spiritborn_Gorilla_Passive` Resolve token +
   `Paladin_Juggernaut` tempers bleed into Sorc/Druid/Necro/Paladin as spurious
   nuclei (confirmed: the Resolve family ranks top-4 with that owner on FOUR
   non-Spiritborn classes). Fixing it reveals Spiritborn's real nucleus and
   de-corrupts the Paladin Resolve owner. (gap #7)
3. **Script-formula / instance-count mechanics** — the 9 absent carries (Ball
   Lightning orbit pulses, crit-rate→instance-count, Eaglehorn double-hit). The
   scorer reads no script formulas / PowerNode payload magnitudes — structural.
   (gaps #2/#5)
4. **Uncapped-stack** — Paladin Resolve capped at 11 in `nucleus_magnitude`; the
   real Clash build runs 70+ (≈10× undercount). (gap #6)

**Notes, not fixes:**
- The 6 `unresolved` carries (Boundless, Hematolagnia, Writhing) are the
  cross-class doc author's *descriptive labels*, not real SNOs. The actual
  carrying items resolved to concrete SNOs (e.g. `1HFocus_Unique_Sorc_100`).
  Don't chase the labels.
- The Banished Lord charm (`Amulet_Unique_Generic_101`, the 24th remainder
  reading) is bucket-scoped ('Critical Strikes') and **already priced by
  decompose** via its charm twin's per-stack path — it reads `remainder` only at
  the SCORER level (the scorer-vs-decompose distinction); no fix needed.

## What 2a–2c bought (and didn't)

Roadmap #2 wired the scope resolver into **decompose** (build estimate), not the
**scorer**. So per-class nucleus rankings are unchanged — the blindness above is
the pre-#3 baseline. The validation suite now makes that blindness a number:
when work-list item #1 lands, remainder carries move to scored, the locked
baseline test fails, and we re-baseline with the diff. That's the gauge.

---

## UPDATE — work-list #1 landed (named-[x] scorer pricing), 2026-06-16

`score_nuclei` PASS 2.7 now prices the scope-matched named-`[x]` mults the
stack-family model was blind to: each REMAINDER scoped mult whose scope resolves
(2b) to a specific_skill / skill_tag / damage_type becomes a priced
`damage_payoff` on a **scope-keyed nucleus** (a Ball-Lightning nucleus, a
Skill_Fire nucleus, a poison nucleus…). Surgical — only currently-unpriced mults
are touched; existing stack families are untouched (`bucket`/compound/`None`
scopes excluded to avoid the additive crit/vuln/OP double-count).

**The gauge moved (the whole point):**

| | post-#2 | post-#1 |
|---|---|---|
| scored | 3 | **16** (+13) |
| remainder | 23 | **10** (−13) |
| verdicts | 6 blind / 2 partial / 0 agree | **1 blind / 6 partial / 1 agree** |

The 13 scope-matched carries (Sorc BL focus; Druid Storm's/Storm-seal/Stampede;
Necro Blood-conversion trio; Spiritborn swarm/Rushing-Claw aspects; Warlock
Fleshwrit/Seed/Dirge) all flipped remainder→scored. 5 classes went blind→partial;
Rogue stays blind (its carries are script-formula/absent, not in this fix).

⚠️ **`agree` ≠ solved.** Sorcerer reads `agree`, but that means it scores its one
**checkable** carry (Ball Lightning focus) — its other 3 mechanisms (crit-mult,
instance-count, "Boundless") are `unresolved` labels excluded from the verdict.
`agree` here is "reproduces its checkable carry", NOT full meta reproduction. Read
the headline as "1 blind / 6 partial / 1 agree-on-checkable", not "Sorc solved".

**Anchors byte-identical** (Paladin 1.48 / WW Barb 10.6 / Banished 25.864) — the
scope nuclei rank #4–5 (count score 4–8) BELOW the OP/Resolve coverage artifact,
so decompose's nucleus pick is unchanged. The carries are now **visible**, but
the count-based scorer still ranks the generic OP #1 — the magnitude-correct
ranking (so a Skill_Fire nucleus could outrank generic OP — Sorc's already scores
8 vs Vulnerable's 16) is **roadmap #5** (scorer re-architecture), deliberately not
this fix.

**The 10 remaining remainder** are the other two fixes: 3 set-tier mults (#1b —
scorer must consume `scan_set_tier_mults()`), 6 scope=None oblique-subject carries
(#1c — scope recovery), + the Banished charm (bucket-scoped, already
decompose-priced). #1 did exactly its 13; #1b/#1c are next.
