# Post-CI PR worklist — 2026-06-12 audit fallout

Decoded gaps returned **0 open research fronts**. This worklist is therefore the
**corrective backlog** the trust audit surfaced: 9 ledger flips, a handful of
load-bearing code defects, and stale-figure re-anchoring. Ordered by leverage.
**Epic #1 (calibration backbone)** items lead — they move the numbers the whole
yardstick rests on.

Each item is a ready-to-cut PR with its implementation spec. Branch off main, one
concern per PR, PR-only to main (repo process). Tests must stay green
(baseline: 362 passed, 2 skipped).

---

## Tier 1 — Epic #1 calibration backbone (ship first)

These three change damage magnitudes the calibration anchor and every downstream
verdict depend on. Highest leverage, ship in this order.

### PR-1 — DONE 2026-06-13. The audit's prescription was CORRECT; route
`Bucketed_Multiplicative_Crit_Damage` to additive. (A 2026-06-12 self-review briefly
called it "backwards" off a circular self-synthesis doc + the engine-internal name;
a primary-source web lookup reversed that — see ledger `audit-pr1-crit-routing-reversed`
status=refuted.)

**Ground truth (Maxroll in-depth damage guide, current patch + 1.2.0 history):**
- Standard gear/temper Critical Strike Damage is **"purely Additive Damage[+]"** — it
  sums into the additive pool and applies on crit. Crit-hit term:
  `[CSC] × [100% + Additive + [+]CSD] × [100% + [x]CSD]`.
- Only the **"x% Critical Strike Damage"** form is a separate Global Multiplier.

**Attribute mapping:**
- `Crit_Damage_Percent` (op-0) ← plain/inherent/uniques/tempers — **additive[+]** (graph
  already correct via op-0 path).
- `Bucketed_Multiplicative_Crit_Damage` (within-op-0, eid -2147483375) ← only
  `S04_CritDamage` + `X2_CritDamage_Greater`, in-game "+X% Critical Strike Damage" —
  **additive[+]**. Graph was routing this MULTIPLICATIVE via the name prefix = the bug.
- `Multiplicative_Crit_Damage_Percent` (op-7) ← `Talisman_SealAffix_Normal_CritDamage` —
  **separate global multiplier [x]**. This is the form Phil's in-game "×50% Critical Strike
  Damage Multiplier" amulet line was; stays multiplicative.

**Implemented:** `Bucketed_Multiplicative_Crit_Damage` → `DAMAGE_ADDITIVE` via
`_CALIBRATED_OVERRIDES` (provenance `web:maxroll-in-depth-damage-guide:loh_3.0.3`). Test
`test_custom_attrs_classified_by_name_evidence` replaced by
`test_bucketed_mult_crit_damage_is_additive` (asserts additive + op-7 seal stays mult).
Full suite green (362 passed); pinned calibration anchors unaffected — the sim already
folds gear crit additive, so Phil's sim numbers don't move; only the graph's bucket
over-count is removed.

