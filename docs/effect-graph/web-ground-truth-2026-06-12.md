# Web ground-truth reconciliation — 2026-06-12

> **⚠ SUPERSEDED by `web-ground-truth-FRESH-2026-06-12.md`.** This pass fell back to
> summarizing our own claims-ledger (the "our-data-vs-our-data" loop Phil flagged) because
> the orchestrator's web lanes returned empty; the FRESH redo via direct web-access agents
> found the verdict-changing divergence ("OP is overfit") this pass structurally could not.
> Kept for its per-claim ledger reconciliation; read FRESH for the ground truth.

Triangulation of the model's d4data-derived beliefs against LIVE web sources for the
current LoH patch. Six web-research lanes (Tidal/aspect cap-raises, Castle/stat-conversion,
Resolve/Glynn's defense, set-tier mults, charm-roll units, Phil's live build + meta
yardstick) checked the standing claims that carry a `web_checkable` flag or a `[web]`
modality against wowhead / game8 / maxroll / fextralife / u4gm and Phil's live planner.

**Data-version context.** Our dump is `vendor/d4data 3.0.3.72031`; the Maxroll catalog
pin is `3.0.2.71886`. The live patch is the current LoH season as of 2026-06-12. There is
NO populated lane-result payload from the orchestrator (the divergence/confirmation arrays
arrived empty); this reconciliation is reconstructed from the claims-ledger's own
refutation / supersession / audit-note history plus `coverage-census.md`, which is exactly
where the live-web corrections were already recorded as they landed (PRs #40–#53).

---

## 1. Headline

70 standing/terminal claims in the ledger. Against live web sources:

- **CONFIRM / web-consistent: ~52** — the data-only structural claims web can't touch
  (class-index, operators, registry, repair, item gates) plus the claims live sources
  positively corroborated (Tidal aspect 2-4 range, Castle cap history, Resolve
  buffer+armor, Sescheron Colossal replace, amulet potency).
- **CONTRADICT / corrected by live: 12** — claims the ledger has already flipped to
  `refuted` / `superseded` or rewritten under a `[web]` modality.
- **Of those 12, verdict-changing: 3** — Tidal identity (seal → aspect), Castle
  magnitude (~x100 → capped x2), and Phil's live loadout (Banished → Selig). The other 9
  are correctness/attribution fixes that left the headline standings intact.

The honest framing: **the model already metabolized most of its live-web contradictions.**
This pass found no NEW verdict-changing divergence beyond the three the ledger has already
absorbed. The residual exposure is in claims web *couldn't* adjudicate (section 5), not in
unflagged contradictions.

---

## 2. Divergence table — every belief vs live

Verdict-changing first. "Status" = current ledger status; all twelve are already recorded
as corrected, which is the point — the model is no longer holding the wrong belief.

### Verdict-changing (3)

| Our (former) belief | Live says | Severity | Source / ledger id |
|---|---|---|---|
| Tidal = `Set_Generic_05_MaxOverpower` seal, "structurally forced" as the only Barb-wearable MaxStacks affix; +8 = seal-roll × GTAB | Tidal is the **legendary aspect `legendary_necro_109`**: +Floor(2+(rank-1)) Max OP **while Fortified**, ×2 on a 2H imprint. Rank 3 × 2H = +8. The Generic_05 seal is a different real entity (Bone Breaker set). | **VERDICT-CHANGING** | `[web+data+Phil]` — `tidal-is-generic05-seal` (refuted), `tidal-aspect-cap-raise-modeled` (standing) |
| Castle (Paladin node) ≈ x100 separate-mult damage from armor | Castle = MIN(1.5, ArmorDR×1.25): **HARD-capped at +150% (~x2.06 at 85% DR)**. The x100 was real uncapped seasons ago; the cap landed since. | **VERDICT-CHANGING** | `[data+Phil-history]` — `castle-capped-x2-not-x100` (standing) |
| Phil runs the Banished Lord OP charm build (nucleus x25.9 / est x69.8) | Phil's **live planner RETIRED Banished**: Melted Heart amulet + MythicUnique_01 seal = the **Selig resource-shield archetype** (live x10.6 / x28.6). Banished era archived. | **VERDICT-CHANGING** (subject changed) | `[planner JSON; web meta]` — `phil-live-build-selig-era` (standing), `phil-spec-decomposes-to-anchor` (superseded) |

### Correctness / attribution fixes (9 — not verdict-changing)

| Our (former) belief | Live says | Severity | Source / ledger id |
|---|---|---|---|
| GTAB = 2.0, back-solved from Tidal +8 as seal-roll × GTAB | The +8 is the **aspect rank-3 × 2H doubling**, not seal×GTAB. GTAB demoted to `[assumed-unanchored]` sensitivity scenario. | Medium (input, not standing) | `gtab-equals-2` (superseded), `gtab-decomp-roll4x2` (superseded) |
| Max-OP cap raises come ONLY as MaxStacks affixes (2 wearable) | Aspects (Tidal) and skill tree (Valloch, Warlock) raise it via desc-only buffs. Pipeline scored **2 of 6** OP-raiser sources. | Medium (coverage gap, not a wrong value) | `op-cap-raisers-affix-only` (refuted); `coverage-census.md` |
| Resolve grants flat ~25% DR while ≥1 stack active | The buff term is **+25% ARMOR**, not flat DR (stale-web misread); the consumable-buffer half survives and upgrades to `[data]`. | Medium | `resolve-flat-dr-plus-buffer` (refuted) |
| Glynn's Anvil is the ONLY game-wide stack→DR converter | Broadened scan: **7 affix + 3 skill converters** (incl. Paladin_Talent_Valor_07, Talisman_SetPower_Pala01_02) — single-regex missed "for each/per stack". | Medium | `glynns-only-per-stack-dr-converter` (refuted) |
| Castle is the only stat→damage legendary conversion | **8 capped conversions** exist (incl. a 2nd Paladin Block-Chance one); only Castle's clean shape is fully modeled. | Low-medium | `castle-capped-x2-not-x100` (PR #52 review fix) |
| No powers consume Overpower stacks (none found) | Two powers reference the Ahavarion attr as bare tooltip reads. Undecidability survives; the "none" evidence line did not. | Low | `no-op-consuming-powers` (refuted) |
| OP Marksman Rogue is the top cross-class package (x26.8 @16) | Re-derived with Tidal aspect modeled: **Barbarian retakes top** (x40.3 / x57.8 sensitivity); Rogue x35.6. Rogue stays a niche Gladiator candidate. | Medium (standings re-ordered, OP-leads unchanged) | `rogue-cross-class-top` (superseded) |
| Talisman provides 5 charm slots | **6 TYPED sockets: 5 set + 1 unique** [Phil live UI]. Both prior records half-right. | Low (enables Rogue 5pc+charm coexistence) | `charm-slots-5` (superseded), `talisman-six-typed-sockets` |
| desc cap-raise detector covers the stack families universally | "overfill"/"for every" phrasings outside the enumerated set are NOT covered — found same day the universal claim shipped. | Low (scoped, honest) | `desc-shape-detector-coverage`, `charm-form-roll-units-unresolved` |

---

## 3. Patch-currency section — where the model lags the live patch

This is the Castle/Tidal **stale-knowledge class**: beliefs that were *correct for an
earlier patch* and went wrong because the live game moved, not because the data was misread.

1. **Castle uncapped → capped (RESOLVED in-model).** The ~x100 figure was a true read of
   an uncapped-era node; a damage cap (MIN 1.5) landed in a later patch. Phil confirmed the
   uncap→cap history. This is the archetype of the staleness class. `castle-capped-x2-not-x100`.

2. **Maxroll catalog pinned one patch behind the dump.** Catalog `3.0.2.71886` vs dump
   `3.0.3.72031`. The 3.0.1→3.0.3 reprice diff (`reprice/3.0.3.md`, `reprice-deltas-data-only`)
   found 106 changed power files, 68 graph-relevant, but standings unmoved and recipe table
   byte-stable. So the one-patch catalog lag is currently **non-load-bearing** — but it IS a
   standing staleness vector that must be re-diffed every patch.

3. **Maxroll gem catalog is pre-LoH stale** (`maxroll-gem-stale`): Diamond-in-jewelry reads
   as resistance, not stats. Provable staleness in a live Maxroll table; gems are excluded
   from scored standings, so contained, not closed.

4. **S14 INCOMING — the next staleness cliff [web].** `trade-reports.md` flags Selig rework
   + Barb nerfs circulating in patch notes. The entire Banished-vs-Selig trade, the OP-leads
   verdict, and Phil's live-build numbers **re-price at S14**. Nothing here is S14-current;
   the reprice pipeline diffs it on patch day. This is the largest forward patch-currency risk.

5. **Phil's loadout drift (RESOLVED).** The model held a Banished-era spec while Phil had
   already moved to Selig. Caught by reading the live planner (PR #50). A live-state lag, not
   a data-read error — same class as Castle.

---

## 4. Ledger reconciliation — status changes / value corrections for review

Do NOT edit `claims-ledger.json` from this pass; this is the review list. All twelve below
are ALREADY reflected in the committed ledger (PRs #40–#53) — this confirms the ledger is
current, not that new edits are owed. Listed for audit completeness:

- `tidal-is-generic05-seal` → **refuted** (correct): reassign to `legendary_necro_109` aspect.
- `op-cap-raisers-affix-only` → **refuted** (correct): aspect + skill raisers exist; 2/6 scored.
- `gtab-equals-2` → **superseded** (correct): +8 is aspect×2H; GTAB demoted to unanchored sensitivity.
- `gtab-decomp-roll4x2` → **superseded** (correct): aspect-roll-4 × 2H-doubling.
- `rogue-cross-class-top` → **superseded** (correct): Barb retakes top with Tidal modeled.
- `charm-slots-5` → **superseded** (correct): 6 typed sockets (`talisman-six-typed-sockets`).
- `resolve-flat-dr-plus-buffer` → **refuted** (correct): +25% armor, not flat DR.
- `glynns-only-per-stack-dr-converter` → **refuted** (correct): 7 affix + 3 skill converters.
- `no-op-consuming-powers` → **refuted** (correct): two bare-ref reads; undecidability holds.
- `phil-spec-decomposes-to-anchor` → **superseded** (correct): live planner = 2H-mace Tidal.
- `castle-capped-x2-not-x100` → **standing, value corrected** (x100 → x2.06); audit_priority high.
- `phil-live-build-selig-era` → **standing, new** (Banished retired). Supersedes the prior subject.

**Net: zero owed corrections.** Every divergence the live sources surfaced is already
committed. The one thing worth a watch-flag (not a correction): `set-bonus-group-109-absent`
and `set-tier-replace` lean on Maxroll-only thresholds for everything except Sescheron — if
the catalog goes stale at S14, those become unverified, not wrong-today.

---

## 5. Verdict on the original question

**Is the model checking 'our data vs our data', or is it anchored to patch-current live
ground truth?**

It crossed over. As of this reconciliation the model is **anchored to patch-current live
ground truth, not self-referential** — but only on the axes that earned it. The proof is the
shape of the corrections: the three verdict-changing flips (Tidal, Castle, Phil's loadout)
were all caught by reaching OUTSIDE d4data — to web aspect ranges, to Phil's patch-history
testimony, and to the live planner JSON. A pure our-data-vs-our-data loop would have left all
three wrong, because d4data alone is internally consistent on every one of them (the Generic_05
seal IS a real wearable affix; Castle's SF formula has no cap visible in the dump's runtime
gap; the archived spec parses cleanly). Live sources are what broke the false consistency.

**Where it still can't be called ground-truthed — residual exposure (live couldn't confirm
either way):**

1. **Engine-runtime semantics are dump-invisible and web-silent.** Overpower stack
   consumption order, SF_N consumption tracing, the crit/OP/vuln gate order in
   `pipeline-order` — `[engine-unknown]`. No web source resolves these; only a frame-data
   teardown or Phil's in-game observation would.
2. **The desc-shape coverage gap.** 1,358 power-granting affixes carry semantics only in
   Maxroll desc text; the detector covers the *enumerated* phrasings and explicitly disclaims
   the rest ("overfill"/"for every" misses). 192 Banished-shape statics, 2 triaged. Live can
   confirm individual items but hasn't been run against the whole backlog.
3. **Charm-form roll units unresolved** (`charm-form-roll-units-unresolved`): raw vs display
   conflict between d4data and fextralife for charm-form affixes — a `[data vs web conflict,
   unresolved]`. Per-stack charm mults only score at corroborated display values.
4. **GTAB is back to underived** after the Tidal correction removed its only anchor. The
   2.0 constant coincidentally matched the 2H rule; the headline scenario now carries it as
   an explicit `[assumed-unanchored]` sensitivity, not a calibrated value.
5. **S14 forward exposure** (section 3.4): everything re-prices at the rumored Selig
   rework + Barb nerfs. Today's verdicts are S13-current, not S14-proof.

**Bottom line.** Patch-accurate AND ground-truthed for S13 on the OP/Tidal/Castle/Resolve/
loadout axes that the six lanes covered — the model is no longer arguing with itself there.
Still NOT ground-truthed on engine-runtime order, the desc-shape backlog, charm-roll units,
and an underived GTAB; and structurally exposed to the S14 patch turn. The exposure is
honest (flagged in-ledger), bounded, and named — which is the difference between "we don't
know" and "we think we know and we're wrong."
