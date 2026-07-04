"""Test data provisioning + the local-only skip census.

Two data sources gate the suite: the Maxroll catalog dump (data/maxroll/) and
the d4data clone (vendor/d4data/). Both are gitignored and regenerable, so CI
ships a committed FIXTURE SUBSET (tests/fixtures/, built by
scripts/make_ci_fixtures.py) that the loaders resolve via
kb.sync_maxroll._resolve_data_path / kb.graph.d4data._resolve_d4data_root.

The fixture lets tests that pin SPECIFIC entries execute in CI. What a subset
CANNOT provide — corpus-wide counts (census), a fully-populated effect graph
(build_effect_graph glob-iterates the whole tree), and git history
(reprice / structural-diff) — stays local-only.

Those local-only tests are enumerated in the registry below. When a fixture is
active they are skipped (they would otherwise fail against the subset); with the
real full data present they run normally. `pytest_terminal_summary` prints a loud
banner tallying that skipped surface so the blind spot never goes quiet in CI
logs — the silent-skip / silent-hard-fail failure mode behind PRs #74 and #83.

MAINTENANCE: a NEW test that needs the full corpus/catalog will FAIL in CI (red,
not silently skipped) until it is either made fixturable (add its pinned files to
scripts/make_ci_fixtures.py) or registered here as local-only. That loud failure
is intentional — it forces a conscious classification instead of a silent skip.
"""

from __future__ import annotations

import pytest

from kb.graph.d4data import is_fixture_subset
from kb.sync_maxroll import DATA_PATH, catalog_is_subset

# Modules that load the catalog at import/fixture time — if NO catalog resolves
# at all (neither real dump nor fixture), the import raises before any per-test
# guard runs, so skip them at collection. With a subset fixture present they
# import fine and the registry below handles the census cases.
_NEEDS_CATALOG = {
    "test_aggregate",
    "test_builds_loader",
    "test_catalog_db",
    "test_dps",
    "test_smoke_end_to_end",
}

# --- Local-only registry: tests that need the FULL corpus / catalog / git ---
# Derived empirically (run the suite against the fixture; everything that fails
# needs data the subset lacks). Keyed as "<module>.py" (whole module) or
# "<module>.py::<func>" (specific function, params stripped).

# Whole modules whose every test needs the full data.
_FULL_D4DATA_MODULES = {
    "test_graph_builds.py",       # renders full-corpus build docs (byte-exact)
    "test_graph_paragon.py",      # census over the 4 Paragon* dirs
    "test_graph_setbonus.py",     # SetItemBonus group 109 via git history
}
_FULL_CATALOG_MODULES = {
    "test_graph_descshapes.py",   # exact scanner census over the whole catalog
}

