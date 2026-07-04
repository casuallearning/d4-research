# descshapes phrase-grammar miss census — 2026-07-03

Pipeline loop #6a (roadmap item #1, slice A). Reproduces the off-season coverage
audit's "`descshapes.py` is the dominant extraction chokepoint" finding
([[pipeline-generalization-roadmap]], 69 misses / 4× the next module) **at the
current catalog state** (`3.0.2.71886`, 6,178 affixes), then closes the top
phrase families. This doc is the map for slices B/C.

Reproducible: `python scripts/descshapes_miss_census.py` (committed alongside).

## What "miss" means here (scope of slice A)

The roadmap's item #1 is the **damage-phrase grammar** — matching the clause
around a **pipe x-mark bracket** `[..|..x..|]` and deciding it is a player
damage-output multiplier. So this census is deliberately narrowed to that
population:

- **Population** = affixes whose stripped desc contains a pipe x-mark bracket
  **adjacent to a damage-output noun** (not `Damage Reduction` / `Critical Strike
  Chance` / `Generation` / …). 528 affixes qualify.
- **Extracted** = `scan_damage_mult_chains()` emits ≥1 `DescMult` for the affix.
- **Miss** = a genuine player-damage-output multiplier the grammar drops (affix
  yields **zero** shapes).

**Deliberately OUT of scope** (owned by other roadmap items, not counted as
phrase-grammar misses):
- **escaped-x** `N%[x]` and **bare-%** `[..|%|]` on non-set affixes → roadmap #3
  (`_ESCAPED_X` ungating). These are a *bracket-detection* gap, not a phrase gap.
- **flat weapon payloads** `[(Weapon_Damage…)||]` → not multipliers at all
  (empty `||` mark); a payload extractor's job.
- **per-unit / ramp magnitudes** (`per Corpse`, `up to [F]`) → roadmap #4. Slice
  A only has to *detect the mult*; the ramp/per-unit VALUE stays roadmap #4.
- **partial misses inside an already-extracted affix** — the census counts at the
  affix level (zero-shape). One such intra-affix miss was still fixed as a
  side-effect (`1HTotem_Unique_Druid_01_x2`, below).

The clustering is regex/structure-based (leading verb + tail noun), no embeddings.

## Census — BEFORE (main @ 46823b7)

```
affixes with a pipe-x damage bracket : 528
affixes descshapes extracts a mult   : 600
GENUINE PHRASE-GRAMMAR MISSES        :  14
```

| Family | Misses | Shape | Why the old grammar dropped it |
|---|---:|---|---|
| `verb_bare_damage_noun` | 6 | `deal/gain/grant [x] <scope> damage` | tail has **no** `increased/bonus/additional` adjective; the old `_DMG_PHRASE_TAIL` required one. The pipe x-mark alone marks it multiplicative. |
| `grant_crit_vuln_op_damage` | 4 | `gain/grant [x] Critical Strike \| Vulnerable Damage` | same missing adjective, on a multiplier-**category** noun (the codebase already accepts *`increased` Critical Strike Damage*). Incl. elided-verb `… Chance and [x] Critical Strike Damage`. |
| `enemy_takes_amp` | 2 | `enemies take [x] damage from you` | bare noun (spiritborn_014) **and** the polarity guard's `you take` veto false-firing on `by you take` (Druid_119). Offensive amp reads as defensive. |
| `set_power_bare_x_damage` | 2 | `x[Affix_Value_1*100\|%x\|] Damage` | a SetPower tier's pipe-x bare noun; `scan_set_tier_mults` only sees **escaped**-x. Different scanner → **deferred to slice B**. |

Correct rejections in-population: 1 (a real defensive `Damage Reduction`), plus
the whole non-damage-noun universe the population filter already excludes.

### The 14 misses (source ids)

- **verb_bare_damage_noun**: `legendary_druid_047_x2`, `1HFocus_Unique_Warlock_002`,
  `legendary_sorc_117_x2`, `1HScythe_Unique_Necro_100` (+`S10_` variant),
  `legendary_generic_120`, `legendary_druid_075_x2`.
