# Season 14 Board — Addendum: final verdicts (batch 2) + structural sweep

# DELIVERABLE 1 — BOARD ADDENDUM (finalist verdicts, batch 2 of 2)

## Verdict rule applied
Worst lens wins: any REFUTED → refuted; otherwise the lower corrected score stands. Where lenses disagreed, the pick and one-line reason are stated.

## Final board (all 9 finalists)

| # | Finalist | Class | Claimed | Final verdict | Corrected |
|---|----------|-------|---------|---------------|-----------|
| 1 | Delsere's/Cain Wild Lightning | Sorc | ~x9 | **CONFIRMED** (prior batch) | ~x9 |
| 2 | No-Swap Duelist Overpower (Double Swing) | Barb | — | **DOWNGRADED** (prior batch) | x8–14 |
| 3 | Full Arms of Arreat | Barb | — | **REFUTED** (prior batch) | — |
| 4 | Overpower Necro nucleus (Bone Spear/Sever/Blood Lance) | Necro | x14.5 | **DOWNGRADED** | **x3.5** |
| 5 | Eagle Kiting — Quill Volley + Spirit04 | Spiritborn | x4.5 | **DOWNGRADED** | **x3.6** |
| 6 | Dread Claws / Terror Swarm (Warlock Set 03) | Warlock | x9.0 | **DOWNGRADED** | **x3.0** |
| 7 | Duelist's Juggernaut (S14 Guardian Mythic chest) | Paladin | x10.5 | **DOWNGRADED** | **x3.0** |
| 8 | Everflame Heat/Overheat Pyromancy | Sorc | x3.18 | **DOWNGRADED** | **x2.05** |
| 9 | Storm Druid — Hurricane echo-nuke x Duelist's no-swap | Druid | — | **UNVERIFIED — no lens results supplied**; see revision flag: its Duelist's [x] layer is presumptively dead (same rework that killed Everflame's x1.55 leg) | pending |

Board headline after correction: the verified batch collapses into a x2–3.6 band. Nothing in this batch touches Wild Lightning's ~x9; the corrected board leader is unchanged.

---

### 4. Overpower Necro nucleus — DOWNGRADED x3.5
**Lens split: term-audit 12.8 vs engine-uptime 3.5. Engine wins** — the term lens verified that every number is post-nerf and the arithmetic recomputes exactly ((1+7×0.045×14)×(1+0.12×14)=14.50), but holding 14 OP stacks (4s duration, `Overpower_Power.pow.json` SF_1) requires ~240 essence/s sustained against a realistic Necro throughput of 60–120/s; the build doc's own 100/s sensitivity row prices x3.3 (rule 5: ceilings need engines).
**Corrected numbers:** x3.5 boss-realistic (band ~3.3–4 in density). Term-lens ceiling with the x7→~6 temper-instance haircut is 12.8 — reachable only if the essence engine materializes, which has no Necro precedent.
**Secondary haircuts both lenses agree on:** temper instance count marked "[given; slot legality unchecked]" in the build doc itself, duplicate-affix rules cap ~6 instances; Tidal +6 assumes 100% Fortify uptime (cap falls 14→8 without it, package to ~6.9); Red Blessing 4→2 nerf is real but not in this chain.

### 5. Eagle Kiting (Spiritborn) — DOWNGRADED x3.6
**Lenses agree on the kill, differ only on pricing (4.5 ceiling vs 3.6 expected); 3.6 stands** as the uptime-weighted number ((1+0.9×0.5)×(1+0.75×2.0)≈3.6) since Quill Volley is a stationary cast and the x3.0 term only covers casts inside the 1.5–2s post-movement grace.
**The structural kill (both lenses independently):** the "two independently-equippable [x] charms" premise is FALSE. `base/meta/SetItemBonus/Talisman_Spirit_04.set.json` (snoID 2299107, "Kwatli's Grace") gates 04_01 at 2pc and 04_03 at **5pc** — the x3.0 term costs all five set sockets, foreclosing every other set nucleus. The scorer's no-combo-gate grep missed it because SetItemBonus is git-only, not in the working tree. Arithmetic and nerf-accounting (60→50 priced; 50→35 is the MS rider, damage term untouched) both survive.

### 6. Dread Claws / Terror Swarm (Warlock) — DOWNGRADED x3.0
**Lens split 4.5 vs 3.0; 3.0 wins** — the term lens priced the boss bracket at x4.5 but conceded the ~6-cast stack budget; the engine lens quantified stack income (~0.3–1.5/s) vs consumption (~2–4/s) → 30–60% boss-cast coverage, giving ~x2.75–3.8.
**Agreed kill:** the x2.0 Dominated leg is dead on Pit bosses — 03_01 buff 5 is hard CC (dwCCFlags=1, staggerMultiplier=2), converts to stagger on CC-immune targets. x9 survives only as trash-pack ceiling; ladders are gated on the boss.
**Cleared kill-vectors:** Warlock05_01 nerf is Set 05, not this chain; reprice-doc Warlock01_01 keying is a generator bug. The x4.5 leg has genuine op-7 evidence (`Multiplicative_Warlock_Shadowform_Damage_Bonus` in Warlock_Shadowform.pow SF_6).
**Recoverable upside:** 03_01 buff 6 (no CC flags) may be a separate Dominated damage-marker that lands on bosses — the decisive client check; restores toward x9 if true.

### 7. Duelist's Juggernaut (Paladin) — DOWNGRADED x3.0
**Lens split 5.5 vs 3.0; engine wins on rule 2** — the chest's target attribute `Paladin_Juggernaut_Damage_When_Spending_Resolve` is tempered-writable (Tempered_Generic_DamageWhenSpendingResolve_T1-3), eAttribOperator=0, no op-7 marker → additive-bucket read is the defensible default; the term lens itself conceded the finalist's mult position was asserted, not derived.
**Three independent cuts, both lenses:** (1) the 16-point cap is phantom — base pool 8, only live raisers are Talisman set Pala01_02 (+2) and +1 tempers; Paladin_Talent_Valor_08 is a CUT talent (rule 4); realistic pool 10–12; (2) bucket position unsupported (above); (3) engine — Resolve consumed on hits taken (Spiritborn_Gorilla model), 5s stack windows, ~40–60% uptime.
**Corrected band:** 1.9 (additive read) – 3.7 (charitable [x] read at pool 12, 60% uptime, Duelist 1.45x). Center x3.0.
**NEW downside from the structural sweep (post-verdict):** the potency=2 assumption both lenses used is contradicted — see Structural Report item 1. If potency is 0 as shipped, the chest term drops to the 0.04–0.06 RNG fallback and the band's floor drops toward ~1.9 even on the charitable bucket read.
**What survives:** Resolve is real skill-wired machinery (not the Barb phantom), Oath data lives in Paladin.pcl (core class, not the cut tree), Duelist's x2 is Paladin-equippable.

### 8. Everflame Heat/Overheat (Sorc) — DOWNGRADED x2.05
**Lens split: term-audit DOWNGRADED 2.05 vs engine-uptime CONFIRMED 3.18. Term lens wins** — the engine lens explicitly deferred Duelist's magnitude as "a pricing-lane item," and the term lens did that pricing: `legendary_barb_005_x2` was reworked in 3.1.0 (reprice doc :1031-1036, :7889-7893) into a stacking **flat weapon-damage add** (0.045+(rank-1)×0.001 × Weapon_Damage_Min/Delta, 10 stacks/3s) — no reading yields x1.55, so the leg dies and 3.18/1.55 = 2.05.
**What's confirmed by both:** Heat 7%/stack ×15 = x2.05 (live arStaticValues [7,15,1,3,0.5]); no paired nerf — decay actually softened post-patch. **Corrections to the record:** Overheat = "Heat's bonuses tripled" → burst x4.15 not x6.15 (claimed x9.53 ceiling ~1.48x inflated); Overheat needs **5pc** not 3pc (same SetItemBonus blind spot as Eagle Kiting).
**Unpriced upside:** 5pc Overheat sawtooth time-average plausibly ~2.5–3.0 if Incinerate tick Heat-gen is fast — client check, not priced.

---

## Consolidated client checks (deduped, by candidate)

**Necro OP nucleus:** (1) Banished Lord charm tooltip — crit-gating (all OP hits vs crits-that-OP) and literal 4-stacks-per-275-essence; (2) Talisman UI — can Banished charm + ≥2 Generic_05 set charms socket simultaneously (seal enable-condition; if they compete, cap raiser vanishes, cap→10); (3) tempering bench — real slot count for the OP-per-stack manual on Necro (7 claimed, ~6 plausible, could be weapon-only) and whether 2H doubles temper values; (4) OP counter tops at 14 with package / 4 without; (5) measured essence/s — x11.7 needs ~210/s demonstrated; (6) Tidal "while Fortified" wording + realistic Fortify uptime.

**Eagle Kiting:** (1) talisman UI accepts all 5 Kwatli's Grace charms and the 5pc line activates (6 sockets = 5 set + 1 unique per Phil's live UI — confirm); (2) live tooltips show 50%[x] / 35% MS + 200%[x] (retune shipped); (3) stutter-step loop keeps the 04_03 buff up through Quill Volley's cast animation; any standstill >1.5s collapses to x1.5.