**Follow-ups:**
- ~~The other within-op-0 `Bucketed_Multiplicative_*` members (vulnerable / damage_type /
  damage / DoT)~~ **DONE 2026-06-13 (family sweep).** Per-member affix-writer audit +
  adversarial-verify workflow confirmed ALL four route_additive (every writer is a standard
  "+X%" gear/gem/temper affix; DoT included — gear "+% DoT" is additive, distinct from the
  "[x] DoT" aspects the sim's `dot_only_chain` handles separately). Fix generalized: the
  `Bucketed_Multiplicative_` name-prefix now routes additive for the whole family; op-7
  `Multiplicative_*` twins stay multiplicative (graph op-7 path + sim `^Multiplicative.*(Crit|
  Vuln|Damage)` carve-out). Ledger `bucketed-mult-family-all-additive`.
- **Open follow-up (high-value):** re-score the cross-class verdict. Removing the
  `Damage`/`Damage_Type`/`Vulnerable` over-count lowers the scored package for builds that
  stack additive[+] damage/elemental/vuln (they were wrongly inflated as multiplicative).
  This feeds directly into the `op-leads-every-class` / `model-blind-to-multiplicative-scaling`
  reckoning — the cross-class rankings should be re-run on the corrected buckets.

### PR-2 — Recalibrate the Banished per-stack charm value 12 → 18
**Source:** `banished-per-stack-mult` (REFUTED)
**Leverage:** moves every Banished-era nucleus/ceiling figure (the ×2.44 charm axis).

Spec:
- `kb/graph/magnitude.py` (lines ~64-84, `_CHARM_PER_STACK` / per-stack registry):
  Banished Lord per-stack display max is **18%/stack** (live tooltip
  "x [15-18%] increased damage per stack of Overpower"), → ×3.16 at 12 stacks
  (1 + 0.18×12), not 12%/×2.44.
- The 12 came from a misread charm-display value (`magnitude.py:72` "charm display
  10-12"), NOT formula-ceiling trust. Note the raw affix (6,6,12) + arMaxLegendaryRanks
  [8,12,16,16,0] + bIgnoreLegendaryScaling=true means the raw is not the display value.
- Re-run calibration against the 1.4T anchor with the corrected value; expect the
  graph-vs-sim residual to move. Update `calibration-gate-1.98` and any docstrings
  carrying ×2.44.
- The charm-form-roll-units caveat is web-DISPUTED (Wowhead 10-12 vs Fextralife
  15-18). Default to the 18 max per the live tooltip but flag the dispute in the
  provenance and gate the change behind the existing
  `docs/effect-graph/web-ground-truth-FRESH-2026-06-12.md` note.

### PR-3 — Re-anchor the stale build-state figures (sweep)
**Source:** `op-temper-calibrated-bucket` (needs-narrowing, **2nd-lens OVERTURNED**),
`honest-calibration-3.3x`, `calibration-gate-1.98`, `meta-speedfarm-vs-phil-yardstick`,
`phil-build-estimate-x70`
**Leverage:** removes the single biggest class of audit findings — stale build-state
labels masquerading as live facts. Pure docs/ledger + pinning tests, no formula change.

Spec:
- `op-temper-calibrated-bucket`: reword present-tense → "+2004% = KG-7.8
  Firewind/Banished-era calibration anchor (167%/stack × 12); live Selig-era
  x33ep40u now sums to +1290%." **Do NOT re-anchor to 1290%** — that overwrites the
  deliberate anchor the `magnitude.py` hard gate depends on. Add a pinning test
  against **both** gear states (archived banished_era spec → +2303%-sum / live spec
  → +1290%-sum).
- `meta-speedfarm-vs-phil-yardstick` + `phil-build-estimate-x70`: relabel the
  ×25.9/×69.8/×489 / ×90.8 figures as the **archived Banished-era** spec. Live Selig:
  nucleus ×10.6 / estimate ×28.6 / conditional ceiling ×92.7. The meta lead is ~1.2×,
  not ~3×. The ×90.8 conditional is stale — post-PR#51 the engine prices the per-Fury
  sword into the conditional product → Banished conditional ceiling ×172.
- `honest-calibration-3.3x`: mark stale/superseded-pending-recalibration, depends_on
  the retired Banished-era build. The ~3,330% CSD chunk stays genuinely open (epic #1).
- `calibration-gate-1.98`: state that 1.98 is measured against the frozen +2004%
  KG-7.8 anchor, not live build data (live → 1.31). Keep the within-1-OoM/LOW guarantee.

---

## Tier 2 — Correctness defects (ship after Tier 1)

### PR-4 — Per-payload `eClassBaseDamageScalar` parser fix
**Source:** `eclass-scalar-shares-index` (needs-narrowing)
- `kb/graph/powers.py:109` does `raw.get('eClassBaseDamageScalar')` at top level →
  always None (0/9769 files have it top-level). Read from
  `arPayloads[].eClassBaseDamageScalar` and `arBuffs[].tDOT.eClassBaseDamageScalar`,
  honoring the -1 inherit/none sentinel. Then `class_scalar_raw` actually populates and
  the "Whirlwind=2 reads Barbarian" value is consumed downstream.
- Bump the index-order provenance from [name-inferred] to [data].
- KNOWN_GAPS line 209 corroborates the current failure.

### PR-5 — Correct the OP-damage "own-factor" mislabel
**Source:** `op-damage-own-factor-excluded` (needs-narrowing)
- The exclusion behavior is correct (avoids double-counting the additive bucket) but
  the stated reason inverts the code. OverpowerDamage-family
  (`Overpower_Crit_Damage_Bonus_Percent`, eAttributeOperator=0) is GLOBAL-ADDITIVE in
  the calibrated sim (op_x=1.0, summed into additive_pct).
- Fix the rejection string at `kb/graph/magnitude.py:342-343` and the stale docstring
  at `kb/sim/buckets.py:128-131` ("their own (1+x) factor...") → say
  additive/handled-elsewhere.
- Correct the claim's [calibrated] provenance: the own-factor story was never
  calibrated (no test exercises it); only the additive treatment was.

### PR-6 — Relabel "shared window" → individual per-stack expiry
**Source:** `refresh-window-shared` (REFUTED)
- No arithmetic change (the formula is already the individual-expiry steady-state).
  Relabel `kb/graph/engine.py:19` and `:215`, the assumption block copied verbatim
  into the 7 `docs/effect-graph/builds/*.md`, and the established_by strings.
- New label: "individual per-stack 4s expiry; trailing-window count =
  stacks_per_trigger × floor(4s/interval)".
- Also fix `banished-breakeven-207`: "~207/s sustains MAX stacks" is loose — 207/s
  yields 12, only 344/s reaches the 20 cap.

### PR-7 — Set-tier mult eligibility discipline (latent leak)
**Source:** `set-tier-replace` + `set-tier-mults-modeled` (both needs-narrowing)
**Leverage:** latent today (only Sescheron is worn and it's correct) but a recurrence
of the Gladiator-Marksman / Cremator's-fire leak class if any non-Barb01 set is modeled.
- `kb/sim/aggregate.py` `_aggregate_talisman_set_bonuses`: replace blanket "highest
  tier only, max() mult" with per-set classification — REPLACE only when the higher
  tier desc says "increases ... to N%" referencing the same buff (Sescheron, Cain's
  Wild Lightning); otherwise SUM all [x] mults across all active tiers.
- `kb/graph/descshapes.py` `scan_set_tier_mults`: tighten the scope/proc regexes to
  catch "SkillName deals", "after casting", "X% chance to", "while Berserking", and
  per-stack shapes — ~22 of 23 scenario-eligible entries are currently mis-classified
  as generic. Either tighten or individually audit each non-Sescheron eligible entry
  before modeling.

### PR-8 — Temper-group chain: honor per-affix item labels
**Source:** `temper-group-label-chain` (needs-narrowing)
- `kb/graph/slots.py`: when an affix carries a non-empty `arAllowedItemLabels`,
  consult it FIRST (it overrides the manual-name-token group). Fixes the 3
  `Tempered_Generic_LuckyHit_HealLife` affixes (label 23 = off-hands) that currently
  get a contradictory Defensive-group legality set.
- Note that LoH Warlock `Tempering_War_*` manuals use a non-group naming convention →
  group=None → calibrated-budget fallback (correct, document it).
- Tag link 1 provenance [name-inferred via data].

---

## Tier 3 — Ledger flips + provenance hygiene (low-risk, batch)

### PR-9 — Apply the 9 ledger status flips
**Source:** all 9 REFUTED claims.
- Flip to `refuted` with the refutation text from `audit-2026-06-12.md`
  ("Ledger changes to apply"): `glyph-legendary-mult-rate`,
  `bucketed-mult-crit-member`, `refresh-window-shared`, `banished-per-stack-mult`,
  `charm-semantics-registry`, `classfilter-drop-only`, `maxroll-gem-stale`,
  `amulet-potency-phil-confirmed`, `temper-residual-masterwork`.
- Repoint stale `depends_on`: `multi-charm-single-assumed` →
  talisman-six-typed-sockets; `barb-best-loadout-phils-core` → demote/supersede
  (dead deps tidal-is-generic05-seal + gtab-equals-2).
- Update `op-leads-every-class` embedded range ×16–28 → ×14.5–×57.8.

### PR-10 — Provenance + count corrections (needs-narrowing batch)
**Source:** the 44 needs-narrowing claims.
- Amend `claim` text per the audit table; correct [data] over-claims to [inferred]/
  [name-inferred] where flagged (`eclass-scalar-shares-index`, `pipeline-order`,
  `op-per-stack-base-15`, `banished-breakeven-207`).
- Fix the off-by-one counts: `dataattributes-registry` 70→69,
  `no-recipe-tempers-legacy` 527→526, `template-slots-power-routed` 2,314→2,313 attrs.
- `phil-1.4t-anchor`: log as a `user_vibe` with observation date/screenshot per the
  vibe-provenance rule; downgrade exact 1.4T to retro-logged recollection.
- `arsenal-active-weapon-only`: provenance [Phil-tested] → [maxroll-cross]/[web].

---

## Sequencing notes

- **Tier 1 first** (epic #1). PR-1 and PR-2 change numbers; PR-3 re-labels them. Do
  PR-1/PR-2 before PR-3 so the re-anchored figures reflect the corrected buckets.
- Tier 2 is independent of Tier 1 except PR-5 (touches the same magnitude/sim path as
  PR-1/PR-2 — sequence after them to avoid merge churn).
- Tier 3 is pure ledger/docs; can land any time but is most useful after Tier 1/2 so
  the narrowed text reflects the shipped fixes.
- No new research fronts — once this backlog clears, the ledger is internally
  consistent and the calibration backbone is sound to the limits of the dump (the
  ~3,330% CSD chunk and the live-build recalibration remain the only genuinely-open
  epic-#1 items, both playtest/tooltip-gated).
