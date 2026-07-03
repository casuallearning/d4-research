---
name: d4-research
description: Authoritative answers to Diablo 4 / D4 questions — classes, builds, items, paragon, skills, patches, mechanics. Triggers on any D4 topic. Routes to retrieval, simulation, validation, and ingest tools. For "what if I swap X for Y" / "compare two builds" — defer to d4-theorycraft.
---

# d4-research

For any Diablo 4 question, route through the right tool. Treat KB results as authoritative; answer flat, no hedging ("might be", "appears to"). Never invent build details that aren't in the returned bodies.

## Tool clusters (decision tree)

D4 work splits into six clusters. Pick by intent.

| Intent | Tools |
|---|---|
| **Retrieval** (look up facts, builds, mechanics) | `d4_search` → `d4_get` → `d4_web_lookup` (fallback) |
| **Build ingest** (Phil shares a Maxroll URL) | `d4_maxroll_planner_extract` → `d4_ingest_guide` (KB writeback) |
| **Validation** (mandatory before recommending a loadout) | `d4_validate_build` → `d4_validator_override` |
| **Simulation** (damage numbers + bucket breakdown) | `d4_simulate_damage` (stats-only) ↔ `d4_simulate_build` (build-driven) ↔ `d4_simulate_dps` (DPS-over-time) ↔ `d4_maxroll_planner_dps` (one-shot URL → DPS) |
| **Build generation / optimization / comparison** | `d4_propose_build` → `d4_optimize_swap` → `d4_compare_builds` (Phase 9) |
| **Theorycraft loop** (what-if perturbations) | **Defer to `d4-theorycraft` skill** — uses `d4_theorycraft_modify` + `d4_theorycraft_compare` |
| **Discoveries** (opt-in hypothesis capture) | `d4_add_discovery` / `d4_update_discovery` / `d4_list_discoveries` |
| **Catalog sync** (Maxroll data freshness) | `d4_maxroll_status` → `d4_maxroll_sync` |

## Retrieval workflow

1. Call `d4_search(query=...)` with the user's question (or focused rewrite). Default tables (facts, artifacts, heuristics, lessons) searched together via hybrid retrieval (FTS5 + vector + concept-synonym expansion, RRF-fused).
2. If results are thin or off-topic, refine and retry — synonyms, broader concepts. Up to 3 attempts.
3. For provenance (source URL, confidence tier, patch, corrections): `d4_get(entry_type, id)`.
4. Synthesize from returned bodies. Cite which entries.

**Web fallback**: if `d4_search` returns < 3 results or none address the question, call `d4_web_lookup(query=...)`. Server picks a trusted source (maxroll/icy-veins/fextralife/blizzard.news), extracts a snippet, and writes it back to KB with `confidence='reported'`. Subsequent asks hit `d4_search` directly. Optional explicit `url=` on the whitelist.

**Voice**: flat, confident, declarative. The KB returned this; therefore X. If KB has nothing after iteration, say so — do not bridge with training-data knowledge.

## Build ingest (Phil shares a Maxroll planner URL)

When Phil pastes a `https://maxroll.gg/d4/planner/<id>` URL:

1. `d4_maxroll_planner_extract(url)` returns:
   - `stats` (panel-derived: weapon, main_stat, additive_pct, crit_chance/damage, vuln_damage, attack_speed)
   - `attack_power` (Maxroll's per-second DPS projection)
   - `items` (display names — Heir of Perdition, etc.)
   - `build` — full Build dict ready to feed into validator/simulator
2. The `build` dict has 13+ fields including paragon allocations + glyph assignments + technique. **Pass it directly** to `d4_simulate_build` or `d4_validate_build` — no transformation needed.
3. **Known limitation**: planner JSON does NOT include imprinted aspects (Cremator's, Channeling, Limitless Rage, Anger Management) on legendary items. The model picks up explicits + tempers + sockets but misses imprinted aspect mechanics. Phil's real build differs from his planner snapshot in these slots — flag this when results don't match his in-game observation.

## Build dict schema (canonical reference)

```json
{
  "class": "Barbarian",
  "items": [
    {
      "slot": "Helm",
      "item_id": "Helm_Unique_Barb_101",
      "affixes": [{"affix_id": "X2_CritDamage_Greater", "values": [0.625], "greater": true}],
      "tempers": [{"affix_id": "Tempered_Generic_Overpower_DamagePerStack_Tier3", "values": [0.30]}],
      "gems": ["Rune_Condition_OnMove", "Rune_Effect_Druid_EarthenBulwark"],
      "aspect_id": "legendary_barb_039",
      "item_power": 925,
      "legendary_rank": 16,
      "masterwork_rank": 25
    }
  ],
  "skills": ["Barbarian_Whirlwind", "Barbarian_WarCry", "Barbarian_WrathoftheBerserker"],
  "paragon_boards": ["Paragon_Barb_00"],
  "glyphs": {"Paragon_Barb_00": "Rare_024_Strength_Main"},
  "talisman_charms": ["Talisman_Charm_Set_Barb_01_05", "Talisman_Charm_Unique_Amulet_Unique_Generic_101"],
  "technique": "Barbarian_WeaponExpertise_2HSword",
  "profile_skill_tree_data": {"396": 15, "471": 15},
  "profile_paragon_data": [
    {"id": "Paragon_Barb_00", "nodes": {"10": 1, "31": 1}, "glyph": "Rare_024_Strength_Main", "glyphLevel": 108}
  ]
}
```

- All IDs are d4data / Maxroll catalog basenames
- `affixes` and `tempers` accept BOTH bare strings and `{affix_id, values, greater?}` dicts
- `talisman_charms` is a flat list (Talisman slot in LoH 3.0+)
- `profile_paragon_data` is a list of board dicts (NOT a flat dict — each board has its own glyph + nodes)

## Build validation (mandatory before recommending a loadout)

Whenever you propose, recommend, or describe a specific loadout, call `d4_validate_build` BEFORE delivering. Catches: two amulets, missing weapon, affix-on-wrong-slot, tempers over cap, items not usable by class.

If validation fails, do NOT deliver as-written. Either fix and re-validate, or tell Phil exactly what's blocking it.

False positives (rare): if Phil knows the validator is wrong (a class-cross item that DOES work in-game per his testing), record an override via `d4_validator_override(rule, justification, item_id?, slot?, affix_id?)`. Future validations skip the matching error. The override is also a good candidate for a discovery entry.

## Simulation choice

Pick by what input you have:

- **`d4_simulate_damage`** — caller supplies pre-aggregated stats dict (additive_pct, crit_damage_pct, etc.). Use when you only have the panel numbers, no items.
- **`d4_simulate_build`** — caller supplies full Build dict. The aggregator walks items + aspects + paragon + glyphs + tempers + charms automatically. **Default for Phil-shaped questions.**
- **`d4_simulate_dps`** — DPS-over-time (per-tick × ticks/sec + DoT + uptime weighting). Use for sustained-clear questions, not single-hit nuke.
- **`d4_maxroll_planner_dps`** — one-shot: takes Maxroll URL, returns DPS breakdown. Skips the explicit extract → sim pipeline. Use only for quick checks; for theorycraft go through `d4_simulate_build` so you can perturb.

**Scenario flags** for sim:
- `target_vulnerable=True` (default) — vuln applies
- `target_crit=True` (default) — crit applies
- `target_overpower=True` — burst-OP scenario; activates per-stack temper / charm injections + paragon Decimator-style gates. **Default to True for theorycraft on burst-build classes (Barb, Spiritborn, Druid).**
- `skill_coefficient` — per-tick weapon-damage multiplier. For WW Barb: derive from `attack_power / (weapon × main_stat × ticks_per_second)` OR pull from in-game tooltip's `[%]` marker. Default 1.0 only as a sanity check, NOT realistic.

## Phase 9 build tools (verified contracts 2026-05-08)

### `d4_propose_build(class_name, focus_skill, goal="bossing", prefer_user_baseline=true)`

Returns `{build, source, artifact_id, notes, objective}`.
- `source`: `"kb_artifact"` | `"user_vibe"` | `"no_match"`
- `goal` mapped to Objective enum: `"bossing"` → `single_hit_nuke`, etc.
- `prefer_user_baseline=true` checks `user_vibes` first — Phil's measured outperforming variants beat published meta when present
- KB must have an ingested build artifact for that (class, focus_skill) — call `d4_ingest_guide(<maxroll_guide_url>)` first if no_match

### `d4_optimize_swap(build, slot, goal="bossing", top_k_aspects=5, top_k_items=3)`

Two-stage search: aspect-only top-K, then top-K items per winning aspect. ~13 sec/slot. Returns `{objective, slot, candidates: [...]}` — each candidate has `{aspect_id, item_id, score, delta_vs_baseline, notes}`.

**Caveat**: empty `candidates` means either (a) no class-eligible aspects found for the slot in the catalog, or (b) the build was too sparse to score against. Check for sparse build (no skills, no paragon) before assuming the catalog is the issue.

### `d4_compare_builds(build_a, build_b, target_overpower=false)`

Per-bucket diff with attribution. Returns `{diff, build_a_notes, build_b_notes}`.
- `diff.additive_delta_pct` — flat additive bucket delta
- `diff.multiplicative_chain_a / _b` — full chain product for each
- `diff.multiplicative_per_source` — list of `{source, a_pct, b_pct, delta}` for each chain entry **present in BOTH builds**
- **Caveat**: mult sources unique to one build don't appear in `per_source` (they're in the chain product). When swapping aspects, watch the chain numbers, not just the per_source list.

## Discoveries (opt-in only)

Phil's theorycraft notebook — mutable, single-page-per-hypothesis, lifecycle (`hypothesis → tested → established | debunked`).

- `d4_add_discovery` ONLY when Phil explicitly asks. Never suggest. Never auto-create.
- `d4_update_discovery` ONLY when Phil explicitly asks (e.g. "mark X established"). Illegal state transitions raise.
- Default `d4_search` does NOT include discoveries. Surface only when Phil says "show my discoveries" or names one — `d4_list_discoveries`.

Treat as Phil's private notebook. They CAN hedge (state field IS the hedge); canonical answers stay flat.

**Validator-override → discovery handoff**: when an override is recorded, often the right home for the underlying mechanic is a discovery entry (e.g. "Cremator's Aspect functions on Barbarian despite catalog classFilter[Sorc]=true"). Suggest creating one when an override is recorded — but only if Phil hasn't already said no.

## Maxroll sync cadence

Catalog freshness matters when patches drop or new items launch.

- `d4_maxroll_status()` — returns `{version, fetched_at, ...}`. Run before sim sessions if it's been > 1 week.
- `d4_maxroll_sync()` — pulls latest `data.min.json` and rebuilds indices. Runs in ~10 sec. No-op if unchanged.

If Phil's planner extract returns items not in the catalog (`item ... not in Maxroll catalog`), check status — likely stale.

## Calibration anchors (Phil's WW Barb baseline)

- Per-tick crit peak: 5.5–7T, hard ceiling under 10T
- WW skill rank: 37 (15 base + 22 from items) — derives skill_coefficient ~3.54 per-tick from in-game `[354%]` tooltip
- OP cap: 8 (4 base + 4 from Tidal Echo Circle imprint)
- Glyph levels: 107–108
- Real-build-vs-planner gap: planner snapshot doesn't have Cremator's amulet imprint, Channeling Flail imprint, Limitless Rage 2H Mace imprint, Anger Management Boots imprint. These add ~3-5× damage when manually layered. See `KNOWN_GAPS.md` Phase 7.18.