**Warlock Set 03:** (1) DECISIVE — does the +100% Dominated damage apply to CC-immune Pit bosses (buff-6 marker vs buff-5 CC separation, undecidable from data); (2) does Shadowform's shard/Mastermind class-mechanic option exist in the live client (rule-4 family); (3) do 03_02 Sigil trails grant stacks and at what rate (only plausible boss-phase engine); (4) stack count 6 base, behavior at 0; (5) 3pc tooltip shows 350%[x]/100%[x]; (6) what 03_01 SF_1=0.72 controls.

**Paladin Juggernaut:** (1) DECISIVE ×2 — Mythic chest tooltip: 18%/point (potency=2) vs 6% (potency=0, structural-sweep reading), and "x%" vs "+%" per point — together these swing the verdict across ~1.9–3.7; (2) what consumes Resolve live (hit-taken vs spender) + 5s stack duration; (3) Juggernaut Oath selectable, tooltip [+] vs [x] on the 80%; (4) Max-Resolve temper exists at bench + Pala01_02 2pc in Talisman UI (without both, pool caps 8); (5) Duelist's x2 stack trigger with 1H+shield.

**Everflame:** (1) reworked Duelist's live tooltip on Sorc — what the 10-stack buff actually grants (kills or resurrects the x1.55 leg); (2) Overheat = tripled-Heat (x4.15) vs separate 200%[x], 6s window, Heat wipe on expiry; (3) Heat per Incinerate tick vs cast (ramp time, sawtooth average); (4) set thresholds 2/3/5 live; (5) Heat [x] bucket confirmed in damage tooltip; (6) does the T110 ladder Fire Incinerate Sorc run Everflame (live existence proof).

