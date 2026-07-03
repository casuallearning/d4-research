---
name: d4-theorycraft
description: Build modification + comparison loop for D4 theorycraft. Triggers on "what if I swap X for Y", "is A better than B", "compare these two builds", "should I use X instead of Y", "find the biggest cliff edge in my build". Uses d4_theorycraft_compare for one-shot what-ifs and d4_optimize_swap for slot-level optimization. Pairs with d4-research (decision tree + retrieval).
---

# d4-theorycraft

Phil's bread-and-butter loop: **perturb a build → see the damage delta → iterate**. Faster than re-gearing in-game; honest because every contribution is catalog-grounded.

## When this skill fires

Trigger phrases:
- "What if I swap X for Y?"
- "Is A better than B for me?"
- "Compare these two builds"
- "Should I use X instead of Y?"
- "What's the highest-impact stat / aspect / temper?"
- "Find the cliff edge"
- "Optimize my [slot]"

If Phil is asking for a NEW build (not a tweak), defer to `d4-research`'s `d4_propose_build` flow first, then come back here for tuning.

## Core loop (one tool call)

For "what if I change X" questions, use **`d4_theorycraft_compare`** — it does modify + aggregate before/after + diff in one round-trip. Don't manually pipe `d4_theorycraft_modify` → `d4_simulate_build` separately for comparisons.

```
d4_theorycraft_compare(
  build = <Phil's current build dict>,
  modifications = [{"action": "swap_aspect", "slot": "Amulet", "to": "legendary_X"}],
  target_overpower = true   # default; true is right for burst-build classes
)
```

Returns `{modifications_applied, before, after, diff}`:
- `before.buckets` / `after.buckets` — full pre/post aggregation (additive_pct, mult chain, crit, vuln, etc.)
- `diff.additive_delta_pct` — flat additive bucket change
- `diff.multiplicative_chain_a` / `_b` — full chain product (multiply this by additive_x × crit × vuln × main_stat × weapon × skill_coef for total damage)
- `diff.multiplicative_per_source` — per-entry deltas for chain entries **present in BOTH builds**

## Surfacing the verdict

After the call, structure the answer as:

1. **Net delta** — quote `chain_b / chain_a` ratio (or computed total damage delta if you have weapon/main_stat). Lead with the number.
2. **Where the change lives** — which buckets shifted, which mult sources appeared/disappeared. Use `notes` from before/after to explain.
3. **Verdict** — A wins / B wins / neutral, with a one-line reason grounded in the diff.

Example response shape:

> **Verdict: B wins by ~+18% per-tick.**
>
> The Cremator's → Heavy Hitting swap drops a +135%× sustained mult (Cremator's, Fire-conditional) and adds +80%× sustained mult (Heavy Hitting, OP-conditional). Net mult chain: 9.4× → 11.1×. Additive bucket unchanged.
>
> *Caveat*: Cremator's is gated on Fire Skill Casts (always active for your Fire-converted WW). Heavy Hitting is gated on OP charges (always active for you). Both fire 100% of the time for your build, so the swap is a real upgrade.

## Mod action reference

`d4_theorycraft_modify` and `d4_theorycraft_compare` accept the same `modifications` list. 13 actions:

| Action | Required fields | Use for |
|---|---|---|
| `swap_aspect` | `slot`, `to` (or `to: null` to remove) | Change the legendary aspect imprinted on a slot |
| `remove_aspect` | `slot` | Strip an aspect (rare in real builds) |
| `swap_item` | `slot`, `to_item_id` | Replace the base legendary/unique on a slot |
| `set_temper` | `slot`, `temper: {affix_id, values, greater?}` | Replace the FIRST temper on the item |
| `add_temper` | `slot`, `temper: {...}` | Append a temper (most slots cap at 2) |
| `remove_tempers` | `slot` | Strip all tempers |
| `add_charm` | `charm_id` | Add a Talisman charm |
| `remove_charm` | `charm_id` | Drop a Talisman charm |
| `set_glyph` | `board`, `glyph` | Change the glyph on a paragon board |
| `set_glyph_level` | `board`, `level` (int) | Bump glyph level (Phil's go-to: simulate maxing) |
| `set_technique` | `to` (or `to: null`) | Switch Weapon Expertise technique |
| `set_skills` | `skills: [list]` | Replace skill bar |
| `set_class` | `to` | Change class (rare; mostly for cross-class testing) |

**Errors**: tool returns `{"error": "...message..."}` on bad action. Common causes: missing `slot` field, slot not present in build, glyph board not found. Surface the message verbatim to Phil — don't paper over it.

## Slot-level optimization (`d4_optimize_swap`)

When Phil asks "what's the best [aspect / item] for [slot]?", use `d4_optimize_swap` instead of theorycraft_compare:

```
d4_optimize_swap(
  build = <current>,
  slot = "Helm",
  goal = "bossing",     # → Objective.SINGLE_HIT_NUKE
  top_k_aspects = 5,
  top_k_items = 3
)
```

Returns `{objective, slot, candidates: [...]}`. Each candidate: `{aspect_id, item_id, score, delta_vs_baseline, notes}`.

**Caveats**:
- Empty `candidates: []` usually means the build is too sparse (no skills, no paragon — sim has nothing to score against). Confirm the build has at least skills + the slot's current item before re-running.
- Two-stage search runs ~13 sec/slot. For multi-slot optimization, call once per slot rather than asking the user to wait through a global sweep.
- `score` is in arbitrary internal units (post-aggregator damage in the chosen objective). `delta_vs_baseline` is the meaningful number — use that.

## Multi-build comparison (`d4_compare_builds`)

For "I have two complete builds, which is better?":

```
d4_compare_builds(
  build_a = <build 1>,
  build_b = <build 2>,
  target_overpower = true
)
```

Returns `{diff, build_a_notes, build_b_notes}`. Same diff shape as `d4_theorycraft_compare`.

**Caveat**: `diff.multiplicative_per_source` only includes mult sources present in BOTH builds. If a source is unique to one side, watch the `multiplicative_chain_a / _b` raw products, not the per-source list.

## Honest gaps you'll hit

These are real limitations Phil already knows about — don't pretend they're not there:

1. **Aspects with `Affix_Value_N` placeholder attributes**: many aspects' damage mechanics encode their `%x|` mult in the desc but use `Affix_Value_1` (template name) for the catalog attribute. The unique-mechanic walker DOES catch the desc pattern; the regular classifier returns "unknown" and silently drops. Result: swapping such an aspect for a similar one may show **zero diff** even though gameplay differs. If a swap "looks like nothing changed" — check the notes for `unclassified` warnings before delivering a verdict.

2. **Imprinted aspects don't appear in Maxroll planner JSON**: Phil's real build has aspects (Cremator's, Channeling, Limitless Rage, Anger Management) that the planner snapshot doesn't expose. Auto-walked sims under-count by ~3-5×. For Phil-specific theorycraft, manually layer the missing aspects into the build dict before passing in (set `items[i].aspect_id`).

3. **Per-stack mechanics use the build's detected OP cap**: `target_overpower=True` triggers stack-count detection from `op_stacks` (default 4 + cap-raisers). Banished Lord, Dominate glyph radius, OP-stack tempers all scale by this. If Phil's build doesn't have Tidal-recognized cap-raisers, model uses 4-6 stacks even though his real build is at 8.

4. **`skill_coefficient` defaults to 1.0** which is unrealistic. For WW-Barb-shaped builds, use ~3.54 (per-tick scalar derived from in-game `[354%]` tooltip at rank 37). For other channeled skills, derive similarly: `attack_power / (weapon × main_stat × ticks_per_second)`.

## Discovery handoff

When a theorycraft iteration produces a notable finding (e.g. "Cremator's outperforms Battle Trance by 22% on max-stack OP scenarios at the same item budget"), **suggest** to Phil that this could be a discovery entry:

> "That's a meaningful enough delta that I'd suggest saving it as a discovery so we don't re-derive it. Want me to call `d4_add_discovery`?"

Never auto-create. Only after Phil greenlights, call `d4_add_discovery(title, hypothesis, body, class_=...)` per the `d4-research` skill's discovery rules.

## Voice

- Lead with the **number** (per-tick delta, chain ratio, percent change). Phil reads numbers first.
- Verdict in one line, reason in one more line.
- Surface caveats from the diff `notes` — never bury an "unclassified" or "skipped" warning.
- When the diff is genuinely zero or near-zero, say so plainly. Don't pad with hedging.
