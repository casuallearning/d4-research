# descshapes escaped-x multiplier census — 2026-07-03

Pipeline loop #6c (roadmap item **#3**, slice C). Slice A's phrase-grammar census
([[descshapes-miss-census-2026-07-03]]) deliberately **excluded** the escaped-x
population and sized it as "the bigger volume … ~dozens of mechanics … the natural
next heavy hitter." This is that slice: the accounting, the extractor, the pins.

Reproducible: `python scripts/descshapes_escaped_x_census.py` (committed alongside).

> **⚠ Counts superseded by pipeline loop 2 #13** — see
> [[descshapes-condition-capture-2026-07-03]] for the current numbers and the
> full delta. This doc is the slice-C (#6c) snapshot; #13 later widened the
> `by another / by an additional N%[x]` adverb family, so the live reproducer now
> reports **emits 89** (not 87; `aspect` 10 → **12**) and **`no_clean_damage_
> clause` residual 7** (not 9; `legendary_barb_118` + `legendary_druid_110`
> recovered). The population (103) and every other figure below are unchanged.
> Inline figures below are kept as the slice-C record and flagged `→ 89` / `→ 7`
> where they moved; the successor doc is authoritative.

## The gap

A multiplicative damage bonus is marked in the catalog **two** ways. The pipe
x-mark bracket `[..|..x..|]` (slices A/B's territory, seen by `_XMARK_BRACKET`),
**and** the ESCAPED-X constant `N%\[x\]` — a baked designer value rendered from
`{c_number}N%{c_lightgray}\[x\]{/c}`, e.g. Cathan's `200%\[x\]` Zealot Skills.
`scan_damage_mult_chains` is blind to escaped-x. The ONLY prior escaped-x coverage
was `scan_set_tier_mults`, which is `Talisman_SetPower_`-only — so **every**
escaped-x mult on a set **seal**, **aspect**, **unique**, or **generic** affix
yielded nothing. These are exactly the named-`[x]` chains metas are made of.

## Discipline ([[verify-bucket-position-primary-source]])

The `[x]` mark is the game's own **"x%"** multiplicative rendering (op-7
`Multiplicative_*` position per the LoH damage-formula model), so on a genuine
player-output clause it *is* multiplicative — but the mark alone does not prove
the clause is player output. So the extractor **reuses the same clause grammar +
slice-B clause-scoped polarity veto** the pipe-x path uses (extracted into a
shared `_damage_clause_scope`), tags every shape with its **source class** so
downstream scoring can weigh a seal vs a set capstone, and carries the **value
source** (the d4data `arStaticValues` index the constant came from) rather than
just the desc number.

## Surface scope

- **In:** affix descs (`mc.affixes()`) — the descshapes input surface.
- **OUT:** `paragon_nodes()` carry **0** escaped-x brackets, and paragon nodes are
  not in the descshapes input surface at all. `Paragon_Paladin_Legendary_002`'s
  block-scaled keystone is therefore **not forced** into this slice (per the task's
  "if paragon is out of the surface, say so"). Skills carry 250 escaped-x descs but
  the chassis has no skill slot (coverage-census gap #2) — census-only, unchanged.

## Census — population

```
escaped-x affixes with a damage bracket : 103
scan_escaped_x_mults emits (total)      :  87    → 89 after #13 (see banner)
  prior escaped-x coverage (set_tier)   :  52 set-powers
```

### Emitted by source class (87 → 89 after #13; `aspect` 10 → 12)

| source_class | count | note |
|---|---:|---|
| `set_power` | 49 | also covered by `scan_set_tier_mults` (authoritative for set scoring); here they carry the SetItemBonus gate so a unified consumer sees it ride along |
| `aspect` | 10 | codex-wrapped `legendary_*` (weapon-imprintable) |
| `unique` | 10 | unique item powers |
| `set_seal` | 10 | charm seals (`Talisman_SealAffix_Normal/Legendary_*`) |
| `generic` | 5 | seasonal / generic affixes |
| `charm_mirror` | 3 | a unique power mirrored onto a charm affix |

**Newly covered vs prior descshapes: 35** — 34 non-setpower (the actual gap) + 1
set-power (`Talisman_SetPower_Druid02_01`, which `scan_set_tier_mults` **missed**:
its `increasing the damage they take from your Earth Skills by 15%\[x\]` clause,
caught here via the HEAD grammar).

## Residual (damage-context escaped-x with NO shape) — auditable, not silent

```
  9  no_clean_damage_clause       → 7 after #13 (adverb family recovered; see banner)
  2  self_damage_or_defensive     (correct reject)
  2  resource_cost                (correct reject)
  1  randomfloat_range            (set_tier owns)
  1  increased_to_supersede       (set_tier owns)
  1  non_damage_stat              (correct reject)
```

- **Correct rejections (6):** `Amulet_Unique_Generic_102` / its charm mirror
  (`take 200%\[x\] increased damage as Burning` — the PLAYER takes it),
  `Amulet_Unique_Barb_104_x2` / mirror (`cost 25%\[x\] more Fury` — resource, not
  damage), `Boots_Unique_Warlock_002` (`25%\[x\] Movement Speed`).
- **Owned by `scan_set_tier_mults` (2):** `Sorc03_03` (`increased TO 400%\[x\]`
  supersede) and `Sorc03_01` (`random amount between 1%\[x\] and 125%\[x\]`
  RandomFloat range). The general clean-clause grammar intentionally models neither
  (no **non**-setpower affix uses either); the set-power scanner is authoritative.
- **Genuine deferred misses (3 of the 9 `no_clean_damage_clause`):** the
  **`by another / by an additional N%\[x\]`** adverb-interposed form —
  `legendary_barb_118` (`increased by another 25%\[x\]`), `legendary_druid_110`
  (`by an additional 10%\[x\]`), and `Helm_Unique_Warlock_003` (`increasing by
  100%\[x\]`, elided object). Widening `_DMG_PHRASE_HEAD`'s `by\s*$` anchor to
  tolerate the adverb would recover them **but** the anchor is shared with the
  pipe-x path — deferred to avoid an unscoped regression, counted here. **(#13
  update:** `legendary_barb_118` + `legendary_druid_110` were since recovered by
  the adverb widening → residual 9 → 7; `Helm_Unique_Warlock_003`'s elided object
  remains deferred. See the banner / successor doc.**)** The other 6
  are true rejects (fraction-of-normal `60%\[x\] of normal damage`, `bonus equal
  to 50%\[x\] of` conversion, defensive `suppressed damage amplified`, and the two
  `to N%\[x\]` set-power supersedes set_tier owns).

## What landed

- **`_damage_clause_scope`** — the pipe-x scope classifier (the big `elif` chain
  inside `_match_damage_clause`) extracted verbatim into a shared helper. Behavior-
  preserving for pipe-x (all 40 pre-existing descshapes/setbonus tests green); the
  seal-set / `Multiplicative_` bare-noun branch is inert for escaped-x by
  construction (its names aren't `_Set_`, its number isn't a formula), so escaped-x
  falls through to the verb-bare-noun branch — exactly what it wants.
- **`scan_escaped_x_mults()`** → `dict[str, EscapedXMult]`, one shape per affix:
  the primary base mult with any trailing `up to N%\[x\]` collapsed into
  `ramp_ceiling` (the sustained value), never a double-counting second mult.
  Fields: `source_class`, `value` (fraction), `value_source`, `scope`, `condition`,
  `per_unit`, `ramp_ceiling`, `enemy_amp`, `required_pieces` (set-power gate).
- **`_match_escaped_x_clause`** — reuses `_damage_clause_scope` + the slice-B
  clause veto, adds an escaped-x **self-damage guard** (`but take N%\[x\] … as
  Burning` — elided subject past the clause boundary the veto scopes to), and a
  broader **enemy-amp** test (`take … from all of your other sources`, not just
  `from you`).
- **value source** — `_escaped_value_source` traces the constant to the d4data
  `arStaticValues` index (Cathan `200` → `static_index:1`; Malice `10` → the
  fraction `0.10` at `static_index:0`), or `desc_literal` when the affix has no
  d4data file (seasonal temp affixes). Single-file read, memoized.

## Sample audit (≥10 newly-emitted, verified vs raw desc)

| affix | v | scope | ramp | verdict |
|---|---:|---|---:|---|
| `Talisman_SetPower_Pala02_03` | 2.0 | Zealot | — | ✓ `Zealot Skills deal 200%[x]`, static_index:1, **pcs=5** |
| `1HShield_Unique_Necro_100` | 0.30 | Critical Strike | 1.5 | ✓ `30%[x] CSD per Bone Storm, up to 150%[x]` |
| `Talisman_SealAffix_Normal_Bravery_02` | 0.02 | Critical Strike | 0.20 | ✓ `2%[x] CSD … up to 20%[x]` |
| `Talisman_SealAffix_Normal_Tenacity_01` | 0.10 | — | — | ✓ `gain 10%[x] increased Damage while Barrier` |
| `legendary_rogue_013` | 0.10 | Shadow Imbuement | — | ✓ `deals 10%[x] increased damage per Skill Rank` |
| `legendary_spiritborn_001_x1` | 0.30 | — | — | ✓ `deal 30%[x] increased damage to Injured` |
| `S05_BSK_Barbarian_003` | 0.05 | Earthquake | 1.0 | ✓ `+5%[x]/100 Str, up to 100%[x]` |
| `Gloves_Unique_Necro_105` | 0.005 | Bone | — | ✓ `Bone Skills deal 0.5%[x]/Essence` |
| `Ring_Unique_Generic_103` | 0.02 | — | — | ✓ the `2%[x]` mult, NOT 0.03 (the `1%[+]` twin excluded) |
| `s2_temp_rogue_001` | 0.15 | Grenade | — | ✓ `Grenade Skills deal 15%[x] more damage` (desc_literal — no d4data file) |
| `S05_BSK_Generic_005` | 0.15 | — | — (amp) | ✓ `enemies take 15%[x] … from you` (enemy_amp) |

**Uncertain / imprecise (emitted, base value honest, secondary detail lossy):**
- `S10_S05_BSK_Generic_009` (`0.2%[x] CSD instead, per Primary Resource point, up
  to 500 Resource`) — base value correct; the per-resource scaling and `instead`
  conditional aren't modelled (per_unit/ramp lossy). Roadmap #4 territory.
- `Talisman_SetPower_Druid02_01` scope captured as `your Earth` — `_clean_scope`
  strips only ONE leading determiner (`from your Earth Skills` → `your Earth`), a
  pre-existing shared-helper limitation. Earth scope conveyed; cosmetic `your`.
- `Talisman_SealAffix_Normal_Tenacity_01` condition captured as the equip gate
  (`Tenacity Charm equipped`), not the `Barrier active` gate — `_CONDITION` is
  first-`While`-wins. Both are real gates; the equip one is captured.

## For the next slice

1. **`by another / by an additional N%\[x\]`** adverb form (3 affixes) — a shared
   `_DMG_PHRASE_HEAD` widening that helps pipe-x too; do it as its own scoped slice
   with a pipe-x regression pass.
2. **per-unit / ramp VALUE modelling** (roadmap #4) — several escaped-x mults are
   per-stack/per-point/`instead`-conditional; the base value is captured, the
   scaling is not.
3. **wire escaped-x shapes into scoring** — this slice is extraction-only (no
   consumer yet), symmetric with how `scan_damage_mult_chains` landed before its
   decompose/scorer consumers. A scoring slice folds `EscapedXMult` in, weighting
   by `source_class` and honoring `required_pieces` / `enemy_amp` / `ramp_ceiling`.
