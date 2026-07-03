# Clear-time / uptime profile tagging — design — 2026-07-03

Pipeline generalization loop, item 9 (roadmap #7, "Conditional/proc/uptime axis").
**Design slice: this is a design document + a non-invasive schema stub, NOT the scorer
implementation.** The scorer changes are sized in §e for the follow-up loop.

## The gap this closes

The scorer measures peak **single-hit DAMAGE**; ladders rank **clear TIME**. This is the
model's most consequential and most repeatedly-documented blindness:

> "The model measures peak single-hit DAMAGE; the ladder ranks clear TIME = mobility + sustain
> + AoE + consistency. An OP build can hit the damage ceiling and still lose the ladder on
> traversal/uptime." — `pit-leaderboard-groundtruth-2026-06-13.md:41`

> "To merely *complete* 150, a slow tanky OP build works (Barb at 4:36). To *compete*, you need
> a mobile spam build (Rogue/Sorc), not an OP nucleus." — `pit-leaderboard-groundtruth-2026-06-13.md:49`

The blindness is baked into `magnitude.nucleus_magnitude`, whose own assumption line names it:

> `kb/graph/magnitude.py:181` — "stack sustain not modeled: package assumes the cap is reached
> (engine question open) [assumed]"

Every scored package is a **peak** number: max stacks reached, 100% condition uptime, one hit,
one target. Four season-long evidence points that this peak is not what wins:

- **THIS SEASON, day 3 (the sharpest case).** The S14/3.1.0 day-3 ladder's volume+speed leader is
  a **Druid Storm/Wolf hybrid — 2:03 @ T115** (`season14-verified-board-2026-07-02.md:20`, on
  branch `docs/season14-verified-board`). The finder didn't just under-score it — it **scored a
  *different* storm build at ×2.8 and missed the actual winner entirely**:
  > "Model coverage gap exposed: our Druid finder scored the Hunter's-Zenith storm build (×2.8)
  > and missed the Gibbous/wolf hybrid entirely. The clear-time blindness remains (Druid dominates
  > pace at modest model scores)." — `season14-verified-board-2026-07-02.md:31`

  So the peak-damage sweep both (a) mis-ranked the storm build it *could* see (×2.8, a modest
  score for a pace-dominant archetype) and (b) was blind to the build that actually won — which
  runs **Tibault's Will as an "Unstoppable-window engine"** (a mobility/uptime engine, i.e. pure
  clear-time value the peak-damage axis cannot represent).
- **S13/LoH Pit-150 ladder** (807 submissions, `pit-leaderboard-groundtruth-2026-06-13.md:11-21`):
  the model ranks Overpower #1, but the ladder's top builds (Rogue PenShot #1 = 1:19, Sorc Ball
  Lightning ~1:50) are **not OP builds**; OP-burst archetypes (Barb 4:36, Necro 12:55) clear the
  same tier 3–9× slower. Peak-damage rank and clear-time rank are *orthogonal*.
- **The cross-class re-score** (`cross-class-rescore-2026-06-13.md`): "OP is a coverage
  ARTIFACT; meta wins via named `[x]` mult chains the model can't see" — and *even where the
  model sees the chain*, it prices the peak, not the realized-over-a-clear value.
- **The Banished-Lord cliff** (`op_stack_engine` memory; `engine.py`): a ceiling without an
  ENGINE to sustain it is not a build. Uptime and ramp are the same blindness viewed from the
  supply side — the model assumes the ceiling is free.

This doc defines a **profile tag** on each scored chain that captures how the peak degrades
toward realized clear-speed, an explicit **honesty boundary** on what the tag can and cannot
derive, a **clear-time proxy** for ordinal ranking, and a **calibration + validation plan** that
anchors the proxy on ladder inversions we already know — not on feel
([[derive-from-first-principles-not-sentiment]]).

---

## a. The honesty boundary — derivable vs not