- **grant_crit_vuln_op_damage**: `legendary_druid_029`, `legendary_sorc_138`,
  `s3_temp_aspect_sorc_007`, `legendary_paladin_040`.
- **enemy_takes_amp**: `legendary_spiritborn_014_x1`, `Legendary_Druid_119_x2`.
- **set_power_bare_x_damage** (deferred): `Talisman_SetPower_Small_Generic01_01`,
  `Talisman_SetPower_Small_Generic01_02`.

## Slice A — what landed

One unified grammar branch in `_match_damage_clause` (fits the existing elif
chain; fires only after the adjective/head/passive/set-seal branches miss):

- **verb + bare damage noun** — `_DMG_VERB_HEAD` (`deal/gain/grant/gaining/
  inflict`, tolerating an interposed scope like *grants your Earth Skills*) + the
  existing `_DMG_BARE_NOUN` tail, guarded by `_DMG_BARE_NONOUTPUT` so
  `grants you [x] Damage Reduction` never collects.
- **elided-verb category grant** — `_DMG_ELIDED_AND` + `_DMG_MULT_CATEGORY`
  (`… Chance and [x] Critical Strike Damage`), accepted **only** for a
  Crit/Vuln/Overpower-Damage category noun (too loose for a bare `damage`).
- **offensive enemy amplification** — an `enemy_amp` flag set from the definitive
  offensive markers `damage from you` (tail) / `by you take` (head). It both
  licenses the bare-noun branch for `enemies take …` and **exempts** the clause
  from the `you take` polarity veto — while a genuine defensive `you take [x]
  damage` (no `from you`) is still rejected.

The pipe x-mark is what makes the bare noun safe to treat as a mult — the same
licensing the existing set-seal bare-noun path already relies on.

## Census — AFTER (this branch)

```
affixes with a pipe-x damage bracket : 528
affixes descshapes extracts a mult   : 613   (+13, verified real / 0 garbage / 0 removed)
GENUINE PHRASE-GRAMMAR MISSES        :   2   (only the deferred set_power family)
```

> **Superseded by pipeline loop 2 #14** (see the update section at the bottom):
> the 2 `set_power` tiers were reclassified from a genuine miss to a **correct
> rejection** (they belong to the gated set-tier scanner, not this grammar), so
> the reproducer now reports **0 genuine phrase-grammar misses**.

**Closed 12 of the 14 misses.** Per family: verb_bare 6→0, grant_crit_vuln_op
4→0, enemy_amp 2→0, set_power 2→2 (deferred — since reclassified, below). Mult count `600 → 613` (+13
affixes; `legendary_druid_075_x2` emits a 2-mult Companion/Crit chain, and the
pre-existing `1HTotem_Unique_Druid_01_x2` gained its previously-dropped
`gain [x] Critical Strike Damage` clause alongside its already-caught Poisoning
mult). Every added mult hand-verified: scopes are `Earth / Shock / Companion /
Critical Strike / Vulnerable / Poisoning` or global(None); **0 garbage scopes, 0
duplicate shapes, 0 pre-existing extractions removed.** `per_stack_family_mults`
(10) and `set_tier_mults` (52) unchanged.

Regression corpus: `tests/test_descshapes_bare_noun_families.py` — all 12
positives are verbatim catalog descs with source ids, plus 5 near-miss negatives
(4 real `Damage Reduction` grants + 1 constructed `you take` defensive) and a
whole-catalog no-duplicate-shape overlap guard.

## For slices B/C — recommended next families

1. **`set_power_bare_x_damage` (2)** — `x[Affix_Value_1*100|%x|] Damage` in
   `Talisman_SetPower_*` tiers. **Reclassified in loop 2 #14 as a correct
   rejection of THIS grammar** (see the update below): a piece-gated set power
   must be scored by the gated `scan_set_tier_mults`, never the worn/generic
   phrase grammar. The genuine remaining work is a `scan_set_tier_mults` PIPE-x
   extension (it reads escaped-x `N%[x]` only) plus dual-source `Affix_Value`
   resolution — overlapping roadmap #3. Small, but a set-tier-scanner slice, not
   a phrase-grammar one.
