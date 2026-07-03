# Roadmap #2 spec: named-`[x]`-chain extractor + scope→power resolver — 2026-06-16

Spec'd by an 8-class harvest (workflow `wf_5a348813-380`). Fixture:
`tests/data/chain_extractor_corpus.json` (21 chain cases, 219 scope resolutions). This is the
**magnitude-dominant** increment — it turns a scoped build's `build_estimate` from ~×1.08 into
its true ~×15-40 by applying scoped mults to their resolved damage path instead of discarding them.
**It moves scored numbers** — handle as a calibration-critical change.

## Finding: genuine chains are rare; bracket ROLE is the real problem
Across all classes only **12 true multi-mult chains** (n≥2 that all multiply). The other ~40
"multi-bracket" affixes are NOT product chains — they're one of:
- **RAMP** — `[base] … up to [ceiling]` is ONE mult (ceiling = sustained value). #1 already handles via `ramp_ceiling`. Must stay one.
- **SUPERSEDE** — "this bonus increases to / further increased to" under a condition → emit both, consumer takes `max()`.
- **MUTUALLY_EXCLUSIVE** — "Unstoppable enemies … take … *instead*", "While active/no Minions" → emit both, `max()`, never product.
- **CRIT-CHANCE EXCLUSION** — a `|%x|` bracket whose clause is "Critical Strike *Chance*" is NOT a damage mult; never emit (else it phantom-inflates the crit bucket). Also split the merged `Strike Chance and Critical Strike` → keep `Critical Strike`.
- **GENUINE STACK** — distinct conditions, no instead/increases-to → emit all, product normally (necro_104, barb_103, gloves_barb_100, gloves_necro_104, rogue_150, druid_104).

So the chain emitter must CLASSIFY each bracket's `chain_role` (base/alternate/supersede/stack) + `chain_group`, not just emit-all.

## Scope→power resolver (new module `kb/graph/scope_resolve.py`)
`resolve_scope(scope_str, class_name) -> ScopeTarget(category, target, resolvable)`:
- **specific_skill** (~40): scope → power SNO via a name index over `PowerNode.name` (filename stem). Normalize plurals/singulars ("Charged Bolts"→`ChargedBolt`). e.g. Pulverize→`Druid_Pulverize`, Ball Lightning→`Sorcerer_BallLightning`.
- **skill_tag** (~60): scope → `Skill_*`/`Skill_Primary_*` token via DISPLAY-name mapping (Pyromancy→`Skill_Fire`, Darkness→`Skill_Shadow`, Werewolf→`Skill_Wolf`, Demonology→`Skill_Demonology`); apply to every power carrying that tag.
- **damage_type** (~18): scope → `eDamageType` int (0=Phys,1=Fire,2=Lightning,3=Cold,4=Poison,5=Shadow). DISTINCT from the skill-tag (Fire-element ≠ Pyromancy-skill — proven by separate seal affixes).
- **bucket** (~12): scope → existing bucket (Critical Strike→crit-damage, Vulnerable→`Multiplicative_Vulnerable_Health_Damage_Bonus`, Overpower→OP bucket). Compound like "Pyromancy Critical Strike" = Skill_Fire ∩ crit bucket.
- **unresolvable** (~25): no path → carry as a LISTED remainder, NEVER fold into any product (the conservative discipline — Stored/Inner-Sight/enemy-state/Oath).

## Consumer impact (the return-type ripple)
`scan_damage_mults()` → `scan_damage_mult_chains() -> dict[str, list[DescMult]]`; keep
`scan_damage_mults()` as a compat shim `{name: chain[0]}` so the 3 consumers migrate incrementally.
Add `scope_target` to DescMult (raw `scope` stays for audit). Ripple points:
- **decompose.py** (primary): `mults.get(name)` returns a LIST → iterate. The L534 SCOPED branch
  ("listed, not multiplied") SPLITS: if `scope_target.resolvable` AND the build runs that path/bucket
  → apply that ONE mult to a new per-path/per-bucket accumulator (NOT `worn_product`); else keep
  listing. Conservation invariant (`test_conservation_no_silent_drops`) means the whole chain must be accounted.
- **magnitude.py** (`_desc_mult_for`) + **scorer.py** (`.items()`): per-stack-family now per-chain-entry — must inspect the chain, not just `chain[0]`.

## Calibration risks (this is the score-moving boundary)
- **SAFE:** pinned package multipliers (Paladin 1.48 / WW Barb 10.6 / Banished 25.9 / build_estimate 28.6) are computed from the nucleus and do NOT touch scoped worn mults → the gate anchors don't move.
- **MOVES (flag before merge):** the pinned Banished-era `worn_product 2.7` test asserts `legendary_fireUser_001_x2` (Cremator's "Fire Skill Casts") is `value is None` + 'SCOPED' in note. The resolver RESOLVES that scope (Fire/Skill_Fire) → for a Fire-converted build it would APPLY (worn_product rises); for a physical build it stays listed (the Gladiator-scope lesson — Cremator's Fire mult must NOT apply to a physical WW). Correct handling hinges on the build's actual element.
- **Net:** applying previously-listed scoped mults to their paths is a net DAMAGE INCREASE wherever a build runs that path — the intended value, but every change must be verified correct (right path, right element, Gladiator-safety) and validated against the leaderboard, not assumed.
- **Other watch-items:** ramp-vs-supersede misclassification; crit-chance leak; **cross-class classFilter leakage** (Fireball/Upheaval/Rapid-Fire resolve to OTHER classes' powers — needs a class gate); compound/intersection targets.

## Build order (when implementing)
1. Chain emitter with `chain_role` classification (ramp/supersede/alternate/stack/crit-chance-exclude) + the compat shim. Validate against the 21-chain corpus.
2. `scope_resolve.py` + the resolution map, with the **class gate** (no cross-class power resolution) and the **Gladiator-scope safety rule** (element-scoped mult applies only if the build runs that element).
3. decompose integration (per-path/bucket accumulator) — the score-moving step; verify each reprice is correct; **flag any pinned-anchor move before merge** (per the standing commitment).

## 2b done (PR #68) — hard requirements carried into 2c
- `scope_resolve.resolve_scope(scope, class)` is live + validated (207/219 exact, 12 documented). Class gate ✓, GBID-56-anchored tag map ✓, no score move (zero consumers). It resolves the path a scope NAMES; it does not apply.
- **NONE-FOLDING GATE (review finding, [[none-scope-not-genuinely-global-2026-06-16]]):** `resolve_scope(None)` returns a global bucket target with `reason="global_unverified"`. 2c MUST NOT fold it into `worn_product`/the whole-build accumulator without confirming the source desc is genuinely unscoped (`all damage` / clean `you deal`, no skill subject). 0/14 Warlock None mults are genuinely global; ~31 cross-class Nones are oblique-subject recovery failures. **Default: list-don't-fold for None** until roadmap-#2 oblique-subject recovery lands.
- **Gladiator-scope safety lands HERE in 2c** (resolve_scope deliberately defers it): an element/skill-scoped mult (`Skill_Fire`, a specific power, a damage_type) applies only if the build actually runs that path. Cremator's `legendary_fireUser_001_x2` ("Fire Skill Casts" → `Skill_Fire`) applies to a Fire-converted build, stays listed on a physical WW.
- index hygiene already applied: pure-numeric suffixes skipped; cross-class skills gated to `unresolvable`/`cross_class_leak`.