The clear-time axis decomposes (per the ground-truth doc) into **mobility + sustain + AoE +
consistency**. The design principle, inherited from `engine.py`'s existing discipline (spend_rate
is an INPUT, not a derived truth): **the model derives the STRUCTURAL SHAPE of the profile;
player/content inputs are exposed as tunable scenario parameters with documented defaults, never
laundered into derived numbers.**

### Derivable from static data (d4data + already-extracted structures)

| What | How / from where | Derivable today? |
|---|---|---|
| **Ramp time** (how long to reach the priced stack ceiling) | `engine.sustained_stacks()` already computes `interval = threshold / spend_rate`, `windows = floor(duration / interval)`, and returns `binding ∈ {cap-bound, engine-bound}`. `t_ramp ≈ (cap / stacks_per_trigger) × interval`. Threshold + stacks_per_trigger are `[data: arStaticValues]`; cap is `[data: tMaxStackCount]`. | **Yes** — given a `spend_rate` input. The machinery exists; only `t_ramp` needs to be surfaced as a return value. |
| **Buff window / decay** | `engine.StackSystem`: `stack_duration` (`[data: buff tDuration]`, e.g. Overpower = 4s), `infinite_duration` (`[data: bInfinite]` — Resolve does not time-decay), `enforced_max` (`[data: tMaxStackCount]`). | **Yes** — fully data-sourced. |
| **Movement-loss sensitivity** (the Fervor/Ner test: how much of the chain drops when casting stops for Δt) | STRUCTURAL per chain factor: a factor whose stack system has finite `stack_duration` AND requires spend to refresh decays under a cast gap; a static gear `[x]` mult or a `bInfinite` stack does not. Fraction surviving a Δt=4s gap = Σ(surviving factors) / chain_product. Composed from `StackSystem` fields + the engine refresh-requirement. | **Partially** — the per-factor stack-system tagging depends on the chain extractor (roadmap #2, not yet landed). The *rule* is derivable today; wiring it needs the ordered chain. |
| **AoE vs single-target shape** | Payload target-selection metadata (radius / arc / max-targets) on the skill's payload set. `payload_eval` resolves scalars today but not target shape. Some skills are AoE-tagged via keywords (partial signal). | **Partially** — full shape needs NEW extraction of payload target fields; a coarse single/cleave/screen guess is available today from skill keywords/tags. |
| **Conditional / proc gating** | Already extracted: `conditions.ConditionNode` (the typed gate tree), `SetTierMult.proc` / `.condition`, `EscapedXMult.condition`, `DescMult.condition`. | **Yes** — the gate *structure* is extracted; the gate's realized *uptime* is not (see below). |
| **Engine requirement** (named-engine vs none) | `engine.EngineProfile` + `_SPEND_ENGINE_AFFIXES` allowlist; the `binding` field (engine-bound vs cap-bound) says whether the ceiling needs an external fill. | **Yes** — for the calibrated spend-engine set; unknown engines fall back to "generic-spend" honestly. |

### NOT derivable — the boundary drawn explicitly

These are **content and player** facts. The model must not invent them; it exposes them as
scenario inputs with documented defaults and flags every result that depends on them.

- **Actual pack density** — how many targets the AoE hits in a real pull. The AoE *shape* is
  derivable; how full the screen is is not. This is the single largest cardinal-accuracy gap:
  a screen-wide clear's realized DPS is `single_hit × pack_density`, and pack_density is a map
  fact.
- **Route / pathing quality** — map layout, monster placement, backtracking. Pure content.
- **Player skill / APM** — the *real* `spend_rate` and the *real* cast-gap distribution. The
  Fervor decay *rate* is structural; how often a given player actually stops casting is not.
- **Monster-mechanics interaction** — CC-immunity windows, affix combos, boss phases that gate
  when the chain even applies.
- **Group vs solo context** — a build's leaderboard role. The Paladin "S-tier Clash" is a
  4-man GROUP role with ZERO solo Pit-150 clears (`pit-leaderboard-groundtruth-2026-06-13.md`);
  no static data distinguishes a solo-carry from a group-buff-bot. This must be a tagged input,
  never inferred.

**The line:** the tag answers *"what SHAPE is this chain's uptime, and what does it structurally
require to hold"* — a structural, data-grounded question. It does **not** answer *"how fast does
this clear the Pit"* — a content+player question. The proxy in §c is therefore explicitly
**ordinal** (does the ranking match the ladder), never **cardinal** (predicting seconds).

---

## b. The uptime-profile tag schema

One `UptimeProfile` per scored chain. Every field records where it comes from and whether it is
derivable today or needs new extraction.

```
UptimeProfile:
  profile:        Profile                  # the temporal shape
  aoe_shape:      {single, cleave, screen} # payload target breadth
  movement_resilience: float in [0,1]      # fraction of chain surviving a 4s cast gap
  engine_requirement:  {none, generic_spend, named:<affix>}
  provenance:     list[str]                # per-field [data]/[derived]/[assumed]/[input] tags
  inputs_used:    dict                     # the scenario inputs this profile consumed
                                           # (spend_rate, cast_gap, pack_density) — surfaced,
                                           # never hidden, so a result names its assumptions

Profile = one of:
  sustained                                # holds at value indefinitely
  ramp(t_ramp: float)                      # climbs to ceiling over t_ramp seconds
  burst(window: float, cooldown: float)    # active `window`s every `cooldown`s
  conditional(trigger: str, uptime: float) # gated on a proc/condition
```

| Field | Source in existing extracted data | Today vs new extraction |
|---|---|---|
| `profile = sustained` | `bInfinite` stack buff (`StackSystem.infinite_duration`) OR a static gear/aspect `[x]` with no per-unit stack family (`DescMult.per_stack_family is None`, `EscapedXMult.per_unit is None`). | **Today.** |
| `profile = ramp(t_ramp)` | finite-duration stack buff filled by an engine: `StackSystem.stack_duration` + `EngineProfile` → `sustained_stacks(binding='engine-bound')`; `t_ramp` from the same interval math. | **Today** (surface `t_ramp` from `engine.py`; given `spend_rate`). |
| `profile = burst(window, cooldown)` | `window` = buff `tDuration` `[data]`; `cooldown` = the granting power's `tCooldown`. | **New extraction** — power cooldown is not currently pulled. |
| `profile = conditional(trigger, uptime)` | `trigger` = `ConditionNode` leaf / `SetTierMult.proc` / `*.condition`. `uptime` = a documented **default per trigger class** (an input, not derived). | Structure **today**; `uptime` is a tunable **input**. |
| `aoe_shape` | payload target-selection metadata (radius/arc/max-targets); coarse guess from skill AoE keywords today. | **Partial today, full = new extraction** (payload target fields). |
| `movement_resilience` | per chain factor: does its stack system decay under a cast gap? `StackSystem.stack_duration` + `infinite_duration` + engine refresh-requirement, weighted by each factor's share of `chain_product`. | **Rule today; wiring blocked on the chain extractor (roadmap #2).** |
| `engine_requirement` | `EngineProfile` / `_SPEND_ENGINE_AFFIXES`; `binding` (engine-bound ⇒ `named:<affix>` or `generic_spend`; cap-bound ⇒ `none`). | **Today.** |

The schema deliberately reuses the vocabulary already in the codebase: the existing prose in
`docs/effect-graph/builds/spiritborn.md:142` ("Package multiplier: ×2.8 … at 4 stacks
(engine-sustained)") and `engine.py`'s "below one window the value is a transient peak, not
sustained" are *exactly* this profile, expressed ad hoc. This slice makes it a typed, uniform tag.

---

## c. The clear-time proxy (ranking, not simulation)

A single scalar per scored chain that re-ranks the peak-damage `chain_product` toward realized
clear-speed. **Explicitly ordinal** — we validate that the *order* matches the ladder, not the
seconds.

```
effective_dps = chain_product
              × uptime_factor(profile)
              × aoe_multiplier(aoe_shape)
              × movement_factor(movement_resilience)
```

Every factor is a **documented, tunable table** — no magic constants buried in code. Initial
tables (to be calibrated in §d, values are placeholders derived from the known 3–9× ladder
spread, NOT feel):

**`uptime_factor(profile)`**
| profile | factor | rationale |
|---|---|---|
| `sustained` | `1.0` | holds at the priced value |
| `ramp(t_ramp)` | `1 − t_ramp / (2·T_clear)` (clamped ≥ ramp_floor) | linear-ramp time-average over a clear of length `T_clear` (a documented input, default ~120s at push tier) |
| `burst(window, cooldown)` | `window / (window + cooldown)` | duty cycle |
| `conditional(trigger, uptime)` | `uptime` | the trigger's documented default uptime |

**`aoe_multiplier(aoe_shape)`** — the crux of the peak-vs-clear inversion:
| aoe_shape | factor | rationale |
|---|---|---|
| `single` | `1.0` | one target per hit; boss-limited, not clear-limited |
| `cleave` | `k_cleave` (≈ 2–4) | hits a small arc |
| `screen` | `k_screen` (≈ 6–15) | pack-wide; realized clear DPS ≈ single × effective pack size |

`k_screen` and `k_cleave` are **capped by an assumed pack-density input** (default from the
push-tier density), *never* the raw max-targets — the honesty boundary from §a. This factor is
why a screen-wide Storm/Wolf Druid or Sorc Ball Lightning out-*clears* an OP-burst Barb whose
single hit is larger: the ladder is pack-limited, so `aoe_multiplier` dominates `chain_product`
at the tier.

**`movement_factor(movement_resilience)`**
| resilience | factor |
|---|---|
| `resilient` (≈1.0) | `1.0` |
| `decays(halflife)` | fraction surviving the pull's documented cast-gap distribution |
| `cliff` (chain collapses on gap) | heavy penalty (≈ 0.3–0.5) |

### Why a proxy and not a simulation

A real clear-time simulation needs pack density, route, and APM — all on the wrong side of the
honesty boundary. The proxy instead asks a falsifiable, ordinal question the static data *can*
answer: **given each build's structural profile, does the re-ranked order reproduce the known
ladder order?** If it does, the model gains a trustworthy day-1 "this peak won't translate"
signal without pretending to predict seconds.

---

## d. Calibration plan

The factor tables are **under-determined** (few ladder clears, several factors). So we fit
**coarsely** — order-of-magnitude buckets, anchored on inversions we *know* — and never to feel.

**The anchor (hard, `[ladder]`-sourced):** OP-burst archetypes clear the same tier **3–9× slower**
than mobile AoE-spam builds (`pit-leaderboard-groundtruth-2026-06-13.md`). Concrete clear times
at Pit-150 (S13): Rogue PenShot ~1:19 (#1), Sorc Ball Lightning ~1:50 (#2, clean), Barb OP-burst
4:36 (slow), Necro 12:55. And S14 day-3 (`season14-verified-board-2026-07-02.md:18-20`): Druid
Storm/Wolf **2:03 @ T115** (volume+speed leader), Barb **4:26 @ T120**, Spiritborn **5:35 @ T130**
— the mobile Druid pace build clears a *lower* tier *far faster* than the burst archetypes clear
theirs, the exact signal the peak-damage sweep inverts (it scored the storm archetype ×2.8 and
missed the Druid winner). The proxy's factor magnitudes are calibrated so that:

1. The re-ranked `effective_dps` **inverts** the peak-damage ranking exactly where the ladder
   does: Sorc/Rogue/Druid AoE-spam ranks **above** OP-burst Barb/Necro at the same tier, despite
   OP-burst's larger `chain_product`.
2. The magnitude of the inversion is in the observed 3–9× band (not tuned tighter than the data
   supports).

**Calibration discipline** (`[[derive-from-first-principles-not-sentiment]]`,
`[[verify-bucket-position-primary-source]]`): fit against **leaderboard outcomes** (ground truth
tier 1) and **hard constraints** (tier 2), never Phil's feel or the model's own theorycraft
(tier 3, hypothesis only). Retire any coefficient that only reproduces a sentiment. Because the
fit is coarse, the deliverable of calibration is a **passing set of ordinal inversions**, not a
tuned regression — the validation cases in §e ARE the calibration target.

---

## e. Validation plan

Extend `tests/test_meta_build_validation.py` (which today locks `carry_status` per class) with a
**clear-time layer**. Add a `clear_time_signature` to each build in
`tests/data/meta_build_validation.json`: the expected `UptimeProfile` tags + a **ranked
assertion** that `effective_dps` reproduces the ladder order. The fixture's existing
"re-baseline on drift, don't patch the test" discipline carries over.

The load-bearing case from the item-9 brief, stated precisely against the committed ground truth:
**the model scored the *wrong* Druid storm build (Hunter's-Zenith, ×2.8) and was blind to the
build that actually won the day-3 pace ladder (Storm/Wolf on Waxing Gibbous, 2:03 @ T115).** The
clear-time layer must (a) make coverage surface the winning hybrid, and (b) once surfaced, rank
its `effective_dps` above the ×2.8 the sweep gave the losing storm variant — because its
screen-wide sustained companion profile + Tibault's Unstoppable engine is exactly what the
peak-damage axis can't see. This is TWO distinct failures in one case: a **coverage** miss (the
descshapes/finder gap, roadmap #1-2) *and* a **clear-time ranking** miss (this axis). The
validation case must assert both, and must NOT conflate the ladder's Gibbous/Wolf hybrid with the
board's separate modeled finalist #9 ("Storm Druid — Hurricane echo-nuke × Duelist's no-swap",
UNVERIFIED, no clear time) — they are different builds; the whole point of the board entry is
that the finder scored the wrong one.

### Concrete validation cases (this season's verified `[ladder]` data)

S14 day-3 ladder (`season14-verified-board-2026-07-02.md:18-22`, branch `docs/season14-verified-board`)
gives build→time pairs; the addendum (`season14-board-addendum-2026-07-02.md:10-22`) gives the
peak-damage model scores. The clean cases with BOTH a clear time and a model score:

| # | Build | Ground truth `[ladder]` | Peak model score | Profile tags | Assertion |
|---|---|---|---|---|---|
| 1 | **Druid Storm/Wolf** (Waxing Gibbous + Tibault's) | day-3 volume+speed leader, **2:03 @ T115** | winner **unscored** (finder scored a *different* storm build ×2.8) | `sustained` (companion) · `screen` (Storm) · resilient · engine `named:Tibault's` (Unstoppable window) | winning hybrid becomes **visible** (coverage) AND its `effective_dps` ranks **above** the ×2.8 the sweep gave the losing variant — the brief's required inversion |
| 2 | **OP-burst Barb** (No-Swap Duelist Double-Swing) | **4:26 @ T120**, first Barb of season | ×8–14 (downgraded) | `ramp` (OP fill via engine) · `cleave` · engine `named` (cliff) | `effective_dps` ranks **below** the mobile AoE builds despite a comparable/higher peak — the inversion |
| 3 | **Spiritborn** (T130 leader) | **5:35 @ T130** (ladder #1 by tier; the class that *can't* roll Duelist) | Eagle-Kiting Quill Volley ×3.6 (downgraded) | `sustained` (Resolve, `bInfinite`) · `screen` · resilient · engine `none` | reaches the *highest tier* but at a *slower pace* than the Druid — the proxy must rank tier-vs-pace coherently (tier ceiling ≠ clear speed) |
| 4 | **Sorc Wild Lightning / Ball Lightning** | S13 clean #2 ~1:50; S14 model leader | ~×9 (CONFIRMED, board leader) | `sustained` (crit-loop) · `screen` (orbit pulses) · resilient · engine `none` | its high peak AND favorable profile agree → ranks top-tier: the **negative control** (peak and clear-time do NOT always disagree; the proxy must not invert a build that genuinely wins on both) |
| 5 | **Paladin** (guide "S-tier", Duelist's Juggernaut) | **ABSENT from top-15**, day 3, despite unanimous guide S-tier | ×3.0 (downgraded) | `conditional` (group/defense-gated) · group-context input flag | must **NOT** rank as a top SOLO clear — the group-vs-solo + "modeled-strong / ladder-absent" honesty case (the board notes "an unmodeled constraint (defense/clear-time) is binding") |

Case 4 (Sorc) is deliberately a **negative control**: a proxy that penalizes *every* high-peak
build is just noise. Sorc Ball Lightning wins on both axes, so `effective_dps` must keep it on
top — the proxy earns trust by inverting only where the ladder does.

**Cross-branch citation caveat (must be honored before locking these cases):** the S14 ground
truth (the 2:03@T115 clear, the ×2.8 miss, the day-3 table, the addendum scores) is committed on
branch **`docs/season14-verified-board`**, NOT on `main` — so a fixture on `main` referencing it
would dangle. Before the follow-up loop locks case 1, either that board branch merges to `main`,
or the validation fixture pins the exact `(branch, file, line, commit-sha)` of each ground-truth
row so the cite is reproducible. Do not copy the numbers into the fixture unanchored
([[derive-from-first-principles-not-sentiment]]: `[ladder]` outcomes are tier-1 ground truth
*only* when their provenance is pinned; a floating number is hypothesis-tier).

---

## f. Implementation slices for the follow-up loop (sized, ordered)

1. **Promote the stub to a computed tag** [S] — fill `UptimeProfile` from `engine.StackSystem` /
   `EngineProfile` for the cases derivable today (sustained / ramp / engine_requirement). Surface
   `t_ramp` as a `sustained_stacks` return. No scorer change yet; a `profile_of(chain)` helper +
   tests against known builds (Overpower ramp 4s window; Resolve sustained/bInfinite).
2. **New extraction: power cooldown + payload target-shape** [M] — unblocks `burst(window,
   cooldown)` and `aoe_shape ∈ {single,cleave,screen}`. Two independent d4data reads; land each
   with a per-class regression corpus.
3. **Movement-resilience over chain factors** [M, blocked on roadmap #2 chain extractor] — tag
   each ordered chain factor with its stack system; compute the 4s-gap survival fraction.
4. **`effective_dps` proxy + factor tables** [M] — add the tables (documented, tunable) and the
   proxy to `scorer` / `reprice`; keep `chain_product` reported alongside so the peak number is
   never lost.
5. **Calibrate + extend the validation fixture** [M] — add `clear_time_signature` + the 5 cases;
   fit factor magnitudes to the ladder inversions until the ordinal assertions pass.
6. **Re-rank the sweep with `effective_dps`** [L] — hunt the clear-time cliff: a build the
   peak-damage sweep buried but whose profile (screen AoE + sustained + no engine dependency)
   makes it a real ladder contender. This is the payoff — the "before the guides" window.

## Prior-art cross-links

- `pipeline-generalization-roadmap.md:69` (roadmap #7) — this doc IS the design for that item:
  "Proc/uptime gating (prevents the always-on over-count; this is the clear-time axis: sustained
  = value × uptime)".
- `cross-class-rescore-2026-06-13.md` — the peak-damage-vs-clear-time refutation this closes.
- `pit-leaderboard-groundtruth-2026-06-13.md` — the ladder ground truth; the honesty-boundary and
  proxy anchor.
- `engine.py` — the existing ramp/sustain machinery (`EngineProfile`, `StackSystem`,
  `sustained_stacks`) the profile tag builds directly on; the Banished-Lord cliff rule.
- `magnitude.py:181` — the "package assumes the cap is reached" assumption this axis replaces
  with a modeled profile.
- `conditions.py`, `descshapes.py` (`SetTierMult.proc`, `EscapedXMult.condition`,
  `DescMult.condition`) — the extracted gate structures the `conditional` profile reads.
