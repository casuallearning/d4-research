# Season-14 Board Re-Score — pipeline-native vs hand-verified (2026-07-04)

The capstone of the pipeline-coverage loop (round 3, queue item 25). The
hand-verified batch-2 board (`season14-verified-board-2026-07-02.md` +
`season14-board-addendum-2026-07-02.md`, commit-pinned `f14f054`) was human work
under day-3 time pressure. This doc re-runs the **current** pipeline
(scorer + decompose + cleartime proxy) against the six board targets and asks the
one falsifiable question the three loop rounds were for: **how much of each build's
hand-derived chain does the pipeline now compute natively, and where it diverges,
is it a pipeline gap, a hand error, or a legitimate model boundary?**

This slice **measures**; it changes no scoring code. Gaps found are named and
queued, not fixed inline. Every number below was recomputed live from
`vendor/d4data` 3.1.0.72592 via the committed modules — probe transcripts are
reproducible from the SNOs cited.

- **Peak/coverage lens** — `score_nuclei` (structural component-count score,
  "v1 scores structure, not magnitudes") + `meta_validation.carry_status`
  (scored / remainder / absent).
- **Magnitude lens** — `decompose_build` (package multiplier of the winning
  nucleus × worn product; runnable only on a **committed spec** → Zealot Lance).
- **Set-tier / payload lens** — `scan_set_tier_mults` + `payload_eval`
  (the set-gate + Boulder-evaluability surfaces the loop rounds added).
- **Ordinal lens** — `cleartime_proxy.rerank` (effective_dps re-rank vs the ladder).

---

## The six targets — side-by-side

Legend: **native** = pipeline computes a magnitude/value for the leg; **seen** =
pipeline sees it but does not price it (remainder / structural-only); **blind** =
absent. Board numbers are the batch-2 hand verdicts; pipeline numbers are live.

| # | Target | Hand (board) | Pipeline-native | Divergence class |
|---|--------|--------------|-----------------|------------------|
| 1 | Sorc Cain's Wild Lightning | **≈×9** (5pc roll-twice ×6.0 × Duelist ×1.45–1.65) | 5pc set-tier **×5.00** (stale desc); Duelist **absent**; BL focus scored | (a) stale-catalog + (b) model boundary |
| 2 | Barb No-Swap Duelist OP | **×8–14** (OP nucleus + parked Tidal × Duelist) | OP nucleus structural=42; Banished per-stack **×1.48@4** (decompose); Tidal cap **scored**; Duelist **absent** | (a) magnitude-vs-structure + (a) stale-catalog + no-spec |
| 3 | Zealot Lance Cathan Paladin | **Cathan ×3.0@5pc**; chain ≈×16 | Cathan 5pc **×3.00** (exact; gated OFF at 4 charms); build_est **×2.2** at current 4pc | (c) seal-gate boundary + spec-authoring |
| 4 | Storm/Wolf Druid | ladder winner (finder missed); ×2.8 assumed | winner **blind** (finder scored Companion chain, 3 scored/3 remainder); nucleus=OP artifact | (a) finder coverage miss |
| 5 | Boulder Druid | **graveyard**: 0.14–0.42× (killed) | payload **evaluates natively** (post-#94): 0.30–0.92× wpn-dmg coeff | (b) model boundary — **coverage WIN** |
| 6 | Spiritborn Eagle-Kiting | **×3.6** (Kwatli 5pc ×3.0 term, uptime-weighted) | Kwatli 5pc **×3.00** read natively (SetItemBonus); swarm aspects scored | (c) movement boundary — **coverage WIN** |

---

## Divergences, classified — with proofs

### 1. Sorc Cain's Wild Lightning — leader, TWO stacked divergences on the 5pc

The board's uncontested ×9 leader. The pipeline sees the carriers but mis-values
the capstone two independent ways:

- **5pc value: pipeline ×5.00 vs hand ×6.003.**
  `scan_set_tier_mults()['Talisman_SetPower_Sorc03_03']` → `value=4.0` (×5.00),
  `scope=None`, `required=5`. The value is read from the desc text
  *"Wild Strike's maximum damage bonus is increased to **400%[x]**"* — but
  `_affix_static_values('Talisman_SetPower_Sorc03_03')` = **(750.0,)**. The desc
  is the pre-patch stale number; the live `arStaticValues` is 750 (the board's
  "catalog's 400 is stale" trap, `season14-verified-board:54`). Decomposes into:
  - **(a) pipeline gap — stale-catalog:** the set-tier scanner reads the desc
    number, not `arStaticValues`. **This is the exact stale-catalog guard the
    board named as next-work-list #6.** The desc↔static skew is detectable
    (`_escaped_worn_value` already corroborates escaped-x values against static
    slots; `scan_set_tier_mults` does not). **NEW gap** — queue: extend the
    set-tier scanner's value read to prefer/corroborate `arStaticValues`.
  - **(b) model boundary — roll-twice distribution:** the 5pc mechanism *rolls
    the bonus twice and keeps the higher* (a per-hit random `Uniform(1%,750%)`,
    `E[max-of-2] = 500.33%` → ×6.003). The pipeline scores a **flat ceiling
    constant**, not a per-hit distribution mean. Even with the 750 static, the
    scanner would read ×8.50 (the per-hit ceiling), not the ×6.003 mean. No node
    type models a random-roll distribution. Legitimate boundary.

  The two errors partially cancel: stale-400 (undercount) + ceiling-not-mean
  (would overcount at 750) net to ×5.00, ~17% below the hand ×6.003.

- **2pc consolation: pipeline ×1.01 vs hand ×1.63.** `Sorc03_01` desc =
  *"a random amount between 1%[x] and 125%[x]"*; the scanner reads the **1%
  floor** (×1.01), the board takes the **mean** (63% → ×1.63). Same random-range
  boundary as (b). Not on the 5pc build's critical path (it's the assembling-set
  consolation), but the read discipline is the same gap.

