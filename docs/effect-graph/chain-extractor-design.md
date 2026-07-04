# Build-wide chain extractor — design — 2026-07-04

Pipeline generalization loop 3, item 19 (roadmap #2, "named-`[x]`-CHAIN extractor",
the **clear-time arm**). **Design slice: a design document + a non-invasive schema
stub, NOT the producer or any consumer wiring.** The producer/consumer slices are
sized in §e for the follow-up loop. Same design-first pattern as
`cleartime-design.md` (PR #86).

## Scope disambiguation — what "roadmap #2" already shipped vs what this closes

Roadmap #2 in `pipeline-generalization-roadmap.md:44` has TWO arms that got
conflated under one heading, and the **damage-magnitude arm already landed**:

- **2a — per-affix chain emitter** (`descshapes.scan_damage_mult_chains`): walks
  EVERY bracket per affix, tags each `chain_role ∈ {base, stack, alternate,
  supersede}` + `chain_group`. LIVE, tested (`test_chain_extractor.py`).
- **2b — scope→power resolver** (`scope_resolve.resolve_scope`): a scope string →
  `ScopeTarget(category, target)` with the class gate. LIVE (PR #68).
- **2c — decompose scoped fold** (`decompose.py`): applies a resolved, build-run
  scoped mult to `scoped_path_product` (the Gladiator gate). LIVE; residuals in
  `KNOWN_GAPS.md` "roadmap #2 (scoped-mult chains + fold)".

Those three turned a scoped build's `build_estimate` from ~×1.08 toward its true
~×15-40 — the **magnitude** payoff (`roadmap-2-chain-extractor-spec-2026-06-16.md`).

What is STILL missing — and what this doc designs — is the **build-wide chain
JOIN**: a single ordered object per build whose factors each carry the *per-factor
temporal metadata* (share, stack window, uptime class, engine binding) that the
**clear-time** axis needs. The magnitude arm collapses every factor into two
scalars (`package_multiplier`, `worn_product`); the temporal fields are computed
per-power in `engine.py` but **never joined to the per-factor mult**. That missing
join is the one blocker the rest of the clear-time work hangs off (below).

## The gap this closes

The pipeline extracts per-affix *shards* — `DescMult` chains, `EscapedXMult`,
`AffixStackPair`, engine `StackSystem`s, `UptimeProfile` tags — but there is **no
build-wide chain that carries per-factor data through a whole build**. The
consequences are documented across both prior loop rounds:

- **`movement_resilience_of()` has a RULE but nothing to feed it.** `cleartime.py`
  ships `ChainFactor` + `movement_resilience_of()` (the 4s-cast-gap survival rule)
  and a module note stating plainly: *"the per-factor (share, stack_system) list
  the rule consumes cannot be auto-built from a build today; a caller must
  hand-assemble it"* (`cleartime.py:630-655`). Confirmed twice
  (`cleartime-design.md:133`, item-9 slice-3 blockage).
- **The clear-time proxy takes HAND-FED profile fixtures.** `cleartime_proxy.rerank`
  consumes `list[ScoredChain]`, where each `ScoredChain` carries a hand-fed
  `chain_product` + a hand-fed `UptimeProfile` (`tests/data/meta_build_validation.json`
  → `clear_time_cases`). Nothing COMPUTES those from a build.
- **Finders see shards, not builds.** `score_nuclei` scores component COUNTS;
  `magnitude` scores a loadout into one scalar. Neither emits a whole-build chain a
  finder can sweep — the Gibbous/Wolf coverage failure (`cleartime-design.md:29-38`):
  the sweep scored the *wrong* Druid storm build (×2.8) and was blind to the winner.
- **chain[1+] conditions** (the #91 tier-1 caveat) — **T1 CLOSED, loop 3 #21.**
  `scan_damage_mult_chains` tags roles, and `_clause_condition` (PR #91) scopes each
  bracket's gate to that bracket's OWN clause. The T1 gap was the **backward-window
  inheritance**: because the backward window ran to sentence start and first-match won,
  a later bracket inherited bracket 0's gate (necro_104 bracket-1 `to Elites` tagged
  `target: Crowd-Controlled`; rogue_150_x2 bracket-1 `to Knocked Down` tagged `target:
  Vulnerable`). Loop 3 #21 adds `_chain_condition_floor`: a chain[1+] bracket's
  backward window is bounded at the previous bracket's clause (its sentence bound when
  a period/newline separates them, else the last coordinator/comma), so it reads its
  OWN clause's gate. Residuals the reliability flag still guards: (a) a genuinely
  conditional bracket on an UNMODELED target state → `None` (necro_104 `to Elites`);
  (b) the `supersede` branch's `base.condition` fallback is CORRECT (a value-
  replacement of the base applies under the base's gate), not a caveat. The build-wide
  chain carries a per-factor **condition-reliability flag** that a producer may now set
  `True` for chain[1+] the same as chain[0].

---

## a. WHAT EXISTS vs WHAT'S MISSING — the three partial joins

Three joins already exist, at three different granularities. Each carries SOME
per-factor fields and drops others. The design's job is to UNIFY them, not add a
fourth.

### The map

| Join | Granularity | Keyed by | Per-factor fields it CARRIES | Per-factor fields it DROPS |
|---|---|---|---|---|
| **`engine.py`** (`StackSystem` + `EngineProfile` + `SustainResult`) | per-**power** (the stack owner) | power SNO | `stack_duration`, `infinite_duration`, `enforced_max`, `base_cap`; `threshold`, `stacks_per_trigger`; `t_ramp`, `binding` (cap/engine-bound), `spend_rate` | the mult VALUE (magnitude); scope; condition; which affix in the loadout drives it |
| **`magnitude.py`** (`MagnitudeResult` + `EvaluatedComponent`) | per-**loadout** (a selected nucleus) | affix name | `value`, `role` (cap_raiser/additive/mult/per_stack_mult), `provenance`; `stacks`; `package_multiplier` | ORDER (collapsed to `additive_sum` × `mult_product`); `stack_duration`/`infinite_duration`; scope; condition; uptime class |
| **`decompose.py`** (`DecompositionReport` + `WornMult`) | per-**spec** (a real build) | (slot, affix) | `value`, `condition` (`WornMult.conditional`), scope (in `note`), provenance (in `note`); `worn_product`/`_conditional`/`scoped_path_product`/`set_scenario` | per-factor `stack_duration`/`infinite_duration`/engine binding; uptime CLASS; `share`; and the **nucleus's internal factors are pre-collapsed** into `package_multiplier` before decompose sees them |

### The archaeological punchline

`decompose.py` **is already the per-build join** — it iterates a real spec's
affixes, resolves scope, captures conditions, folds by discipline, and emits
per-factor `WornMult` records. It is the natural producer. But it has three holes
the clear-time axis needs filled:

1. **The nucleus is a black box.** The nucleus's internal factors (the OP stack, the
   per-stack tempers, the Banished-Lord engine) are collapsed into
   `package_multiplier` by `magnitude` *before* decompose sees them. They are NOT
   `WornMult`s — they are `EvaluatedComponent`s living inside the opaque scalar. A
   build-wide chain must surface them as factors. `magnitude` already *retains*
   them (`MagnitudeResult.components`); they are simply not exposed as chain factors.
2. **The stack-system binding is not threaded per factor.** The affix→power crossing
   already EXISTS — this is the correction that most sharpens the no-new-math thesis.
   `assemble.py:75` builds `graph.affix_to_power` (`affix name -> power name (grants)`,
   populated `:175` from `affix.passive_power`) and `:76` the inverse
   `power_to_affixes`; `scorer.py:93` carries `Family.owner_power` (the stack-owning
   power SNO); and `chassis.py` already USES both — `:87`
   `stack_system(cand.family.owner_power)` and `:245` `banished_shape_profile(affix)`
   (itself affix-keyed, resolving the owner at `engine.py:86` via
   `affix.passive_power`). So the join is live at **chassis/family granularity** (one
   owner power per nucleus candidate). What is missing is the **per-FACTOR** thread:
   each chain factor needs ITS own stack owner, not the family's single one — in
   particular a WORN mult whose stack is owned by a NON-granting power (the family's
   `owner_power` doesn't cover it), and the many static-gear factors that own no stack
   at all (engine-binding `none`). The building blocks (`affix_to_power`,
   `banished_shape_profile(affix)`, `stack_system(owner)`) are all in hand; the work
   is applying them per factor instead of once per candidate.
3. **No `share`.** `movement_resilience_of` weights each factor by its share of the
   chain product. The magnitude is present (`WornMult.value`, `EvaluatedComponent.
   value`) but never turned into a normalized weight.

**So the "missing extractor" is not new mult math, and not even a new join — it is
GENERALIZING the existing chassis/family affix→power join to per-factor granularity,
plus the two metadata fields (per-factor stack binding, uptime class) nothing carries
per-factor yet.**

---

## The unify decision — one join object, don't quadruplicate

**Decision: introduce ONE build-wide chain object whose factor type PROJECTS TO the
existing `cleartime.ChainFactor` (the type `movement_resilience_of` already consumes)
via a `to_movement_factor()` method — NOT a subclass; a richer record that hands back
a `ChainFactor` — PRODUCED by `decompose` (the existing per-spec join) as a JOIN over
`magnitude`'s evaluated component values, `engine`'s stack systems, and
`cleartime.profile_of`. It adds no new computation — it reuses the values the three
joins already produce and threads the two temporal fields none of them carries.**

Why a new object and NOT just extending `WornMult` in place (the alternative the
brief names):

- `WornMult` covers only the mults OUTSIDE the nucleus. The nucleus factors are a
  DIFFERENT per-factor type (`EvaluatedComponent`) buried in `package_multiplier`.
  Extending `WornMult` would model half the chain. The chain factor is precisely the
  record that **unifies `EvaluatedComponent` + `WornMult`** into one shape — that
  unification IS the new object; there is no "just extend the existing one," because
  there are two existing ones.
- The factor should PROJECT TO `cleartime.ChainFactor`, so `movement_resilience_of`
  is fed directly with zero adapter. Giving the build-wide factor a
  `to_movement_factor()` method that returns a `ChainFactor` (carrying every field
  the movement rule reads) wires the design's central seam at the type level — a
  projection, not inheritance, so the richer record stays free to add fields the rule
  ignores.

Net: the new `kb/graph/chain.py` is a thin JOIN layer, not a fourth reimplementation
of the multiplier pipeline. It composes `magnitude` (values), `engine` (stack
systems), `cleartime` (`profile_of`, `ChainFactor`, `UptimeProfile`), and
`scope_resolve` (targets) — every one of which already exists and is tested.

---

## b. The chain object — schema

Two frozen dataclasses in `kb/graph/chain.py` (the stub lands these + invariants,
no producer):

```
BuildChainFactor:                     # one multiplier in a build's chain
  value:            float             # mult FRACTION (0.8 => x1.8); 1+value > 0 (invariant)
  source:           {affix, power, set, seal}   # what kind of thing contributes it
  label:            str               # the affix/power SNO or human label
  scope:            str | None        # resolved damage-path scope (None = whole-build)
  # --- condition (chain[0]-reliable; the #91 T1 caveat lives here) ---
  condition:        str | None        # the gate governing this factor
  condition_reliable: bool            # False = a chain[1+] non-head gate (T1 caveat);
                                      #   a reliability flag with no condition is a bug (invariant)
  # --- stack data (the join to engine.StackSystem / EngineProfile) ---
  per_stack:        bool
  cap:              float | None      # [data: AffixStackPair.cap_value / StackSystem.enforced_max]
  stack_duration:   float | None      # [data: buff tDuration]; None = no decay clock
  infinite_duration: bool             # [data: bInfinite]; mutually exclusive with stack_duration (invariant)
  requires_refresh: bool              # needs spend/recast to hold
  engine_binding:   {none, generic_spend, named}   # reuses cleartime.EngineRequirement
  engine_affix:     str | None        # named engine's SNO; set iff binding == 'named' (invariant)
  # --- uptime class (from cleartime.profile_of over this factor) ---
  uptime_profile:   UptimeProfile | None   # the design §b temporal shape; None until the join runs
  # --- provenance ---
  provenance:       tuple[str, ...]   # per-field [data]/[derived]/[assumed]/[input] tags

  def to_movement_factor() -> cleartime.ChainFactor   # THE seam: share = log1p(value)

BuildChain:                           # one whole build
  build_name:     str
  class_name:     str
  nucleus_family: str | None
  factors:        tuple[BuildChainFactor, ...]
  complete:       bool                # honesty flag: every factor carries a uptime_profile join
                                      #   (invariant: complete => all factors joined)
  provenance:     tuple[str, ...]

  chain_product   -> float            # Π (1+f.value) — the peak, feeds the proxy
  movement_factors() -> list[ChainFactor]   # projection feeding movement_resilience_of
```

### Honesty boundary — per field, what's derivable today

| Field | Derivable today? | From |
|---|---|---|
| `value`, `label`, `source` | **Yes** | `magnitude.EvaluatedComponent` / `decompose.WornMult` — already computed |
| `scope` | **Yes** | `scope_resolve.resolve_scope` (2b, live) |
| `condition` (chain[0]) | **Yes** | `_clause_condition` — clause-scoped per bracket (PR #91) |
| `condition_reliable` | **Yes** | T1 LANDED (loop 3 #21): the chain[1+] backward window is bounded to the bracket's own clause (`_chain_condition_floor`), so a producer may set `True` for chain[1+] the same as chain[0]. Residual `None` for an unmodeled target state (necro_104 `to Elites`); the `supersede` `base.condition` fallback is correct |
| `per_stack`, `cap` | **Yes** | `DescMult.per_stack_family` / `AffixStackPair.cap_value` |
| `stack_duration`, `infinite_duration`, `enforced_max` | **Yes** | `engine.stack_system(owner_power)` — join LIVE at family granularity (`chassis.py:87`); **the new work is threading it per-FACTOR** (§e slice 1) |
| `engine_binding`, `engine_affix` | **Yes** | `engine.banished_shape_profile` + `_SPEND_ENGINE_AFFIXES` |
| `uptime_profile` | **Yes** | `cleartime.profile_of` (slice-1/2 producer, live) — once the stack join above supplies its inputs |
| `requires_refresh` | **Partial** | `True` for a finite-duration spend-fed stack; `False` for `bInfinite`/static — derivable from the stack system, but the "spend-fed" bit needs the engine binding |
| `share` (for movement) | **Derived** | `log1p(value)` in `to_movement_factor()` — the principled weight so Σ(surviving log-shares)/Σ(log-shares) approximates the surviving fraction of the product |
| — the movement 4s-gap survival itself | **Rule today, WIRING is this extractor** | `ChainFactor.survives` (live); the feed is exactly what this object supplies |

**T1 LANDED** (`#91` tier-1, loop 3 #21): a *reliable* condition on non-head chain
entries. The flag modeled the unreliability while the fix was pending; the fix (the
backward-window bound, §e slice 5) has landed, so chain[1+] gates are now clause-
scoped per bracket like chain[0].

**INPUTS** (never derived, per the `cleartime-design.md` §a boundary): `spend_rate`,
`cast_gap`, `pack_density`, trigger `uptime` — surfaced via each factor's
`uptime_profile.inputs_used`, unchanged from the existing producer.

---

## c. Consumer seams

### movement_resilience_of() — the 4s cast-gap rule, finally wired

Today `movement_resilience_of(factors)` needs a `list[ChainFactor]` that "a caller
must hand-assemble." The seam:

```
resilience = movement_resilience_of(build_chain.movement_factors())
```

`BuildChain.movement_factors()` projects each `BuildChainFactor` to a `ChainFactor`
(`share = log1p(value)`, plus the stack fields already carried), so the rule's feed
is the build chain — no hand-assembly. A resilient build (all `sustained`/`bInfinite`
/static) → 1.0; an OP-burst whose whole chain is a finite spend-fed stack → ~0 (the
Banished-Lord cliff). The stub proves this composes at the type level (test:
`movement_resilience_of(chain.movement_factors())` runs and gives the expected
fraction for a mixed chain).

### The clear-time proxy — computed chains replace hand-fed fixtures

`cleartime_proxy.rerank(list[ScoredChain])` today gets hand-fed `(chain_product,
UptimeProfile)` pairs. The seam:

```
ScoredChain(name=build.name,
            chain_product=build_chain.chain_product,          # computed, not hand-fed
            profile=uptime_of(build_chain))                   # aggregate UptimeProfile
```

where `uptime_of(build_chain)` composes the per-factor `uptime_profile`s into ONE
build-level `UptimeProfile` (the dominant/binding factor's temporal shape + the
build's `aoe_shape` + the `movement_resilience` from the seam above). The proxy math
is unchanged; only its INPUTS stop being hand-fed. The `aoe_shape` stays an INPUT
this slice (payload target-shape is `cleartime` §f slice 2, already partially
landed via `power_shape.py`).

### A finder — ranking whole-build chains (the Gibbous/Wolf hole)

The peak-damage sweep scored the wrong Druid storm build (×2.8) and MISSED the
winner. A finder that sweeps **whole-build chains** would surface it. Concretely,
the sweep iterates over:

- a candidate loadout generator (the existing nucleus + worn-mult selection space
  `decompose` already resolves) → for each candidate, build a `BuildChain`;
- `chain_product` gives the peak (what the sweep sees today);
- `uptime_of(chain)` + `movement_factors()` give the temporal profile the sweep is
  BLIND to today;
- `cleartime_proxy.rerank` orders them by `effective_dps`.

**What minimal chain-completeness would have surfaced Gibbous/Wolf:** the winning
hybrid's companion factor is `sustained` + its Storm factor is `screen` AoE + its
Tibault's factor is a mobility engine (`named` engine, high `movement_resilience`).
A chain that carries those three temporal fields — even with a modest
`chain_product` — re-ranks ABOVE the ×2.8 losing variant under the proxy's
`aoe_multiplier` + `movement_factor`. The finder doesn't need a bigger peak; it
needs the chain to CARRY the profile so `rerank` can see the pace advantage. That is
exactly what `BuildChain` supplies and shards do not. (The COVERAGE half — making
the finder *generate* the Gibbous/Wolf candidate at all — is roadmap #1's descshapes
widening + the finder's candidate space; this design supplies the chain the
candidate is scored THROUGH, not the candidate generator.)

---

## d. Validation plan

Same ladder ground truth as the proxy (`season14-verified-board` @ f14f054 + the #95
`clear_time_cases` fixtures). The chain extractor's acceptance is a **reproduction**
test, not a new ground truth:

> **Acceptance: for the builds whose specs are modeled (Sorc Ball Lightning, Barb
> OP No-Swap Duelist, the Druid *losing* storm variant), the COMPUTED `BuildChain`
> must reproduce the hand-fed `clear_time_cases` inputs — `chain_product` ==
> `peak_model_score` and `uptime_of(chain).profile/aoe_shape/movement_resilience/
> engine_requirement` == the fixture `profile` dict — to within the documented
> tolerance.**

That is: the extractor is trusted when the chain it computes for a KNOWN build
equals the fixture a human hand-fed for that build. Where they diverge, either the
fixture was wrong (re-baseline, per the fixture's "re-baseline on drift, don't patch
the test" discipline) or the extractor is — and the divergence names which factor.

Boundaries honored:
- **Only the modeled specs.** Case 1's *winner* (Gibbous/Wolf) and case 5 (Paladin,
  group-role) are NOT reproduction targets — the winner is a COVERAGE gap (the
  finder can't generate it yet), Paladin is a group-context INPUT. Asserting
  `computed == hand-fed` for an unmodeled build would be asserting against a number
  nobody computed.
- **Cross-branch cite caveat** (`cleartime-design.md:266`): the S14 ground truth is
  on `docs/season14-verified-board`, pinned by `(file, line, commit)` in the
  fixture. The reproduction test reads the fixture, not the board directly — so it
  does not dangle on `main`.
- **Ordinal, not cardinal.** The proxy's ranking assertions are unchanged; the
  extractor only replaces the proxy's INPUTS with computed ones. If the computed
  inputs reproduce the hand-fed ones, the existing ordinal assertions still pass by
  construction — that is the regression safety net.

---

## e. Implementation slices (sized, ordered, with dependencies)

1. **Generalize the affix→power join to per-factor** [S–M] — the keystone, but
   SMALLER than a from-scratch join: the crossing already exists at family
   granularity (`graph.affix_to_power`, `Family.owner_power`, and chassis's live
   `stack_system(owner_power)` / `banished_shape_profile(affix)` calls). The genuinely
   NEW work is (a) per-factor owner resolution — for the nucleus factors reuse
   `cand.family.owner_power`; for a WORN mult whose stack is owned by a non-granting
   power, resolve via `graph.affix_to_power` / the factor's own passive power; (b) the
   honest fallthrough for factors that own NO stack (static gear `[x]` → engine-binding
   `none`, no `stack_duration`). Attach `stack_duration`/`infinite_duration`/
   `engine_binding`/`cap` per factor. Land with a per-affix regression corpus
   (Overpower stack via family owner, Duelist `AffixStackPair`, Resolve `bInfinite`, a
   non-granting-power worn mult, a static aspect). **Blocks everything below.**
2. **`decompose` produces the `BuildChain`** [M, dep 1] — surface `magnitude`'s
   `EvaluatedComponent`s as nucleus factors + the existing `WornMult`/scoped/set
   factors, join each via slice 1, call `cleartime.profile_of` per factor. No
   consumer change; `decompose`'s existing pins (package/worn/build_estimate) must
   NOT move (the chain is ADDITIVE output, like `scoped_path_product` was). Assert
   conservation: every priced factor appears in the chain.
3. **`movement_resilience_of` wiring** [S, dep 2] — replace the hand-assembled
   factor list in the validation fixtures with `chain.movement_factors()`. This is
   the `cleartime.py:630` blockage lifting; it is also `cleartime-design.md` §f
   slice 3 unblocking.
4. **`uptime_of(chain)` aggregator + proxy seam** [M, dep 2] — compose per-factor
   `uptime_profile`s into one build `UptimeProfile`; feed `cleartime_proxy.rerank`
   computed `(chain_product, profile)` instead of hand-fed. The §d reproduction
   test lands HERE (computed == hand-fed for the 3 modeled specs).
5. **T1: reliable chain[1+] conditions** [M, INDEPENDENT] — **LANDED (loop 3 #21).**
   `_clause_condition` (PR #91) was already clause-scoped per-bracket; T1 fixed the
   **backward-window inheritance** by BOUNDING the window (`_chain_condition_floor`) at
   the previous bracket's clause, so a later bracket reads its own clause's gate rather
   than inheriting bracket 0's. Verdict on the two edge shapes the design flagged: a
   leading `While X` in a later bracket's OWN sentence survives (sentence-bound guard);
   the `supersede` branch's `base.condition` fallback is CORRECT and unchanged (a
   value-replacement of the base applies under the base's gate). Zero chain[0]
   movement (census pin); the only chain[1+] flips are necro_104::1 (→ `None`, its true
   `to Elites` gate is an unmodeled state) and rogue_150_x2::1 (→ `target: Knocked
   Down`, its own gate). `condition_reliable` can now be set `True` for chain[1+].
6. **Finder sweep over whole-build chains** [L, dep 2+4] — the payoff: sweep
   candidate loadouts → `BuildChain` → `rerank`; hunt the clear-time cliff the
   peak-damage sweep buried. Depends on the descshapes/candidate-generator coverage
   work (roadmap #1) to *generate* the Gibbous/Wolf-shaped candidate; this slice
   scores whatever the generator emits THROUGH the chain.

**Where T1 lands:** slice 5, independent of the join/producer spine (1→2→3/4→6). The
chain object carries `condition_reliable` from day one (the stub enforces the flag's
invariant); T1 (LANDED loop 3 #21) lets a producer set a derived `True` for chain[1+]
entries instead of a conservative `False`.

---

## The schema stub (this slice)

`kb/graph/chain.py`: the two frozen dataclasses above + `to_movement_factor()` /
`movement_factors()` / `chain_product`, with the invariants enforced from day one
(the Copilot-lesson: enforce what the docstring promises). **No producer in
`decompose`, no consumer in the proxy** — the #86 pattern. Invariant tests in
`tests/test_build_chain.py` (pure, no d4data — the module imports only
`cleartime`, which is d4data-free at import).

Invariants the stub enforces:
- `1 + value > 0` (a valid multiplier; `log1p(value)` defined for the movement share).
- `source ∈ {affix, power, set, seal}`.
- `engine_binding == 'named'` ⟺ `engine_affix` set (mirrors `UptimeProfile`).
- `infinite_duration` and a finite `stack_duration` are mutually exclusive (a buff
  either time-decays or doesn't — the `engine.py` model).
- `condition_reliable is False` requires `condition is not None` (a reliability flag
  on no condition is a producer bug).
- `cap`, `stack_duration` ≥ 0 when set.
- `BuildChain.complete` ⟹ every factor carries a `uptime_profile` (the honesty flag
  can't lie).
- `to_movement_factor()` returns a `ChainFactor` whose stack fields match, so the
  proxy/movement seam composes — tested by running
  `movement_resilience_of(chain.movement_factors())` on a mixed chain.

## Prior-art cross-links

- `roadmap-2-chain-extractor-spec-2026-06-16.md` — the magnitude arm (2a/2b/2c); this
  doc is the clear-time arm of the same roadmap item.
- `cleartime-design.md` — the uptime-profile tag + proxy this chain FEEDS; §f slice 3
  ("movement-resilience over chain factors, blocked on roadmap #2") is unblocked by
  this object.
- `cleartime.py:630-655` — the module note stating the movement rule's feed cannot be
  auto-built today; this design IS the feed.
- `engine.py` — the per-power stack join (`StackSystem`/`EngineProfile`/`SustainResult`)
  slice 1 threads into each factor.
- `magnitude.py:180` — "package assumes the cap is reached"; the chain carries the
  per-factor temporal metadata that lets a consumer stop assuming it.
- `decompose.py` — the per-spec join that becomes the `BuildChain` producer (slice 2).
- `KNOWN_GAPS.md` "roadmap #2 (scoped-mult chains + fold)" — the magnitude-arm
  residuals, distinct from this clear-time arm.
