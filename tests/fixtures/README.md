# CI test fixtures — curated data subset

CI has neither `vendor/d4data/` (~400 MB datamined game files) nor
`data/maxroll/data.min.json` (~12 MB scraped catalog); both are gitignored and
regenerable. Before this, every data-gated test silently skipped in CI — a blind
spot that shipped two bugs:

- **PR #74** — the reprice absent-payload sentinel's default `repr()` leaked a
  per-process memory address into committed reports (broke byte-exact
  reproducibility). The reprice suite that would have caught it skips in CI.
- **PR #83** — new catalog tests *hard-failed* CI (no `data.min.json`) instead
  of skipping, turning the build red.

This directory holds a **minimal, curated snapshot** of exactly the files and
catalog entries the tests that pin *specific* targets touch, so those tests
**execute** in CI instead of skipping.

## Layout

| Path | What | Source |
|---|---|---|
| `d4data_subset/` | pruned mirror of `vendor/d4data` — named `.aff.json`/`.pow.json`, the whole `Paragon_*_Legendary_*` set, four `GameBalance/*.gam.json` tables, `attributes.json`, `GBID.json` | DiabloTools/d4data clone |
| `d4data_subset/` **whole-graph surface** | the files `build_effect_graph`/`decompose_build` read for the two committed Barb specs: spec-referenced `Affix`/`Power` files + their `snoPassivePower` grants, the Sescheron `Talisman_SetPower_Barb01_*` tiers, the imprint-doubling `Aspect/*.asp.json` codex targeting those affixes, `SetItemBonus/*.set.json` (group 109, materialised from git — sparse-excluded from the working tree), and pruned `CoreTOC.dat.json` (sno groups 29/73/104/109) + `incomingSnoReferences.json` (shipped files' snos) | DiabloTools/d4data clone + git |
| `maxroll_subset/data.min.json` | catalog slice — structural tables kept whole; `items`/`affixes`/`skills`/`oldAffixes` pruned to entries referenced by build specs + a named allowlist | Maxroll `data.min.json` |
| `d4data_banished_era/` | **immutable** pre-3.1.0 snapshot (DiabloTools/d4data @ `8dac42148f` = 3.0.4.72271) — the same whole-graph decompose surface, but frozen at the era the Banished-era spec was calibrated against (Heir formula 80, Overpower_Power stack cap 20, Tidal `2+(rank-1)`). The restored calibration test switches to it via the data-root seam. A frozen git ref, so it has **no** staleness guard. | DiabloTools/d4data git |
| `d4data_subset/.d4data_fixture_subset` | marker so `kb.graph.d4data.is_fixture_subset()` can tell the subset from a real clone | — |
| `maxroll_subset/.maxroll_fixture_subset` | marker for `kb.sync_maxroll.catalog_is_subset()` | — |

## How the loaders find it

`kb.graph.d4data._resolve_d4data_root()` and `kb.sync_maxroll._resolve_data_path()`
resolve in order: **`D4_DATA_ROOT` / `D4_MAXROLL_DATA` env var → real local data →
this fixture → (absent)**. CI sets the env vars explicitly (see `ci.yml`); locally
the real data wins, so the full suite still runs against real data.

The resolved root is also **runtime-overridable** via
`kb.graph.d4data.use_d4data_root(path)` / `set_d4data_root` (the injectable
data-root seam). All the module path constants are lazy proxies, so an override
reaches every downstream loader and its parse caches are dropped on the switch —
which is what lets `build_effect_graph`/`decompose_build` be pointed at a curated
fixture at all.

## What is NOT here (stays local-only)

A curated subset cannot provide:

- **Census** — assertions over corpus-wide counts (`parsed > 2000`,
  `items > 1000`, scanner totals). Fixturing a *count* means shipping the corpus.
- **Whole-graph optimizer / multi-class** — `score_nuclei` neighbourhood scans
  (chassis gate/resolve, the magnitude package tests) rank across the whole
  candidate universe, and `test_meta_build_validation` iterates all 8 classes;
  both need the full corpus. (A *single build's* `decompose_build` only reads its
  loadout's files, so those tests DO run against the whole-graph surface above —
  pipeline loop2 #10.)
- **Git history** — the reprice / structural-diff diff two vendor commits.

These are enumerated in `tests/conftest.py` and, when a fixture is active, skipped
and tallied in the run's **LOCAL-ONLY DATA COVERAGE** banner. They run normally
against real local data.

## Regenerating

After a `git pull` in `vendor/d4data` or a `python -m kb.sync_maxroll`:

```
python scripts/make_ci_fixtures.py
```

If a test starts needing a file/entry not in the subset it will **fail loudly in
CI** (not silently skip) until it is either made fixturable (add its pinned
targets to `scripts/make_ci_fixtures.py`) or registered as local-only in
`tests/conftest.py`. That loud failure is intentional — it forces a conscious
classification instead of a silent skip.

## Staleness guard

Each marker file stamps the source it was generated from — the `vendor/d4data`
HEAD SHA and the Maxroll catalog `version` — for traceability. Enforcement is
content-based: `tests/test_ci_fixture_drift.py` (local-only, gated on
`have_full_d4data()`) regenerates the subset in-memory from the live data and
asserts the committed fixture matches. So the **first local / patch-day run after
a d4data pull or catalog re-sync fails loudly** until the fixture is regenerated —
CI can never go quietly green against stale data.

## Provenance & licensing

Both subsets are **small derived excerpts kept solely as CI test fixtures**, not
redistribution of the upstream datasets. The d4data files are datamined game data
(DiabloTools/d4data); the Maxroll catalog is personal-use scraped data — the slice
is pruned to the handful of entries the tests reference. Treat these as generated
artifacts: regenerate from source, don't hand-edit, don't treat as canonical.