- **Duelist ×1.45–1.65: pipeline blind.** `legendary_barb_005_x2` is **absent
  from `scan_damage_mults`**; its maxroll desc is still *"While using a One-Handed
  weapon, your Attack Speed is increased by…"* — the **pre-rework attack-speed
  text** (board structural report item 4). The live item is a flat weapon-damage
  stacker. **Pipeline gap — stale-catalog on Duelist**; the pipeline never sees a
  Duelist damage leg on any build (Sorc, Barb, Everflame all inherit this).

- **BL carrier convergence:** `1HFocus_Unique_Sorc_100` is **scored** (the carry
  is covered), but the "many pulses → tight convergence to the mean" is a
  script-formula instance-count property the scorer does not read. Boundary.

### 2. Barb No-Swap Duelist OP — magnitude-vs-structure, no committed spec

- **OP foundation: native at the engine-realistic floor.** The scorer ranks the
  Barb **Overpower** nucleus #1 with a **structural** score of **42** (payoffs=13,
  caps=2, tagged=15; score = (1+caps)×(1+payoffs) = 3×14 = 42) — a component COUNT,
  not the board's ×8–14 magnitude ("v1 scores structure, not magnitudes"; magnitude
  ranking is roadmap #5). The **decompose** layer *does* price the Banished-Lord
  charm (`Amulet_Unique_Generic_101`, shared with the Lance build) as a
  `per_stack_mult` **×1.48 at 4 stacks** (12%/stack CSD). This aligns with the
  board's engine-realistic read (~4 sustained stacks at realistic Fury, not the
  12–14 ceiling). At the board's 12–14 stacks it would be ×2.44–2.68 (12–14 ×
  0.12) — the pipeline's per-stack magnitude is *correct*; only the sustained-stack
  count is a scenario input.