2. **The polarity-guard `reduced damage` false-veto** (out of this population —
   it's an already-partially-handled affix, not a zero-shape miss, so not in the
   14). `legendary_necro_053` "*your Minions take [x] reduced damage and you deal
   [x] increased Summon Damage*" loses its real `increased Summon Damage` mult
   because `_DMG_NEGATIVE` scans a preceding-clause `reduced damage` in the same
   80-char head window. Tightening the veto to the bracket's own clause (respect
   the PR #65 Warlock-per-Wrath tradeoff) recovers it. Worth a targeted slice.
3. **escaped-x on non-set affixes (roadmap #3)** — the bigger volume sits here,
   NOT in the pipe-x phrase grammar. The census's excluded population (bare-% /
   `N%[x]` on aspects/uniques, e.g. `spiritborn_001_x1` "*30%[x] increased
   damage to Injured*") is ~dozens of mechanics and is the natural next heavy
   hitter once the pipe-x phrase grammar is closed. Recommend B or C picks up #3
   as its own slice rather than folding it into phrase-grammar.

## Update — pipeline loop 2 #14: the `set_power` residual, resolved

The 2-affix `set_power_bare_x_damage` residual was investigated affix-by-affix
and **reclassified as a correct rejection** of the phrase grammar (the reproducer
now prints `GENUINE PHRASE-GRAMMAR MISSES: 0` / `CORRECT REJECTIONS: 2`).

The two affixes:

| affix | tiers | pipe-x mult | value (`Affix_Value_1`) |
|---|---:|---|---|
| `Talisman_SetPower_Small_Generic01_01` | 2pc | `x[..\|%x\|] Damage` (global) | 0.1 → global ×1.10 |
| `Talisman_SetPower_Small_Generic01_02` | 3pc | `x[..\|%x\|] Damage to Elites` (scoped) | 0.15 → ×1.15 vs Elites (Affix_Value_1=0.15; the file's 0.1 is Affix_Value_2) |

Both are **real, piece-gated** set powers (`required_pieces` 2 and 3, from the
SetItemBonus group-109 gate) with a genuinely multiplicative damage buff — so
they are extractable *in principle*. But the honest disposition is **not** to
route them through this grammar:

- **Wrong consumer.** `scan_damage_mult_chains` feeds the worn/generic-mult path,
  which has **no SetItemBonus piece gate**. Emitting a piece-gated set power there
  would score it as an independently-equippable worn mult — the exact miss the
  `required_pieces` gate was added to prevent (Kwatli's Grace / Everflame 5pc,
  pipeline loop #1). The grammar **rightly declines** it.
- **Correct consumer is the gated set-tier scanner.** These belong to
  `scan_set_tier_mults`, which today reads only **escaped-x** `N%[x]` constants
  and so is blind to their **pipe-x** brackets. Closing them is a
  `scan_set_tier_mults` extension: (a) a pipe-x bracket path, and (b) resolving
  `Affix_Value_1*100` — whose value lives in the **catalog attributes**
  (positional `{id,value}`), a different source than `resolve_formula`'s loader
  `Affix_Value_N` names — plus re-pinning the `set_tier_mults (52)` count and any
  build-estimate anchors it moves. That is a set-tier-scanner **slice** (the
  deferred "slice B" / roadmap #3 overlap), **not a phrase-grammar polish item**,
  so it is left tracked here rather than half-wired through the wrong path.

Change: `scripts/descshapes_miss_census.py` now routes the `set_power_bare_x_
damage` family into `correct_rejections` (`set_power_owned_by_set_tier_scanner`)
with the reasoning inline. No extraction code changed; no scored value moved.
