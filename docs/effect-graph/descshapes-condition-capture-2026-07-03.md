# descshapes condition-capture completeness — 2026-07-03

Pipeline loop 2 **#13**. Gates the scorer arm (loop 2 #12b): the escaped-x
scoring consumer folds a mult's value into the UNCONDITIONAL `worn_product` unless
the mult carries a `condition` / `proc` / `enemy_amp` gate. PR #90's audit found
~9 of the "global"-bucket escaped-x shapes actually carry an enemy-state / kill-
window / crowd-size qualifier the flat While-only `_CONDITION` regex never saw —
so they folded unconditionally and would inflate the scorer. This slice captures
those gates, and reconciles the escaped-x ↔ set_tier condition disagreements from
divergent sentence bounds.

Reproducible: `python scripts/descshapes_escaped_x_census.py`.

## The gap

A mult's gate can sit in the damage clause as a **postfix qualifier**, not a
`While` clause: `... increased damage to Chilled enemies`, `to enemies affected by
your Damage Over Time effect`, `Every 15 kills ... increases your damage by
2%[x]`, `... if there are at least N enemies nearby`. The old `_CONDITION` regex
(`While <x>[,.]`) is blind to all of these, so the mult folded **global**.

## What landed

A **shared clause-scoped condition helper** (`_clause_condition`) now feeds the
condition field of ALL THREE mult scanners — `scan_escaped_x_mults`,
`scan_damage_mults`/`_chains` (pipe-x), and `scan_set_tier_mults` — so they agree
by construction. It runs three families, scoped to the bracket's OWN clause:

1. **Gameplay `While` gate** (`_clause_gameplay_condition`) — skips the structural
   seal equip gate, but recovers a gate compounded onto it (`While <X> Charm
   equipped and <gate>` → the gate). Terminates the capture at a coordinating
   `and`/`but` / comma / sentence end (fixes the `1.5` decimal truncation and the
   `but`-clause over-capture).
2. **Enemy-STATE target gate** (part a) — `to <State> enemies`, `to enemies that
   are <State>`, `to enemies (affected|marked) by <X>` → normalized `target: <X>`.
3. **Kill-window / crowd-size trigger** (part b) — `Every N kills` →
   `trigger: every N kills`; `at least N enemies nearby` / Lucky_03's `less than N
   … otherwise` → `trigger: N+ enemies nearby`.

**Clause scoping is the safety property.** The window runs backward to the nearest
SENTENCE boundary (so a leading `While X, …` gate stays in view) but forward only
to the nearest CLAUSE boundary (comma / `but` / sentence end). That is what keeps a
**sub-clause gate off the base mult**: `You deal 200%[x] increased damage to
enemies in Base Sigil Skills, doubled while the Power Within is unleashed`
(Warlock04_03) — the `while` governs the post-comma `doubled`, NOT the base 200%[x]
— stays unconditional. The same fix drops the next-sentence gate
`Necro05_03`/`Barb_102`/`sorc_140` and the sub-clause `doubled while …`
`paladin_084` over-attached.

Part (d): `_DMG_PHRASE_HEAD` (+passive) now tolerate the `by another / by an
additional` adverb between `by` and the bracket (shared with pipe-x). Recovered
`legendary_barb_118`, `legendary_druid_110` (escaped-x 87 → 89).

## Census movement

- `scanner_disagreements()` (escaped-x vs set_tier on proc/condition): **4 → 0**.
- Condition changes catalog-wide: **60** (escaped-x 10, pipe-x 46, set_tier 4):
  38 → `target:` (enemy-state), 3 → `trigger:` (kill/crowd), 12 → a real `while`
  gate the old fixed window missed, 7 → `None` (a cross-clause / next-sentence /
  sub-clause gate the old flat window wrongly attached).
- Emit counts unchanged (`escaped_x_mults` 87 → **89** from part d only;
  `set_tier_mults` 52, `xmark_damage_mults` 614). Condition capture never changes
  whether a shape emits — only its bucket.
- Escaped-x residual `no_clean_damage_clause` **9 → 7** (adverb family recovered).
  Remaining 7 are genuine other shapes (elided-object `increasing by 100%[x]`
  Helm_Unique_Warlock_003, set-power supersede/randomfloat set_tier owns, etc.).

## Scorer consequence (traced)

The `worn_product` split moves for any build wearing a flipped mult. Worked pin
(`test_worn_escaped_x_seals_and_charm_mirror_fold`): Malice (`to DoT-affected
enemies`) and the Ring_103 kill-window charm both flip global→conditional, so
`worn_product` 1.122 → **1.0** while `worn_product_conditional` stays **1.2342**
(the conditional product folds the unconditional one in — only the split moved).

## The 4 reconciled disagreements

| affix | was (esc / st) | now (both) | bug |
|---|---|---|---|
| Necro03_01 | `Fortify is actively healing you` / `None` | `Fortify is actively healing you` | set_tier stripped the trailing period → missed an end-of-sentence gate |
| Necro05_03 | `Army of the Dead is active` / `None` | `None` | escaped `m.end()+80` over-reached into the NEXT sentence |
| Spirit04_03 | `moving and for 1` / `None` | `moving` | `1.5` decimal truncated the flat `[,.]` capture |
| Warlock03_03 | `Shadowform but each cast consumes 1 stack` / `None` | `Shadowform` | `but` clause over-captured |