## Graveyard (one-liners)

- **Arms of Arreat (Barb)** — REFUTED, prior batch: chain relied on phantom Resolve wiring that does not exist for Barb.
- **Everflame's Duelist's x1.55 leg** — component-refuted: `legendary_barb_005_x2` reworked to flat weapon-damage stacking; stale Maxroll attack-speed desc was never the live item.
- **"Two-charm splash" Eagle Kiting premise** — dead: Kwatli's Grace is a 2/3/5-tier 5-piece set; the multiplier costs the whole talisman identity.
- **Warlock Dominated x2 on bosses** — dead pending client check: hard CC converts to stagger on CC-immune targets.
- **Paladin 16-Resolve cap** — dead at live itemization: only raisers beyond base 8 are +2 set and +1 tempers; the +MaxStacks talent is client-cut.

---

# DELIVERABLE 2 — STRUCTURAL REPORT: 3.1.0.72592 system-level changes, ranked by model impact

## 1. S14 Mythic UniquePotency — LIVE CONTRADICTION between our own passes (highest urgency)
The structural sweep and both Paladin verifiers disagree on whether the new Mythic potency system is active:
- **Structural sweep:** `S14_Mythic_UniquePotency` has **zero writers** anywhere in shipped data (grep for signed id -2147483368: only definitions match) → the conditional `(potency>0)?0.06*(1+potency):RNG` on `Chest_Unique_Paladin_001.aff.json:55-56` is dead code as shipped; the chest behaves exactly as pre-patch (0.04–0.06 RNG).
- **Both Paladin lenses:** DataAttributes `nDefaultIntValue=2` → potency defaults to 2 → 0.18/point, no writer needed.
These cannot both be right. A third reading (consistent with "Mythic crafting empowers a unique") is that potency is written at runtime by the craft itself, which no static-data grep would find. **The Mythic chest tooltip check is the single highest-value client check on the board** — it decides both this system's liveness and the Duelist's Juggernaut floor. Until then, treat every S14_Mythic-dependent term as UNVERIFIED-IN-CLIENT. Related inert scaffolding: `Amulet_Unique_Spiritborn_102` has the identical rewire; new standalone 20% CDR Mythic affix has no consumer; new families S14_CoreStat_Unique_All / X2_LH_Resource / Uniq_Attack_Speed are pure additions.