# Specific functions inside otherwise-fixturable modules. Everything NOT listed
# runs against the fixture in CI.
#
# DE-REGISTERED in pipeline loop2 #10 (now run in CI against the whole-graph
# decompose surface shipped in the fixture — see scripts/make_ci_fixtures.py's
# wholegraph_* block): the two Barb specs' full build_effect_graph/
# decompose_build path. The tests that STAY here need coverage a curated subset
# still cannot give: the optimizer scans (test_graph_chassis gate/resolve, the
# score_nuclei-neighbourhood magnitude tests) score across the whole candidate
# universe; test_meta_build_validation iterates all 8 classes; the banished-era
# anchor is a calibration-code question (see the test's docstring), not a data
# gap. test_scoped_fold_does_not_move_pinned_anchors keeps its banished-era
# parametrization local-only, so it stays registered whole-function.
_FULL_D4DATA_FUNCS = {
    "test_build_profile.py::test_run_path_mult_folds_to_separate_product_not_build_estimate",
    "test_build_profile.py::test_scoped_fold_does_not_move_pinned_anchors",
    # the cleartime producer's Banished fixture reads the charm's passive-power
    # file to derive the EngineProfile — the same full-corpus need that keeps
    # test_graph_engine's banished_profile local-only (the subset omits the
    # charm's passive power, so banished_shape_profile returns None there).
    "test_cleartime_producer.py::test_fixture_banished_overpower_named_engine",
    "test_graph_affixes.py::test_barb_pass_coverage",
    "test_graph_affixes.py::test_barb_pass_includes_generic_excludes_other_class",
    "test_graph_affixes.py::test_class_index_order",
    "test_graph_affixes.py::test_class_index_order_via_attribute_names",
    "test_graph_assemble.py::test_banished_lord_loop_closes",
    "test_graph_assemble.py::test_case_and_flat_value_refs_resolve",
    "test_graph_assemble.py::test_glyph_affix_buckets_on_demand",
    "test_graph_assemble.py::test_glyph_and_talisman_layers_present",
    "test_graph_assemble.py::test_graph_scale_and_edge_accounting",
    "test_graph_assemble.py::test_overpower_neighborhood_is_reachable",
    "test_graph_assemble.py::test_power_cross_references",
    "test_graph_buckets.py::test_barb_pass_census_no_silent_caps",
    "test_graph_candidates.py::test_all_eight_committed_docs_match_renderer",
    "test_graph_candidates.py::test_checklist_present_with_engine_question",
    "test_graph_candidates.py::test_committed_doc_matches_renderer",
    "test_graph_candidates.py::test_doc_structure_and_provenance",
    "test_graph_candidates.py::test_source_truncated_formulas_labeled",
    "test_graph_chassis.py::test_engine_integration_shows_the_cliff",
    "test_graph_chassis.py::test_gate_optimizer_rediscovers_phils_loadout",
    "test_graph_chassis.py::test_item_class_gate_resolution",
    "test_graph_chassis.py::test_resolve_chassis_scores_post_data_attributes",
    "test_graph_chassis.py::test_unvalidated_components_excluded_not_scored",
    "test_graph_decompose.py::test_banished_era_spec_still_anchors_the_calibration",
    # PR #12b escaped-x worn consumer: each drives decompose_build on a NON-Barb
    # spec (full class graph) and/or asserts value_source provenance from the
    # d4data static files — neither in the curated subset. The value-resolver unit
    # test (test_escaped_worn_value_provenance) is pure and stays CI-runnable.
    "test_graph_decompose.py::test_worn_escaped_x_seals_and_charm_mirror_fold",
    "test_graph_decompose.py::test_worn_escaped_x_scoped_and_per_unit_listed",
    "test_graph_decompose.py::test_cathan_capstone_via_set_tier_at_5pc_not_4pc",
    "test_graph_decompose.py::test_escaped_x_deduped_against_bracket_path",
    "test_graph_engine.py::test_banished_profile_is_primary_sourced",
    "test_graph_engine.py::test_sustain_curve_shows_the_cliff",
    "test_graph_magnitude.py::test_charm_semantics_earned_per_charm",
    "test_graph_magnitude.py::test_derived_stacks_from_selected_cap_raisers",
    "test_graph_magnitude.py::test_gladiator_is_not_a_spend_engine",
    "test_graph_magnitude.py::test_hard_gate_graph_package_within_one_oom_of_calibrated",
    "test_graph_magnitude.py::test_source_repair_is_tagged",
    "test_graph_magnitude.py::test_unknown_bucket_and_own_factor_payoffs_rejected",
    "test_graph_powers.py::test_barb_power_pass_coverage",
    "test_graph_powers.py::test_payload_buff_refs_join_on_dw_id",
    "test_graph_scorer.py::test_discovery_gate_resolve_emerges_unseeded",
    "test_graph_scorer.py::test_no_silent_caps_reporting",
    "test_graph_scorer.py::test_resolve_visible_cross_class",
    "test_graph_scorer.py::test_wiring_gate_op_nucleus_on_barb",
    # PASS 2.8 escaped-x scope arm (pipeline loop2 #12c): both need the whole
    # Barb/Necro graph + full catalog for scan_escaped_x_mults to see the scoped
    # named-[x] population (S05_BSK Earthquake, the per-unit Bone mult + its mirror).
    "test_graph_scorer.py::test_escaped_scope_arm_prices_and_dedups_on_barb",
    "test_graph_scorer.py::test_escaped_scope_per_unit_and_charm_listed_not_priced",
    # PASS 2.9 set-tier gate + the stack-pair ceiling (pipeline loop2 #17): both
    # need the whole Paladin/Warlock graph (the scoped set-tier capstone + the
    # per-stack scope payoffs whose affix pairs the subset omits). The pure helper
    # tests (_set_tier_payoff / _pair_ceiling_corroborated routing) stay CI-runnable.
    "test_graph_scorer.py::test_set_tier_gate_pin_on_paladin",
    "test_graph_scorer.py::test_stack_pair_ceiling_and_regression",
    "test_graph_slots.py::test_defensive_group_disjoint_from_offensive",
    "test_graph_slots.py::test_op_temper_budget_reproduces_phils_eight",
    "test_graph_slots.py::test_pair_allocation_respects_shared_labels",
    "test_graph_slots.py::test_per_class_budgets_differ",
    "test_graph_slots.py::test_weapon_singular_manuals_derive",
    "test_graph_stackpair.py::test_hardened_index_count_and_single_cap_invariant",
    "test_graph_stackpair.py::test_ratio_caps_rejected_by_detection",
    "test_graph_talisman.py::test_notlogic_and_wrapper_subtrees_survive",
    "test_graph_talisman.py::test_opaque_leaves_are_kept_not_dropped",
    "test_graph_talisman.py::test_seal_affixes_all_thresholded",
    "test_graph_talisman.py::test_sescheron_tiers_primary_sourced",
    "test_graph_talisman.py::test_set_condition_decodes",
    "test_graph_talisman.py::test_tier_identity_coverage",
    "test_graph_tempers.py::test_cross_source_census_is_clean",
    "test_graph_tempers.py::test_load_bearing_verdicts_under_primary_source",
    "test_graph_tempers.py::test_newly_hard_gates_name_token_cross_check",
    "test_graph_tempers.py::test_primary_gates_cover_the_manual_universe",
    "test_graph_tempers.py::test_primary_source_wins_over_maxroll",
    "test_meta_build_validation.py::test_aggregate_blindness_baseline",
    "test_meta_build_validation.py::test_carry_status_baseline_locked",
    "test_meta_build_validation.py::test_resolved_carry_snos_are_real_not_hallucinated",
    "test_meta_build_validation.py::test_verdict_matches_recomputed",
    "test_scope_resolve.py::test_class_gate_is_symmetric",
    "test_scope_resolve.py::test_group_a_exact",
    "test_scope_resolve.py::test_plural_singular_and_possessive_naming",
    "test_scope_resolve.py::test_warlock_demonform_rename_resolves_via_tag",
}
_FULL_CATALOG_FUNCS = {
    "test_catalog_db.py::test_populate_catalog_tables_returns_summary",
    "test_chain_extractor.py::test_multi_mult_chains_present_but_bounded",
    "test_chain_extractor.py::test_supersede_pair_is_reachable_with_higher_value",
    "test_descshapes_escaped_x.py::test_cathan_capstone_pin",
    "test_descshapes_escaped_x.py::test_source_class_and_gate_by_universe",
    "test_descshapes_escaped_x.py::test_value_source_static_index_provenance",
    # PASS 2.8 escaped-x scope arm: the population census (scan over the whole
    # catalog) — the subset ships only the 2 Barb specs' affixes, not 14 scoped.
    "test_graph_scorer.py::test_escaped_scope_population_pin",
    "test_graph_defense.py::test_converter_scan_finds_the_family",
    "test_planner_name_collision.py::test_cross_class_all_false_drop_stays_silent",
    "test_planner_name_collision.py::test_dom_scraped_stats_resolve_class_aware_through_to_build_dict",
    "test_planner_name_collision.py::test_duelists_on_paladin_resolves_to_barb_aspect_not_spiritborn",
    "test_planner_name_collision.py::test_duelists_on_spiritborn_picks_the_spiritborn_aspect",
    "test_planner_name_collision.py::test_earthstrikers_all_false_drop_flags_ambiguous_never_silent",
    "test_planner_name_collision.py::test_genuine_ambiguity_emits_warning_and_never_silently_picks",
    "test_planner_name_collision.py::test_heir_of_perdition_helm_slot_beats_charm_collision",
    "test_planner_name_collision.py::test_pinned_unique_items_resolve_unchanged",
    "test_planner_name_collision.py::test_to_build_dict_resolves_duelists_via_explicit_class",
    "test_planner_name_collision.py::test_to_build_dict_surfaces_warning_on_ambiguity",
    "test_planner_name_collision.py::test_to_build_dict_uses_planner_class_when_no_arg",
    "test_planner_name_collision.py::test_unknown_class_leaves_collision_ambiguous_never_silent",
    "test_planner_name_collision.py::test_version_sibling_pair_resolves_silently",
    "test_sim.py::test_classifier_coverage_against_real_attributes",
}

