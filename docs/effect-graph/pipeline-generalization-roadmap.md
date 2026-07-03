# Pipeline generalization roadmap — 2026-06-16

Off-season spine. Produced by an 8-class coverage audit (workflow `wf_ac1185ec-92d`) measuring
where the extraction pipeline drops/misclassifies real damage mechanics vs the d4data formulas.
Frames the work as **generalizing the scanners into a class-agnostic template — not per-class
fixes** (Phil's "Barb prototype = template, not product"). Discipline: every fix is derived from
formulas + lands with a per-shape-per-class regression corpus (see
[[derive-from-first-principles-not-sentiment]]).

## Template assessment: NOT a template yet
Coverage of build-defining damage mechanics, per class — it inversely tracks how *attribute-backed*
(vs desc-text) a class's damage is:

| Class | Coverage | Class | Coverage |
|---|---|---|---|
| Warlock | ~55-60% | Spiritborn | ~40-45% |
| Necromancer | ~50-55% | Rogue | ~40% |
| Barbarian (prototype) | ~50% | Druid | ~30-35% |
| Sorcerer | ~40% | **Paladin** | **~20-25%** |

~35-point spread. Paladin floors because its damage is ~100% desc-text with 0 real damage-payoff
attributes — exactly where the original-6-tuned `descshapes` scanners have no fallback.

**Misses by module (across all classes):** `descshapes.py` **69** · `scorer.py` 15 ·
no-extractor-exists 11 · `skill_coef.py` 8 · `buckets.py` 2 · `decompose.py` 1.
→ `descshapes.py` is the dominant chokepoint by 4×.

**What already generalizes (do NOT touch):** `buckets.assign_bucket` (0 unknowns across 2120-2336
attrs/class — the bucket fixes from PRs #57-59 hold class-agnostically); the payload-eval DSL
(`evaluate_payload_scalars` resolves every class's skill scalars — only the payload-SET *selection*
is missing); the 2H-imprint/aspect-rank resolution; `decompose`'s "scoped mults listed-not-multiplied"
guard (a correct placeholder awaiting the chain resolver, not a bug). The attribute layer is the one
genuine template; everything desc-driven is still the prototype.

## Ranked generalization worklist (build descshapes-first; later items depend on earlier extraction)
1. **Widen the descshapes damage-phrase grammar** [`descshapes.py`, high-fidelity, START HERE].
   Replace the 3-literal `_DMG_PHRASE` allow-list ("increased damage|more damage|damage increased")
   + rigid before-bracket regex with a general damage-clause matcher: qualified nouns ("Critical
   Strike Damage", "increased \<Element\> damage", "bonus … Damage"), noun-then-verb passive
   ("\<scope\> damage is increased by [x]"), interposed scope, possessive/other-subject, alt verbs
   ("grants/builds/gaining [x]"). **Unblocks ~70 dropped x-mults across all 8 classes + the universal
   Grandfather mythic.** Highest count-per-effort; prerequisite for the scorer. Land with a
   per-shape-per-class regression corpus so the grammar stays corpus-derived, not re-tuned.
2. **Named-`[x]`-CHAIN extractor + scope→power resolver** [`descshapes.py` + new chain module, the
   one genuinely NEW module]. Walk EVERY bracket per power (drop the single `break`; emit an ordered
   chain), classify each mark family, resolve the scope string ("Blessed Hammer", "Dread Claws",
   "Marksman") to its d4data skill/tag SNO so `decompose` multiplies into THAT path.
   **Magnitude-dominant:** the difference between build_estimate ~×1.08 and the true ~×15-40 for
   Paladin/Warlock/Rogue/Spiritborn — i.e. their entire build identity.
3. **Quadrant-complete the x-mark detection** [`descshapes.py`]. Ungate `_ESCAPED_X` from the
   `Talisman_SetPower_` prefix (scan uniques/aspects too); treat bare "N% increased damage" on
   aspects/sets/skill-scoped descs as an x-mult (LoH: gear-stat increased = additive, but
   skill/aspect/set increased = multiplicative); honor the `|N%x|` leading display-digit as a value
   multiplier. ~20 mechanics.
4. **Generalize the per-stack / ramp model** [`descshapes.py`]. Prose ceilings ("stacking up to N
   times" gerund), custom unit nouns ("per Ferocity / per Element / per active Conjuration"), and
   port the ramp-ceiling logic into `scan_set_tier_mults`. ~20 ramps currently collapsed to 1 stack
   (magnitude errors up to ~10-20×, e.g. Sorc Heat 5%[x] vs 75%[x] at 15 stacks).
5. **Re-architect scorer family detection** [`scorer.py`]. Derive families from class resources +
   skill-tree stacks + desc per-stack mults (not the hardcoded 5-tuple + Keyword/MaxStacks-only);
   count desc per-stack mults as damage_payoffs; add a class-OWNERSHIP gate + a damage-vs-defense
   discriminator. **Kills the cross-class Overpower/Resolve leakage that ranks a phantom generic
   nucleus #1 on all 7 non-Barb classes.** Depends on 1/2/4.
6. **skill_coef payload-set decoding** [`skill_coef.py`, RESEARCH SPIKE, deepest blocker]. ~58 core
   skill coefficients return None (every non-WW skill). The DSL evaluates fine; only the
   "which-payloads-stack" gating is undecoded (KNOWN_GAPS). Run as a separate spike that must
   reproduce the known WW coefficient before being trusted class-wide — do NOT let it gate the
   structural wins.
7. **Conditional/proc/uptime axis + conversion extractor** [`descshapes.py` + new]. Proc/uptime
   gating (prevents the always-on over-count; this is the clear-time axis: sustained = value ×
   uptime); conversion shapes ("X% of damage as \<element\>", "gain X% of \<stat\> as damage" —
   Rogue Imbuement, Necro Shadowblight, etc., currently unmodeled).

## Sequence + validation discipline
descshapes-first (#1) → chain extractor (#2) → #3/#4 in parallel → scorer (#5) → #7 → skill_coef (#6)
as a parallel research track. Every structural fix lands with a corpus-derived regression suite, and
the whole pipeline gets validated against the leaderboard's known meta builds (the validation layer)
— NOT against reported feel/damage. Then run the scorer over UNUSED combinations to hunt the
cliff-nobody-considered. Payoff: trustworthy day-1 analysis when next season's patch drops.