- **Tidal +6 cap: native.** `legendary_necro_109` → **scored** cap-raiser.
- **Duelist: blind** (same stale-catalog as #1).
- **No committed Barb OP spec** in `kb/builds/specs/` → the full `decompose_build`
  chain cannot run end-to-end; only the shared-charm price is available. **Coverage
  finding**, mirroring the board's own "rotation unvalidated." (a)/(no-spec).

### 3. Zealot Lance Cathan Paladin — the anchor is exact; the chain gap is the seal

The one target with a committed spec (`phil_paladin_zealot_lance.json`), so the
full magnitude lens runs. See the **Lance section** below for the planner numbers.

- **Cathan ×3.0 anchor: pipeline ×3.00, EXACT.**
  `scan_set_tier_mults()['Talisman_SetPower_Pala02_03']` → `value=2.000`
  (**×3.00**), `scope='Zealot'`, `required=5`. Matches the board's *"Cathan's
  Dauntless Faith 5pc = 200%[x] = ×3.0, gate = all five charms"* to the digit,
  **natively** — a set-gate the board had to hand-read from the git-only
  `.set.json` in round 1.
- **Gate correctly enforced.** At the spec's current **4 Cathan charms + 1
  Banished Lord**, `decompose_build` reports *"Cathan's Dauntless Faith 5pc NOT
  active (4/5 charms)"* — the ×3.0 anchor is **OFF**. This is the pipeline
  independently confirming the board's gate. With a 5-Cathan destination variant,
  the pipeline flips to *"5pc ACTIVE: ×3.00 (scoped to Zealot)."*
- **The chain ≈×16 vs pipeline ×2.2 at 4pc — fully explained, no contradiction:**
  1. **Cathan 5pc off at 4 charms** (the ×3.0 leg, the single biggest). The
     board's destination fires it at 4 charms via the set-requirement −1 Mythic
     seal `Talisman_SealAffix_Ancestral_03` (Phil's notes call it "Diamond Mind" —
     anchor on the SNO). **The pipeline has NO set-requirement-
     reduction handling** (grep of `setbonus.py`/`talisman.py`/`decompose.py`:
     none) — it can only fire the 5pc with a literal 5th Cathan charm, which
     displaces Banished Lord and collapses the OP nucleus. **NEW pipeline gap** —
     the seal-req-reduction is the mechanism Phil's whole charm plan hinges on;
     queue it. Classified **(c) model boundary → gap**.
  2. **Scoped Zealot aspects deferred — part spec-authoring, part pipeline gap.**
     `legendary_paladin_084` (Zealot ×x) and `legendary_paladin_082` (Holy/Fire)
     are SCOPED mults that fold only when the build profile resolves. The current
     spec's skill SNOs `Paladin_DivineLance` and `Paladin_Rally` **do not resolve
     to power files**, so `derive_build_profile` returns `primary_missing=True` and
     every scoped fold is DEFERRED. But the fix is NOT simply "use the live SNO":
     `assemble.py` loads powers with `build_power_nodes(prefix=f"{class_name}_")`
     (i.e. `"Paladin_"`), so the **live** Divine-Lance ground power
     `pal_lanceDive_ground` (lowercase `pal_`) and the **live** Rally power
     `Power_Rune_Effect_Paladin_Rally` (`Power_` prefix) are **both unloadable** —
     a genuine **pipeline gap** (live-file naming outside the class prefix; see the
     gap table). The ONLY skill SNOs that load and complete the profile today are
     the class-prefixed ones — for the lance that is the **deprecated
     `Paladin_LanceDive_OLD`**, and Rally has **no loadable substitute**, so it (and
     the `TODO_sixth` placeholder) must be dropped from the skill list — *any*
     unresolvable entry keeps `primary_missing=True` and defers the folds. With
     `Paladin_LanceDive_OLD` as primary + the three auras only (which supply the
     `Skill_Zealot` tag), the profile completes and both aspects fold: `084` ×1.325
     + `082` ×1.60 → a **×2.12 scoped-path product** (live-verified). See the Lance
     section for the spec-authoring guidance.
  3. **`legendary_paladin_038` (CSD per Fervor)** is correctly **bucket-scoped to
     Critical Strike → listed-not-multiplied** (crit is additive post-#57/58/59).
     The crit lever is handled correctly, not double-counted.
  4. Duelist (blind, stale desc); physical conversion (`Damage_Override_Physical`,
     no node type); per-cast payload stacking (`skill_coef.py`, census gaps #2/#5)
     — all legitimate boundaries.

### 4. Storm/Wolf Druid — the finder coverage miss the board already flagged

The board's ladder winner (2:03 @ T115, Waxing Gibbous axe + Tibault's Will) is a
**build the finder never scored** — it scored the Hunter's-Zenith storm variant
(×2.8) and missed the Gibbous/wolf hybrid entirely
(`season14-verified-board:31–33`). The pipeline reproduces the *Companion/Wolf*
carry chain partially — `carry_status`: `Pants_Unique_Druid_001` (Storm's
Companion), `Talisman_SealAffix_Set_Druid_03` (Shepherd's), `Legendary_Druid_117`
(Stampede) all **scored**; Accord/Ursine/companion-count **remainder** — but its
top nucleus is **Overpower (42, coverage artifact)**, not a storm/wolf carry.
**(a) finder coverage miss:** the werewolf-lane items (Waxing Gibbous) + the
Tibault Unstoppable engine are outside the finder's reach (descshapes/finder,
roadmap #1–2). The board's own next-work-list #3. No hand error; the pipeline is
blind to the winning build, exactly as documented.

### 5. Boulder Druid — the biggest coverage delta: absent → native (#94)

Round-1 status: **graveyard, "STRONG tailwind" killed** — the finder claimed a
buff; hand-verification computed the amulet payload at 0.14–0.42× at reachable
ranks (a 60–85% stealth nerf). Round-1 the pipeline could not evaluate Boulder at
all. **#94 (Boulder-class evaluability) closed this.** `evaluate_payload_values`
on `Druid_Boulder.pow.json` + `Amulet_Unique_Druid_100` now resolves the
amulet-explosion payload end-to-end:

| sLvl | payload-10 (amulet explosion, max roll) | payload-0 (base Boulder hit) |
|---|---|---|
| 1  | 0.36× wpn dmg | 0.60× |
| 9  | 0.67× | 1.11× |
| 15 | 0.92× | 1.53× |

Min-roll floor at sLvl 1 = 0.30×. The pipeline-native band (**0.30–0.92× weapon
damage** across reachable ranks) is the **same order** as the hand's 0.14–0.42×
and reproduces the decisive verdict: a **sub-1× weapon-damage coefficient** — the
finder's "STRONG tailwind" is refuted by the pipeline itself. The band differs on
the low end (pipeline floor 0.30 vs hand 0.14) — a **(b) model boundary** in
roll/rank interpretation (the hand appears to have priced a lower rank or applied
the pre-rework baseline for the "60–85% nerf" framing). Neither is wrong; both
agree Boulder is weak. **This is the loop's clearest payoff: a round-1 blind
graveyard entry is now natively evaluable and reproduces the kill.**

### 6. Spiritborn Eagle-Kiting — the git-only set-gate blind spot is CLOSED

The board's structural report item 3 named a **systematic scorer blind spot**:
talisman set-piece gates live in `base/meta/SetItemBonus/*.set.json`, git-only,
absent from the working tree — so the round-1 scorer's "no combo-gate" grep gave
Eagle-Kiting a **false pass** (it missed that Kwatli's Grace gates its ×3.0 term
at **5pc**, foreclosing every other set nucleus). **The loop closed this.**
`setbonus.load_set_bonus_gates()` now reads SetItemBonus, and
`scan_set_tier_mults()` surfaces:

- `Talisman_SetPower_Spirit04_03` → **×3.00**, `scope='Your Eagle'`, **required=5**
- `Talisman_SetPower_Spirit04_01` → **×1.60**, `scope='Eagle'`, **required=2**

The 5pc gate the board had to hand-verify from git is now **native**. The swarm
carriers (`legendary_spiritborn_016_x1`, `legendary_spiritborn_018_x1`,
`legendary_spiritborn_050` — the `_x1` suffix matters: the bare `..._016`/`..._018`
return absent) are **scored**. The residual vs the
hand ×3.6 is the **stationary-cast uptime weighting** the board folded into its
peak (`((1+0.9×0.5)×(1+0.75×2.0))≈3.6`); the pipeline scores the ×3.00 as a static
sustained mult and handles the movement axis **separately** in the cleartime layer
— where it remains **UNRESOLVED** (#95, SB movement axis contested). **(c)
legitimate boundary**, and a **coverage WIN** on the gate.

---

## The ordinal test

`cleartime_proxy.rerank` over the calibrated `clear_time_cases` fixture (6 cases,
`f14f054`-pinned) reproduces the board's qualitative verdicts:

| clear-rank | peak-rank | build | eff_dps | uf/aoe/mv |
|---|---|---|---|---|
| **#1** | #2 | Sorc Ball Lightning | 90.0 | 1.00/10/1.00 |
| #2 | #3 | Spiritborn Eagle-Kiting | 36.0 | 1.00/10/1.00 |
| #3 | #6 | **Druid Storm/Wolf (winner)** | 28.0 | 1.00/10/1.00 |
| #4 | #5 | Druid Hunter's-Zenith (loser) | 16.2 | 1.00/10/0.58 |
| **#5** | **#1** | **Barb OP No-Swap Duelist** | 13.0 | 0.98/3/0.40 |
| #6 | #4 | Paladin (group-gated) | 3.6 | 0.40/3/1.00 |

- **Sorc uncontested #1** — negative control, peak and clear-time agree. ✓
- **Barb: peak #1 → clear #5** — the headline inversion; the highest single-hit
  peak buried below every mobile screen build (cleave + OP engine-cliff). ✓
- **Druid winner (#3) above its losing variant (#4)** at equal peak — the mobility
  engine (Tibault Unstoppable) does the work. ✓
- **Paladin last** — group/defense-gated, not a top solo clear. ✓
- **SB (#2) ranks above the Druid winner** — the board's tier-vs-pace tension;
  honestly **UNRESOLVED** (#95): at the defensible `mr=1.0` the throughput-ish
  proxy ranks SB by its higher TIER, the opposite of the design's pace intent. Not
  asserted, per the fixture's `_case_3_note`.

**Fixture-vs-board-target mapping caveat:** the calibrated fixture's 6 cases use
**Paladin Duelist's Juggernaut** and the **Druid Hunter's-Zenith loser** — not the
team-lead's board targets **Zealot Lance** and **Boulder**. The ordinal *verdicts*
map (Sorc #1, Barb buried, Paladin mid/absent, Druid winner > loser); the specific
Zealot-Lance and Boulder builds have no committed cleartime profile and would need
hand-fed fixtures (like every case here). Substituting them is a re-baseline, not
this measurement slice — logged.

---

## Pipeline coverage scorecard — round-1 blindness vs now

**Round-1 baseline** (`meta-validation-scorecard-2026-06-16.md`): the model priced
the carry on **zero of 8** meta builds; 6/8 blind; the two set-gate blind spots
(Cathan 5pc, Kwatli's 5pc) were **git-only invisible**; Boulder was un-evaluable.

Fraction of each target's hand-derived chain the pipeline now computes **natively**
(a value, not just structure):

| Target | Hand legs | Native | Seen (unpriced) | Blind | Δ vs round-1 |
|---|---|---|---|---|---|
| Sorc Cain's | 5pc, Duelist, BL-carrier | 1 (5pc, stale value) | 1 (BL focus) | 1 (Duelist) | 5pc now priced (was remainder) |
| Barb OP | OP-nucleus, Tidal-cap, Duelist | 2 (Banished per-stack, Tidal) | — | 1 (Duelist) | Banished decompose-priced |
| Zealot Lance | Cathan5pc, 084, 082, 038, Duelist, Starless, physical, payload | 5 (Cathan exact, 082, 038✓, Starless, 084*) | — | 3 (Duelist, physical, payload) | **Cathan 5pc native+exact** |
| Storm/Wolf Druid | Companion chain (6) | 3 scored | 3 remainder | winner build blind | unchanged (finder gap) |
| Boulder | amulet payload | **1 (native, #94)** | — | — | **absent → native** |
| SB Eagle | Kwatli5pc, quill×2, swarm | **2 (Kwatli5pc, swarm)** | — | 1 (uptime→cleartime) | **git-only gate → native** |

`*` 084 folds when the build profile resolves — blocked partly by the spec's
unresolvable skill SNOs (spec-authoring) and partly by the power loader's
class-prefix filter, which makes the live lance/Rally powers unloadable (pipeline
gap; see divergence #3 and the gap table).

**What the three loop rounds bought (measured):**

1. **Set-piece gates are no longer a blind spot.** Both 5pc gates the board
   hand-read from git-only `.set.json` — Cathan (×3.00) and Kwatli's Grace
   (×3.00) — are now read natively by `load_set_bonus_gates` + `scan_set_tier_mults`.
   The structural-report-item-3 systematic miss is **closed**.
2. **Boulder-class evaluability (#94)** turned a graveyard entry from **absent →
   natively evaluable**, reproducing the kill verdict.
3. **The scoped-fold discipline holds:** scoped set-tier mults (Cathan ×3.0
   scope=Zealot) and scoped aspects (084 Zealot, 038 crit-bucket) are gated
   correctly — the 5pc fires only at 5 charms, crit stays additive.

**What remains OPEN (queued, not fixed here):**

| Gap | Where | Class | New/known |
|---|---|---|---|
| Set-tier value read prefers desc over `arStaticValues` (stale-catalog) | `scan_set_tier_mults` | pipeline gap | **NEW** — Sorc 5pc 400 vs 750 |
| Random-roll distribution mean (roll-twice / range) scored as flat ceiling/floor | descshapes / node types | model boundary | known (no node type) |
| Duelist (`legendary_barb_005_x2`) stale attack-speed desc → blind | maxroll catalog / stale-catalog guard | pipeline gap | known (board item 4) |
| Set-requirement reduction (`Ancestral_03` "reduce charms for set bonuses by 1" seal) unmodeled | `setbonus`/`talisman`/`decompose` | pipeline gap | **NEW** — blocks Lance destination |
| Power loader's class-prefix filter drops live files named outside `{class}_` (`pal_lanceDive_ground`, `Power_Rune_Effect_Paladin_Rally`) → unloadable → profile incomplete → scoped folds deferred | `assemble.py` `build_power_nodes(prefix=…)` | pipeline gap | **NEW** — blocks Lance aspect folds |
| Scorer scores structure (counts), not ×N magnitude | `score_nuclei` | roadmap #5 | known |
| Wolf/Gibbous hybrid Druid finder miss | descshapes / finder | pipeline gap | known (board work-list #3) |

---

## LANCE SECTION — the numbers Phil's planner spec should use

Run of `decompose_build(phil_paladin_zealot_lance.json)`, current spec:

- **Cathan gate at current 4 charms: 5pc NOT active.** The ×3.0 Zealot anchor is
  **OFF** at 4 Cathan + 1 Banished Lord. The 2pc **IS** active (×1.02, scoped to
  Casting Zealot); the 3pc is active (auto-Rally, no damage mult). Pipeline-native
  confirmation of the board's gate.
- **Destination (5pc firing): Cathan = ×3.00 (scope=Zealot), exact.** But the
  pipeline can only fire it with a literal 5th Cathan charm — it **does not model
  the set-requirement −1 seal** (`Talisman_SealAffix_Ancestral_03`, desc "Reduces
  the number of Charms needed for Set bonuses by 1"; Phil's notes call it "Diamond
  Mind", but that name traces only to his notes — anchor on the SNO, not the name),
  which is exactly how Phil plans to keep Banished Lord *and* the 5pc. **Until that
  seal-reduction is modeled, the planner cannot show Phil's real destination
  (4 Cathan + Banished + seal → 5pc active) from data alone — treat the ×3.0 anchor
  as a hand-asserted destination leg, gate-confirmed but seal-unmodeled.**
- **Always-on estimate at current 4pc: ×2.2** = OP nucleus (Banished per-stack
  **×1.48 @ 4 stacks**, 12%/stack CSD) × Starless Skies **×1.50**. This is the
  honest pipeline floor with the anchor off and the scoped aspects deferred. Note
  the ×1.70 **channeling** conditional (`legendary_generic_135_x2`, gated "while
  channeling a Skill") is **deliberately excluded** from this always-on floor — it
  lands in the conditional product (×2.55 at 100%-uptime) because Divine Lance being
  channeled is itself uncertain; folding it into the unconditional floor would
  overstate the always-on number.
- **The crit lever is handled correctly.** Banished Lord contributes per-stack CSD
  (the OP nucleus, ×1.48 @ 4 stacks); `legendary_paladin_038` (CSD per Fervor) is
  **bucket-scoped to Critical Strike → additive, listed-not-multiplied** — no
  double-count, consistent with the post-#57/58/59 additive-crit model. The crit
  legs are additive stacking, not a multiplicative chain — the planner should
  budget CSD in the additive bucket, not as an ×N.
- **Scoped Zealot aspects (084, 082) require a profile that fully resolves — and
  today that means the deprecated lance power.** The spec's `Paladin_DivineLance` /
  `Paladin_Rally` do not resolve to power files (`primary_missing=True`), which
  DEFERS every scoped-aspect fold. The catch: the power loader filters on the
  `Paladin_` class prefix (`assemble.py`), so the **live** files
  `pal_lanceDive_ground` (lowercase) and `Power_Rune_Effect_Paladin_Rally`
  (`Power_` prefix) are **unloadable** — a pipeline gap, not a spec fix. The only
  skill SNOs that load and complete the profile today are class-prefixed: use
  **`Paladin_LanceDive_OLD`** as the primary (yes, the deprecated one — it is the
  sole loadable Divine-Lance power), and **drop `Paladin_Rally` and the
  `TODO_sixth` placeholder** (Rally has no loadable substitute, and any
  unresolvable entry keeps `primary_missing=True`). With `Paladin_LanceDive_OLD` +
  the three auras (which carry the `Skill_Zealot` tag), the profile completes and
  the aspects fold: **`084` ×1.325 + `082` ×1.60 → ×2.12 scoped-path product**
  (live-verified). This is the interim spec-authoring workaround; the real fix is
  the loader prefix gap (gap table) so the live lance/Rally SNOs load.
- **Clear-time profile:** Zealot Lance has no committed cleartime fixture. Its
  shape is a spammable mobility-tagged skill (Divine Lance = `Skill_Mobility` →
  the Moni/Ner/Tibault faith engine) → **sustained, screen-ish AoE, resilient
  movement** (stutter-step kiting, like the SB case). By the cleartime proxy that
  profile lands it high on effective_dps IF the peak materializes — but the peak is
  the open question: at the current-spec ×2.2 (anchor off) it is nowhere near the
  board's ≈×16 destination. **Planner guidance: the build lives or dies on landing
  the seal that fires Cathan 5pc at 4 charms; everything downstream (aspects,
  crit) is secondary to that gate.**

---

## Test posture

No `test_meta_build_validation.py` edits. Every rescore result is **consistent
with** the pinned verdicts — carry statuses match the fixture (no drift), the
ordinal assertions hold, `ProxyConfig` matches the calibration. Per the slice
rule, a test edit is warranted only if a rescore *contradicts* a pinned verdict;
none does. The gaps found are queued above, not patched into the scorer.

## New-facts note

The findings here are **pipeline-behavior measurements** (stale set-tier reads,
now-native set gates, Boulder evaluability), not new game-mechanic facts of the
kind `writer.add_fact` stores, and the KB db (`d4_kb.db`) is not git-tracked — so
they are recorded in this committed doc rather than an untracked DB write. The one
durable **lesson** candidate — *"set-tier scanner reads the desc number, not
`arStaticValues`; corroborate before quoting a set-tier value (Sorc Cain's 5pc:
desc 400% vs live static 750)"* — is flagged for a follow-up `add_lesson` if the
team wants it in the retrieval layer.