_SKIP_FULL_D4DATA = pytest.mark.skip(
    reason="requires full d4data corpus (local-only; fixture subset active)"
)
_SKIP_FULL_CATALOG = pytest.mark.skip(
    reason="requires full maxroll catalog (local-only; fixture subset active)"
)


def _item_keys(item) -> tuple[str, str]:
    """(module_filename, 'module.py::func') for an item, params stripped."""
    parts = item.nodeid.split("::")
    modfile = parts[0].rsplit("/", 1)[-1]
    func = getattr(item, "originalname", None)
    if not func:
        func = parts[1].split("[", 1)[0] if len(parts) > 1 else ""
    return modfile, f"{modfile}::{func}"


def pytest_collection_modifyitems(config, items):
    # 1. No catalog at all (neither real dump nor fixture) → skip the modules
    #    that eagerly load it, before their import raises.
    if not DATA_PATH.exists():
        skip = pytest.mark.skip(reason="Maxroll catalog not synced (data/maxroll/)")
        for item in items:
            if item.module.__name__.rsplit(".", 1)[-1] in _NEEDS_CATALOG:
                item.add_marker(skip)

    # 2. A fixture subset is active → skip the local-only tests it can't satisfy.
    if not (is_fixture_subset() or catalog_is_subset()):
        return
    for item in items:
        modfile, key = _item_keys(item)
        if modfile in _FULL_D4DATA_MODULES or key in _FULL_D4DATA_FUNCS:
            item.add_marker(_SKIP_FULL_D4DATA)
        elif modfile in _FULL_CATALOG_MODULES or key in _FULL_CATALOG_FUNCS:
            item.add_marker(_SKIP_FULL_CATALOG)