## 2. Talent-cut boundary: confirmed 100% client-side, gap unchanged
`SkillTreeRewards.gam.json` is **byte-identical** d9d723ed→HEAD (md5 match, 2360 entries, zero commits touch it) while 41 other GameBalance files churned — the null result is real, not tooling failure. The S14 point-cluster tree is pure UI; all 48 Paladin_Talent_* powers persist unchanged in data. **Consequences:** (a) rule 4 stands exactly as written — nothing this patch resolves keystone reachability; (b) Coat of Arms (KeyPassive_1) and Path of the Penitent (KeyPassive_2, the Zealot enabler) are mechanically unchanged in data but reachability is still UNVERIFIED-IN-CLIENT — the Storm Druid/Zealot-Lance-adjacent chains and finalist #9 inherit this flag; (c) the cut Valor_08 talent is what kills the Paladin 16-Resolve cap (board item 7). No live-planner Oath/keystone check has yet been run; it gates every keystone-dependent conclusion we hold.

## 3. Talisman set-piece thresholds live OUTSIDE the extracted tree — systematic scorer blind spot
Piece-count gates (2/3/5) are stored in `base/meta/SetItemBonus/*.set.json` — git-only, absent from GameBalance and the working tree. This single gap produced **two independent verdict-relevant misses in one batch**: Eagle Kiting's "no combo-gate" false pass (Kwatli's Grace 5pc) and Everflame's Overheat mis-attributed to 3pc (actually 5pc). `kb/graph/talisman.py` already documents the gap. **Process fix, mandatory:** every talisman-set chain must read its .set.json via `git -C vendor/d4data show`; Condition/*.cnd.json greps are insufficient. The Ancestral_03 seal-pool chase is otherwise unaffected: seal quality pools (Ancestral/Legendary/Normal/PreTorment), set roster, charm affix groups all byte-identical this patch.

## 4. Duelist's Aspect x2 rework — cross-cutting repricer
`legendary_barb_005_x2` changed from "30+rank attack speed" to a 10-stack/3s buff of **flat weapon-damage adds** (0.045+(rank-1)×0.001 × Weapon_Damage_Min/Delta). Affected conclusions: Everflame's x1.55 leg (killed, board item 8); **Storm Druid finalist #9 (its "Duelist's no-swap layer" must be repriced before any verdict)**; Barb Double Swing's Duelist's layer (prior x8–14 verdict — recheck which version and what pricing it used); Paladin Juggernaut's x1.45–1.5 layer (both lenses priced it without a derived magnitude — same rework applies). Maxroll's desc is pre-rework attack-speed text: rule-3 stale-catalog trap, confirmed again.

## 5. Rune costs: Ner unchanged — Moni+Ner engine pricing stands
Exactly two real cost changes in the 52-rune roster: **Vex 100→300** (3x, class-agnostic BonusToAllSkills — entry price up for any build using it) and **Prid 250→500** (Warlock-only). **Ner stays 600, Que stays 300, Moni/Igni/Tam/Poc unchanged**; no gen-rate changes possible (condition powers have nFormulaCount:0 — hardcoded triggers). No runes added/cut. Diff trap flagged: 47/52 rune files show byte-diffs that are purely the +3 attribute-ID cascade from three new DataAttributes — not a rune retune.

## 6. Temper slot-legality: unchanged, and still unverifiable from data
`TemperRecipeFamily.gam.json`, `TemperedItemLabelGroups.gam.json`, Masterwork tiers: zero diff. The OP-per-stack temper affixes (Tier1-3) are class-unrestricted with empty arAllowedItemLabels — actual slot legality is enforced by Recipe files **absent from the vendor dump**. Consequences: the Barb and Necro OP temper-instance counts (x7 claimed on both) were not broken by this patch but were never data-verifiable; this is now the same unpriced assumption in three separate finalist chains. Only the bench/live-planner check settles it.

## 7. Paragon: two real changes in an ocean of renumbering noise
- **Paladin_Rare_008**: damage-reduction% → DoT-damage% formula swap — the only genuine Paladin node change; irrelevant to direct-hit chains, flag for DoT-leaning Judgment variants.
- **Warlock board 03 + Rare_018**: 3 slots retargeted Generic_Magic_DamageInDemonform → Generic_Magic_MaximumDominance; Rare_018 swapped Demonform damage → flat +2 max resource. **Any existing Warlock Demonform model routing through board 03 needs revision.**
- New op-7 glyph affix `MultDmgPercentbyDamageType_ShadowCold_Legendary` (swapped into Rare_078_Willpower_Side) + search-tag widenings (Keyword_Overpower, Search_Cold, SpiritFeather, ArrowStorm, Injured) — new multiplier surface worth a scanner pass next epic.
- Noise filter: ~275/280 touched paragon files and 6144/6145 affix files are pure schema-bump/ID-shift noise (new trailing arMaxLegendaryRanks slot, empty arAffixTags, +3 eAttribute cascade). Bake this into diff tooling before next patch or every sweep over-reports.

## 8. New Fire+Holy bucket + Ruby retarget
`Bucketed_Multiplicative_Damage_Type_FireHoly` inserted (ADDITIVE per rule 2 despite the name) and all Ruby gems (01–09) retargeted onto it — rubies now feed Holy as well as Fire. Relevant to any Fire/Holy hybrid Paladin pricing; already in the reprice doc, don't double-count.

## Explicit revision flags on held conclusions
1. **"OP genuinely wins on Necro"** (cross-class re-score residual, 2026-06-13): the engine-corrected x3.5 on the OP Necro nucleus undermines it — the Necro OP crown assumed stack sustain the essence economy cannot fund. Re-examine before it's cited again.
2. **Banished Lord**: the **worn amulet** was halved (5.33–6.67%) this patch; the talisman **charm** is unchanged at 12%/stack. Any model still referencing the worn amulet needs repricing; the charm-based Necro chain is correctly priced.
3. **Storm Druid finalist**: no verdict, and its Duelist's layer is presumptively mispriced (item 4) — do not carry it forward at its scored value.
4. **Barb Double Swing x8–14**: recheck its Duelist's pricing against the rework before final board publication.
5. **Duelist's Juggernaut x3.0**: carries the potency contradiction (item 1) as a live downside to ~1.9.
6. **Scorer tooling**: (a) add SetItemBonus git-reads to set-gate checks; (b) add the schema-bump/ID-cascade noise filters; (c) reprice-doc generator has a set-key collision bug (Warlock01_01 vs 03_01) — fix before next patch window.