# Skip-reason substrings → the bucket label shown in the terminal banner.
_LOCAL_ONLY_BUCKETS = {
    "full d4data": "full d4data corpus (census / effect-graph / git history)",
    "full maxroll catalog": "full maxroll catalog (census)",
    "vendor/d4data": "d4data git history / absent (local-only)",
    "Maxroll catalog not synced": "maxroll catalog absent (no fixture resolved)",
}


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Loud census of tests skipped because they need full local-only data."""
    skipped = terminalreporter.stats.get("skipped", [])
    tally: dict[str, int] = {}
    other = 0
    for report in skipped:
        reason = ""
        longrepr = getattr(report, "longrepr", None)
        if isinstance(longrepr, tuple) and len(longrepr) == 3:
            reason = str(longrepr[2])
        for needle, label in _LOCAL_ONLY_BUCKETS.items():
            if needle in reason:
                tally[label] = tally.get(label, 0) + 1
                break
        else:
            other += 1
    local_only = sum(tally.values())
    if not local_only:
        return
    write = terminalreporter.write_line
    write("")
    write("=" * 66)
    write(f"LOCAL-ONLY DATA COVERAGE — {local_only} tests skipped in this run")
    write("These need full data not shipped to CI (see tests/fixtures/README.md):")
    for label, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        write(f"  {n:>4}  {label}")
    if other:
        write(f"  ({other} further skips for other reasons — live-only, etc.)")
    write("=" * 66)
