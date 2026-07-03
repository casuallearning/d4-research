"""d4-research MCP server (stdio).

Exposes search/get tools that Claude Code calls for D4 questions. Phase 1
ships d4_search + d4_get; Phase 2 adds d4_web_lookup; Phase 3 adds the
discovery tools.
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

from kb.build import Build
from kb.builder.diff import diff_buckets
from kb.builder.objective import Objective, parse_goal, score_build
from kb.builder.optimizer import optimize_swap
from kb.builder.proposer import propose_build
from kb.planners.maxroll import (
    PlannerExtractionError,
    _extract_async as extract_planner_stats_async,
)
from kb.scrape.maxroll_guide import ingest_guide
from kb.concepts import load_seed
from kb.sim.aggregate import aggregate
from kb.db import connect, DEFAULT_DB
from kb.discoveries import add_discovery, get_discovery, list_discoveries, update_discovery
from kb.query import TABLES, hybrid_search
from kb.sim.engine import simulate_dps_from_build, simulate_from_build, simulate_from_stats
from kb.sim.formula import Scenario
from kb.sync_maxroll import sync as sync_maxroll, status as maxroll_status
from kb.validate import (
    load_overrides_from_db as _load_validator_overrides,
    record_override as record_validator_override,
    validate as validate_build,
)
from kb.wiki import is_allowed, pick_source
from kb.writeback import write_web_finding

DB_PATH = os.environ.get("D4_KB_PATH", str(DEFAULT_DB))

server: Server = Server("d4-research")


def _conn():
    conn = connect(DB_PATH)
    # Idempotent — load_seed uses INSERT OR REPLACE.
    if conn.execute("SELECT count(*) AS c FROM concepts").fetchone()["c"] == 0:
        load_seed(conn)
    return conn


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="d4_search",
            description=(
                "Search the d4 knowledge base. Returns flat entries — no hedging in the payload. "
                "Call multiple times with refined queries if first results are thin."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Natural-language D4 question or topic."},
                    "tables": {
                        "type": "array",
                        "items": {"type": "string", "enum": list(TABLES.keys())},
                        "description": "Optional: restrict to specific tables (default: all).",
                    },
                    "limit": {"type": "integer", "default": 10, "minimum": 1, "maximum": 50},
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="d4_get",
            description="Fetch a single entry's full row including provenance (source, patch, confidence).",
            inputSchema={
                "type": "object",
                "properties": {
                    "entry_type": {"type": "string", "enum": ["fact", "artifact", "heuristic", "lesson"]},
                    "id": {"type": "integer"},
                },
                "required": ["entry_type", "id"],
            },
        ),
        Tool(
            name="d4_add_discovery",
            description=(
                "Create a new Phil-authored discovery page. ONLY call when Phil explicitly asks to "
                "create one — never suggest it proactively. Initial state is 'hypothesis'."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "hypothesis": {"type": "string", "description": "One-sentence claim to test."},
                    "body": {"type": "string", "description": "Full notes / reasoning / context."},
                    "class_": {"type": "string", "description": "Optional class tag (Barbarian, Sorcerer, etc.)."},
                    "related_facts": {"type": "array", "items": {"type": "integer"}},
                    "related_artifacts": {"type": "array", "items": {"type": "integer"}},
                },
                "required": ["title", "hypothesis", "body"],
            },
        ),
        Tool(
            name="d4_update_discovery",
            description=(
                "Update an existing discovery's body and/or state. State transitions: "
                "hypothesis → {tested, debunked}; tested → {established, debunked}; "
                "established/debunked are terminal. Illegal transitions raise an error."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "discovery_id": {"type": "integer"},
                    "body": {"type": "string"},
                    "state": {"type": "string", "enum": ["hypothesis", "tested", "established", "debunked"]},
                    "related_facts": {"type": "array", "items": {"type": "integer"}},
                    "related_artifacts": {"type": "array", "items": {"type": "integer"}},
                },
                "required": ["discovery_id"],
            },
        ),
        Tool(
            name="d4_list_discoveries",
            description="List Phil's discovery pages (filterable by class, state, or topic substring).",
            inputSchema={
                "type": "object",
                "properties": {
                    "class_": {"type": "string"},
                    "state": {"type": "string", "enum": ["hypothesis", "tested", "established", "debunked"]},
                    "topic": {"type": "string"},
                },
            },
        ),
        Tool(
            name="d4_validate_build",
            description=(
                "Validate a proposed D4 build against game rules sourced from vendor/d4data + hand-coded "
                "constants (slot counts, weapon configs, gem sockets, temper caps). Use BEFORE returning "
                "any specific build/loadout recommendation to the user. Returns {valid, errors[], warnings[]} "
                "with structured per-rule error messages. Strict mode (default) treats rule failures as errors; "
                "lenient mode demotes them to warnings."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {
                        "type": "object",
                        "description": (
                            "Build spec: {class: str, items: [{slot, item_id, affixes[], tempers[], gems[]}], "
                            "skills[], paragon_boards[], glyphs{board: glyph_id}}. item_id values are d4data "
                            "file basenames (e.g. 'Helm_Unique_Barb_101')."
                        ),
                    },
                    "strict": {"type": "boolean", "default": True},
                },
                "required": ["build"],
            },
        ),
        Tool(
            name="d4_maxroll_planner_extract",
            description=(
                "Headless-render a Maxroll D4 planner share URL and return the bucket-aggregated stats from "
                "the planner's Stats panel (Crit Damage %, Vulnerable Damage %, additive sum, base weapon "
                "damage, main stat, attack power, etc.). Output is the dict shape d4_simulate_damage consumes. "
                "Fails LOUD on Cloudflare challenge / DOM change / empty panel — never silently returns wrong "
                "numbers. Personal-use scraping; not for redistribution."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "https://maxroll.gg/d4/planner/<id> URL (share link).",
                    },
                },
                "required": ["url"],
            },
        ),
        Tool(
            name="d4_maxroll_planner_dps",
            description=(
                "One-shot: headless-render a Maxroll planner URL → extract stats → run simulate_from_stats → "
                "return DPS breakdown. Equivalent to calling d4_maxroll_planner_extract + d4_simulate_damage "
                "but in a single call. Scenario flags (target_vulnerable / target_overpower / target_crit / "
                "skill_coefficient / overpower_baseline) flow through to the simulator."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Maxroll planner share URL."},
                    "scenario": {
                        "type": "object",
                        "description": (
                            "Conditional flags: target_vulnerable (default true), target_overpower (default false), "
                            "target_crit (default true), skill_coefficient (default 1.0 — supply ~0.5 for WW tick, "
                            "~2.5 for HotA), overpower_baseline (default 1.5 — supply higher for boss-OP hits)."
                        ),
                    },
                },
                "required": ["url"],
            },
        ),
        Tool(
            name="d4_validator_override",
            description=(
                "Record a validator-was-wrong override. Future d4_validate_build calls demote matching errors "
                "to warnings (with the override justification included in the message). Use ONLY when Phil has "
                "confirmed the validator's rejection is a false positive — never as a way to silence rules "
                "preemptively. Match keys (item_id / slot / affix_id) narrow the override; omit a key to "
                "match any value for it."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "rule": {"type": "string", "description": "Validator rule name being overridden (e.g. 'item_class_match')."},
                    "justification": {"type": "string"},
                    "item_id": {"type": "string"},
                    "slot": {"type": "string"},
                    "affix_id": {"type": "string"},
                },
                "required": ["rule", "justification"],
            },
        ),
        Tool(
            name="d4_simulate_dps",
            description=(
                "DPS-over-time simulation: per-tick hit damage × ticks/sec (channeled) + DoT contribution "
                "(reads buffs[].dot.damage.scalar from Maxroll skills) + buff uptime weighting (sustained "
                "buffs auto-override to 100%). Per Phase 8 plan: tick rate derived from skill payload scalar, "
                "not a hand-coded breakpoint table."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {"type": "object", "description": "Same Build dict as d4_simulate_build."},
                    "scenario": {
                        "type": "object",
                        "description": "Same scenario shape as d4_simulate_build.",
                    },
                    "primary_skill_id": {
                        "type": "string",
                        "description": "Maxroll skill ID (e.g. 'Barbarian_Whirlwind') to use for tick rate + DoT.",
                    },
                    "buff_uptimes": {
                        "type": "object",
                        "description": "Dict of {buff_name: 0-1 uptime}. Sustained buffs (Berserking, WotB on Barb) auto-snap to 1.0.",
                    },
                    "fight_duration_s": {"type": "number", "default": 60.0},
                },
                "required": ["build"],
            },
        ),
        Tool(
            name="d4_simulate_build",
            description=(
                "Build-driven simulation: take a Build dict (class + items + aspects + paragon + glyphs), "
                "aggregate buckets via the formula evaluator + Maxroll catalog, then run the damage formula. "
                "When scenario.target_overpower=true, the OP-stack runtime mechanic auto-injects additive "
                "bonus (e.g. Bone Breaker + Tidal stacks). Returns total + per-bucket factor breakdown + notes "
                "listing any unclassified affixes / missing items / formula eval failures. Phase 7 acceptance "
                "is 'within 1 order of magnitude of in-game big-hit observation' (±25% lands in Phase 8)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {
                        "type": "object",
                        "description": (
                            "Build spec — see d4_validate_build for the full shape. Each item gains optional "
                            "item_power (default 925), legendary_rank (default 16), masterwork_rank (default 12), "
                            "aspect_id."
                        ),
                    },
                    "scenario": {
                        "type": "object",
                        "description": "Same scenario shape as d4_simulate_damage (target_vulnerable / target_overpower / target_crit / skill_coefficient / overpower_baseline).",
                    },
                },
                "required": ["build"],
            },
        ),
        Tool(
            name="d4_simulate_damage",
            description=(
                "Compute single-hit damage given pre-aggregated bucket totals (the way Maxroll's planner stats "
                "panel shows them: Crit Damage 428%, Vulnerable Damage 368%, etc.). Returns total + per-bucket "
                "factor breakdown so the user sees which bucket is doing the work. Caller supplies real numbers; "
                "this tool does NOT derive stats from gear (input pipeline is Phase 6.5)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "stats": {
                        "type": "object",
                        "description": (
                            "Pre-aggregated bucket totals. Keys: base_weapon_damage (int), main_stat_value (int), "
                            "additive_pct (float; sum of CSD + Vuln + OP + Damage-to-X + ...), "
                            "multiplicative_globals_pct (list of floats — each [x]% aspect/set bonus), "
                            "crit_chance_pct, crit_damage_pct, vulnerable_damage_pct, overpower_damage_pct, "
                            "attack_speed_bonus_pct."
                        ),
                    },
                    "scenario": {
                        "type": "object",
                        "description": (
                            "Conditional flags: target_vulnerable (bool, default true), target_overpower (bool, "
                            "default false), target_crit (bool, default true)."
                        ),
                    },
                },
                "required": ["stats"],
            },
        ),
        Tool(
            name="d4_maxroll_sync",
            description=(
                "Refresh the local Maxroll d4-tools data file (~11 MB JSON containing all items, affixes, skills, "
                "paragon, tempering recipes, attribute formulas — the calculator data). ETag-cached: cheap re-call. "
                "Returns {action: downloaded|not_modified, version, bytes, fetched_at}."
            ),
            inputSchema={
                "type": "object",
                "properties": {"force": {"type": "boolean", "default": False}},
            },
        ),
        Tool(
            name="d4_maxroll_status",
            description="Report the local Maxroll data file's last sync time, version, and size — no network call.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="d4_ingest_guide",
            description=(
                "Phase 10a: ingest a Maxroll build guide URL as one or more `artifacts.kind='build'` rows. "
                "The guide page typically embeds multiple planner-share URLs (Starter / Ancestral / Mythic / "
                "Speedfarm variants); each becomes its own artifact with the full extracted Build state. "
                "Returns counts + artifact_ids + any per-variant errors."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "Maxroll build-guide URL, e.g. https://maxroll.gg/d4/build-guides/whirlwind-barbarian-guide",
                    },
                    "patch_id": {"type": "string", "description": "Optional patch tag for provenance."},
                },
                "required": ["url"],
            },
        ),
        Tool(
            name="d4_propose_build",
            description=(
                "Phase 9. Retrieve the best matching build for (class, focus_skill, goal). "
                "Mode: exact_meta (queries artifacts.kind='build' from KB ingested via d4_ingest_guide). "
                "If prefer_user_baseline=True (default), checks user_vibes first for a measured outperforming variant."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "class_name": {"type": "string", "description": "Class name (Barbarian, Sorcerer, etc.)"},
                    "focus_skill": {"type": "string", "description": "Primary skill (Whirlwind, HotA, Divine Lance, etc.)"},
                    "goal": {"type": "string", "default": "bossing", "description": "Free-text goal — mapped to Objective enum internally."},
                    "prefer_user_baseline": {"type": "boolean", "default": True, "description": "If true, return user_vibes-tagged outperforming variant when one matches."},
                },
                "required": ["class_name", "focus_skill"],
            },
        ),
        Tool(
            name="d4_optimize_swap",
            description=(
                "Phase 9. Two-stage search for the best replacement for a given slot in a build. "
                "Returns ranked top-N (aspect_id, item_id) pairs with delta-DPS vs baseline."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {"type": "object", "description": "Build dict (matches kb.build.Build.to_dict shape)."},
                    "slot": {"type": "string", "description": "Slot to optimize (Helm, Chest, Ring, etc.)"},
                    "goal": {"type": "string", "default": "bossing", "description": "Goal → Objective."},
                    "top_k_aspects": {"type": "integer", "default": 5},
                    "top_k_items": {"type": "integer", "default": 3},
                },
                "required": ["build", "slot"],
            },
        ),
        Tool(
            name="d4_theorycraft_modify",
            description=(
                "Theorycraft tool: take a build dict + a list of structured modifications, return the "
                "modified build dict. Modifications are dicts with `action` + parameters. Supported "
                "actions: swap_aspect, remove_aspect, swap_item, set_temper, add_temper, remove_tempers, "
                "add_charm, remove_charm, set_glyph, set_glyph_level, set_technique, set_skills, set_class. "
                "Pure function — original build is not mutated. Pipe the result through d4_simulate_build "
                "or d4_compare_builds to see the damage delta."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {"type": "object", "description": "The build dict to start from (typically from d4_maxroll_planner_extract.build)."},
                    "modifications": {
                        "type": "array",
                        "description": "List of modification dicts; each has `action` plus action-specific fields. See tool description for action list.",
                        "items": {"type": "object"},
                    },
                },
                "required": ["build", "modifications"],
            },
        ),
        Tool(
            name="d4_theorycraft_compare",
            description=(
                "Theorycraft loop: take a build, apply modifications, and return the BEFORE vs AFTER "
                "comparison in one call. Internally calls modify_build then aggregates both and diffs. "
                "Returns: {before: bucket-aggregation, after: bucket-aggregation, diff: per-bucket deltas, "
                "modifications_applied: <count>}. Caller can specify target_overpower for the burst-vs-baseline "
                "scenario."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {"type": "object", "description": "Baseline build dict."},
                    "modifications": {"type": "array", "items": {"type": "object"}, "description": "List of modifications to apply."},
                    "target_overpower": {"type": "boolean", "default": True, "description": "Burst scenario flag (defaults true since theorycraft typically targets max-burst)."},
                },
                "required": ["build", "modifications"],
            },
        ),
        Tool(
            name="d4_compare_builds",
            description=(
                "Phase 9. Diff two builds' aggregated buckets, attributing multiplicative-chain "
                "differences to specific aspect/affix sources. Returns per-bucket deltas + per-source "
                "breakdown for the multiplicative chain."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build_a": {"type": "object", "description": "Baseline build dict."},
                    "build_b": {"type": "object", "description": "Comparison build dict."},
                    "target_overpower": {"type": "boolean", "default": False, "description": "If true, apply OP-stack injection in both aggregations."},
                },
                "required": ["build_a", "build_b"],
            },
        ),
        Tool(
            name="d4_web_lookup",
            description=(
                "Fetch a focused snippet from a trusted D4 source (maxroll, icy-veins, fextralife, blizzard) "
                "and write it back to the KB. Use when d4_search returns < 3 results or none feel relevant."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The question to look up."},
                    "url": {
                        "type": "string",
                        "description": (
                            "Optional explicit URL. Server-side whitelist enforced at runtime "
                            "(maxroll.gg, icy-veins.com, d4.wiki.fextralife.com, news.blizzard.com). "
                            "Off-list URLs return an error. If omitted, the server picks a host based on the query."
                        ),
                    },
                    "patch_id": {"type": "string", "description": "Optional patch tag for provenance."},
                },
                "required": ["query"],
            },
        ),
        Tool(
            name="d4_load_build_spec",
            description=(
                "Load a canonical build spec from kb/builds/specs/. Returns the full build dict "
                "(class, items, skills, paragon, glyphs, charms, seal, etc.) ready for "
                "d4_simulate_build / d4_optimize_swap / d4_theorycraft_compare. Use this to "
                "fetch Phil's curated builds (e.g. 'phil_ww_barb') instead of constructing "
                "build dicts from scratch."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Spec name without .json extension (e.g. 'phil_ww_barb')."},
                },
                "required": ["name"],
            },
        ),
        Tool(
            name="d4_list_build_specs",
            description="List available build spec names in kb/builds/specs/.",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="d4_catalog_query",
            description=(
                "Query the local D4 catalog (items, affixes, paragon nodes, glyphs, sets) via SQLite. "
                "Use to find candidates by class, type, damage tag, etc. — e.g. 'all Barb-eligible "
                "Legendary 1H swords' or 'all aspects with [%x] in their desc'. Returns a list of "
                "matching catalog rows. Pre-populates SQLite tables on first call."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "kind": {
                        "type": "string",
                        "enum": ["items", "affixes", "paragon_nodes", "glyphs", "item_sets"],
                        "description": "Catalog table to query."
                    },
                    "class_filter": {
                        "type": "string",
                        "description": "Optional class name to filter by (e.g. 'Barbarian', 'Sorcerer')."
                    },
                    "item_types": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional list of item.type values to filter by (Sword, Mace2H, Helm, etc.). Items only."
                    },
                    "magic_types": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "Optional magic_type filter: 0=Normal, 1=Magic, 2=Legendary, 3=Unique. Items only."
                    },
                    "desc_has_xmult": {
                        "type": "boolean",
                        "description": "If true, restrict to entries with [%x|] (multiplicative damage) in desc. Affixes only."
                    },
                    "limit": {"type": "integer", "default": 50, "minimum": 1, "maximum": 500},
                },
                "required": ["kind"],
            },
        ),
        Tool(
            name="d4_build_section_set",
            description=(
                "Update a section of a build dict in-memory. Use for theorycraft iterations: "
                "load a spec, modify a section (e.g. swap an item, change paragon glyphs), pass "
                "the result to d4_simulate_build. Does NOT write back to the spec file — that's "
                "reserved for canonical real-gear corrections done via the Edit tool. Returns the "
                "modified build dict."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "build": {"type": "object", "description": "Build dict to modify."},
                    "section": {
                        "type": "string",
                        "enum": ["items", "skills", "paragon_boards", "glyphs", "talisman_charms",
                                 "talisman_seal", "technique", "profile_paragon_data"],
                        "description": "Section to replace."
                    },
                    "value": {"description": "New value for the section (type matches section: list for items/skills/paragon_boards/charms/seal/paragon_data, dict for glyphs, string for technique)."},
                },
                "required": ["build", "section", "value"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    if name == "d4_search":
        return _do_search(arguments)
    if name == "d4_get":
        return _do_get(arguments)
    if name == "d4_propose_build":
        return _do_propose_build(arguments)
    if name == "d4_optimize_swap":
        return _do_optimize_swap(arguments)
    if name == "d4_compare_builds":
        return _do_compare_builds(arguments)
    if name == "d4_theorycraft_modify":
        return _do_theorycraft_modify(arguments)
    if name == "d4_theorycraft_compare":
        return _do_theorycraft_compare(arguments)
    if name == "d4_maxroll_planner_extract":
        return await _do_maxroll_planner_extract(arguments)
    if name == "d4_ingest_guide":
        return await _do_ingest_guide(arguments)
    if name == "d4_maxroll_planner_dps":
        return await _do_maxroll_planner_dps(arguments)
    if name == "d4_validator_override":
        return _do_validator_override(arguments)
    if name == "d4_simulate_dps":
        return _do_simulate_dps(arguments)
    if name == "d4_simulate_build":
        return _do_simulate_build(arguments)
    if name == "d4_simulate_damage":
        return _do_simulate_damage(arguments)
    if name == "d4_maxroll_sync":
        return _do_maxroll_sync(arguments)
    if name == "d4_maxroll_status":
        return _do_maxroll_status(arguments)
    if name == "d4_web_lookup":
        return await _do_web_lookup(arguments)
    if name == "d4_validate_build":
        return _do_validate_build(arguments)
    if name == "d4_add_discovery":
        return _do_add_discovery(arguments)
    if name == "d4_update_discovery":
        return _do_update_discovery(arguments)
    if name == "d4_list_discoveries":
        return _do_list_discoveries(arguments)
    if name == "d4_load_build_spec":
        return _do_load_build_spec(arguments)
    if name == "d4_list_build_specs":
        return _do_list_build_specs(arguments)
    if name == "d4_catalog_query":
        return _do_catalog_query(arguments)
    if name == "d4_build_section_set":
        return _do_build_section_set(arguments)
    return [TextContent(type="text", text=json.dumps({"error": f"unknown tool: {name}"}))]


def _do_load_build_spec(args: dict) -> list[TextContent]:
    from kb.builds.loader import load_spec
    name = args.get("name") or ""
    if not name:
        return [TextContent(type="text", text=json.dumps({"error": "missing 'name'"}))]
    try:
        build = load_spec(name)
    except FileNotFoundError as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]
    return [TextContent(type="text", text=json.dumps(build))]


def _do_list_build_specs(args: dict) -> list[TextContent]:
    from kb.builds.loader import list_specs
    return [TextContent(type="text", text=json.dumps({"specs": list_specs()}))]


def _do_catalog_query(args: dict) -> list[TextContent]:
    from kb import catalog_db
    from kb.db import connect, DEFAULT_DB
    kind = args.get("kind") or ""
    table_map = {
        "items": "catalog_items",
        "affixes": "catalog_affixes",
        "paragon_nodes": "catalog_paragon_nodes",
        "glyphs": "catalog_glyphs",
        "item_sets": "catalog_item_sets",
    }
    if kind not in table_map:
        return [TextContent(type="text", text=json.dumps({"error": f"unknown kind: {kind}"}))]

    conn = connect(DEFAULT_DB)
    catalog_db.populate_catalog_tables(conn)

    table = table_map[kind]
    where_clauses = []
    params = []
    class_filter = args.get("class_filter")
    if class_filter:
        try:
            col = catalog_db._class_filter_col(class_filter)
            where_clauses.append(f"{col} = 1")
        except ValueError as e:
            conn.close()
            return [TextContent(type="text", text=json.dumps({"error": str(e)}))]
    item_types = args.get("item_types") or []
    if item_types and kind == "items":
        placeholders = ",".join(["?"] * len(item_types))
        where_clauses.append(f"item_type IN ({placeholders})")
        params.extend(item_types)
    magic_types = args.get("magic_types") or []
    if magic_types and kind == "items":
        placeholders = ",".join(["?"] * len(magic_types))
        where_clauses.append(f"magic_type IN ({placeholders})")
        params.extend(magic_types)
    if args.get("desc_has_xmult") and kind == "affixes":
        where_clauses.append("desc_has_xmult = 1")
    where_sql = (" WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    limit = int(args.get("limit") or 50)
    sql = f"SELECT * FROM {table}{where_sql} LIMIT {limit}"
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    return [TextContent(type="text", text=json.dumps({"kind": kind, "count": len(rows), "rows": rows}))]


def _do_build_section_set(args: dict) -> list[TextContent]:
    from kb.builder.sections import set_section
    build = args.get("build")
    section = args.get("section")
    value = args.get("value")
    if not isinstance(build, dict) or not section:
        return [TextContent(type="text", text=json.dumps({"error": "missing 'build' or 'section'"}))]
    try:
        modified = set_section(build, section, value)
    except (KeyError, ValueError, TypeError) as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]
    return [TextContent(type="text", text=json.dumps(modified))]


def _patch_stamp() -> dict:
    """Trust signal: the patch version every tool's response carries."""
    s = maxroll_status()
    return {
        "maxroll_data_version": s.get("version"),
        "maxroll_data_fetched_at": s.get("fetched_at"),
    }


def _wrap(payload: dict) -> dict:
    """Attach patch stamp to every MCP tool response so the user can spot
    stale data immediately."""
    return {**payload, "_provenance": _patch_stamp()}


def _do_simulate_dps(args: dict[str, Any]) -> list[TextContent]:
    build_dict = args.get("build") or {}
    sc_args = args.get("scenario") or {}
    scenario = Scenario(
        target_vulnerable=sc_args.get("target_vulnerable", True),
        target_overpower=sc_args.get("target_overpower", False),
        target_crit=sc_args.get("target_crit", True),
        skill_coefficient=float(sc_args.get("skill_coefficient", 1.0)),
        overpower_baseline=float(sc_args.get("overpower_baseline", 1.5)),
    )
    out = simulate_dps_from_build(
        build_dict,
        scenario,
        primary_skill_id=args.get("primary_skill_id"),
        fight_duration_s=float(args.get("fight_duration_s", 60.0)),
        buff_uptimes=args.get("buff_uptimes") or {},
    )
    return [TextContent(type="text", text=json.dumps(_wrap(out.to_dict()), ensure_ascii=False))]


def _do_simulate_build(args: dict[str, Any]) -> list[TextContent]:
    build_dict = args.get("build") or {}
    sc_args = args.get("scenario") or {}
    scenario = Scenario(
        target_vulnerable=sc_args.get("target_vulnerable", True),
        target_overpower=sc_args.get("target_overpower", False),
        target_crit=sc_args.get("target_crit", True),
        skill_coefficient=float(sc_args.get("skill_coefficient", 1.0)),
        overpower_baseline=float(sc_args.get("overpower_baseline", 1.5)),
    )
    out = simulate_from_build(build_dict, scenario)
    return [TextContent(type="text", text=json.dumps(_wrap(out.to_dict()), ensure_ascii=False))]


def _do_simulate_damage(args: dict[str, Any]) -> list[TextContent]:
    stats = args.get("stats") or {}
    sc_args = args.get("scenario") or {}
    scenario = Scenario(
        target_vulnerable=sc_args.get("target_vulnerable", True),
        target_overpower=sc_args.get("target_overpower", False),
        target_crit=sc_args.get("target_crit", True),
        skill_coefficient=float(sc_args.get("skill_coefficient", 1.0)),
        overpower_baseline=float(sc_args.get("overpower_baseline", 1.5)),
    )
    out = simulate_from_stats(stats, scenario)
    return [TextContent(type="text", text=json.dumps(_wrap(out.to_dict()), ensure_ascii=False))]


def _do_maxroll_sync(args: dict[str, Any]) -> list[TextContent]:
    try:
        result = sync_maxroll(force=args.get("force", False))
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]
    # Drop the cached parse so subsequent maxroll_catalog calls see new data.
    try:
        from kb import maxroll_catalog
        maxroll_catalog.reload()
    except ImportError:
        pass
    return [TextContent(type="text", text=json.dumps(result.to_dict(), ensure_ascii=False))]


def _do_maxroll_status(args: dict[str, Any]) -> list[TextContent]:
    return [TextContent(type="text", text=json.dumps(maxroll_status(), ensure_ascii=False))]


def _do_validate_build(args: dict[str, Any]) -> list[TextContent]:
    try:
        build = Build.from_dict(args["build"])
    except (KeyError, TypeError, ValueError) as e:
        return [TextContent(type="text", text=json.dumps({"error": f"bad build payload: {e}"}))]
    conn = _conn()
    try:
        report = validate_build(
            build,
            strict=args.get("strict", True),
            overrides_loader=lambda: _load_validator_overrides(conn),
        )
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps(_wrap(report.to_dict()), ensure_ascii=False))]


async def _do_ingest_guide(args: dict[str, Any]) -> list[TextContent]:
    url = args["url"]
    patch_id = args.get("patch_id")
    conn = _conn()
    try:
        result = await ingest_guide(url, conn=conn, patch_id=patch_id)
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": f"ingest failed: {e}"}))]
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps(_wrap(result), ensure_ascii=False))]


async def _do_maxroll_planner_extract(args: dict[str, Any]) -> list[TextContent]:
    url = args["url"]
    try:
        stats = await extract_planner_stats_async(url)
    except PlannerExtractionError as e:
        return [TextContent(type="text", text=json.dumps(_wrap({"error": str(e)}), ensure_ascii=False))]
    payload = {
        "stats": stats.to_stats_dict(),
        "main_stat_name": stats.main_stat_name,
        "attack_power": stats.attack_power,
        # Surface the gear/skill/charm extraction the scraper actually produced.
        # Previously the MCP serializer dropped these — caller never saw the
        # items walk and couldn't drive a build-aware sim.
        "items": stats.items or [],
        "skills": stats.skills or [],
        "build": stats.to_build_dict(),
    }
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


async def _do_maxroll_planner_dps(args: dict[str, Any]) -> list[TextContent]:
    url = args["url"]
    sc_args = args.get("scenario") or {}
    try:
        stats = await extract_planner_stats_async(url)
    except PlannerExtractionError as e:
        return [TextContent(type="text", text=json.dumps(_wrap({"error": str(e)}), ensure_ascii=False))]
    scenario = Scenario(
        target_vulnerable=sc_args.get("target_vulnerable", True),
        target_overpower=sc_args.get("target_overpower", False),
        target_crit=sc_args.get("target_crit", True),
        skill_coefficient=float(sc_args.get("skill_coefficient", 1.0)),
        overpower_baseline=float(sc_args.get("overpower_baseline", 1.5)),
    )
    out = simulate_from_stats(stats.to_stats_dict(), scenario)
    payload = out.to_dict()
    payload["source"] = {"planner_url": url, "main_stat_name": stats.main_stat_name}
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


def _do_validator_override(args: dict[str, Any]) -> list[TextContent]:
    conn = _conn()
    try:
        lid = record_validator_override(
            conn,
            rule=args["rule"],
            justification=args.get("justification", "(no reason supplied)"),
            item_id=args.get("item_id"),
            slot=args.get("slot"),
            affix_id=args.get("affix_id"),
        )
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps(_wrap({"action": "override_recorded", "lesson_id": lid}), ensure_ascii=False))]


def _do_add_discovery(args: dict[str, Any]) -> list[TextContent]:
    conn = _conn()
    try:
        did = add_discovery(
            conn,
            title=args["title"],
            hypothesis=args["hypothesis"],
            body=args["body"],
            class_=args.get("class_"),
            related_facts=args.get("related_facts"),
            related_artifacts=args.get("related_artifacts"),
        )
        row = get_discovery(conn, did)
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps(row, ensure_ascii=False))]


def _do_update_discovery(args: dict[str, Any]) -> list[TextContent]:
    conn = _conn()
    try:
        try:
            update_discovery(
                conn,
                args["discovery_id"],
                body=args.get("body"),
                state=args.get("state"),
                related_facts=args.get("related_facts"),
                related_artifacts=args.get("related_artifacts"),
            )
        except (KeyError, ValueError) as e:
            return [TextContent(type="text", text=json.dumps({"error": str(e)}))]
        row = get_discovery(conn, args["discovery_id"])
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps(row, ensure_ascii=False))]


def _do_list_discoveries(args: dict[str, Any]) -> list[TextContent]:
    conn = _conn()
    try:
        rows = list_discoveries(
            conn,
            class_=args.get("class_"),
            state=args.get("state"),
            topic=args.get("topic"),
        )
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps({"discoveries": rows}, ensure_ascii=False))]


def _do_search(args: dict[str, Any]) -> list[TextContent]:
    query = args["query"]
    tables = args.get("tables")
    limit = args.get("limit", 10)
    conn = _conn()
    try:
        results = hybrid_search(conn, query, tables=tables, limit=limit)
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps({"results": results}, ensure_ascii=False))]


def _do_propose_build(args: dict[str, Any]) -> list[TextContent]:
    class_name = args["class_name"]
    focus_skill = args["focus_skill"]
    goal = args.get("goal", "bossing")
    prefer = bool(args.get("prefer_user_baseline", True))
    conn = _conn()
    try:
        result = propose_build(conn, class_name, focus_skill, goal, prefer_user_baseline=prefer)
    finally:
        conn.close()
    payload = result.to_dict()
    payload["objective"] = parse_goal(goal).value
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


def _do_optimize_swap(args: dict[str, Any]) -> list[TextContent]:
    build = Build.from_dict(args["build"])
    slot = args["slot"]
    goal = args.get("goal", "bossing")
    objective = parse_goal(goal)
    top_k_aspects = int(args.get("top_k_aspects", 5))
    top_k_items = int(args.get("top_k_items", 3))
    results = optimize_swap(
        build, slot, objective=objective,
        top_k_aspects=top_k_aspects, top_k_items=top_k_items,
    )
    payload = {
        "objective": objective.value,
        "slot": slot,
        "candidates": [r.to_dict() for r in results],
    }
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


def _do_compare_builds(args: dict[str, Any]) -> list[TextContent]:
    build_a = Build.from_dict(args["build_a"])
    build_b = Build.from_dict(args["build_b"])
    target_overpower = bool(args.get("target_overpower", False))
    agg_a = aggregate(build_a, target_overpower=target_overpower)
    agg_b = aggregate(build_b, target_overpower=target_overpower)
    diff = diff_buckets(agg_a.buckets, agg_b.buckets)
    payload = {
        "diff": diff.to_dict(),
        "build_a_notes": agg_a.notes,
        "build_b_notes": agg_b.notes,
    }
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


def _do_theorycraft_modify(args: dict[str, Any]) -> list[TextContent]:
    from kb.builder.modify import ModifyError, modify_build
    try:
        modified = modify_build(args["build"], args["modifications"])
    except ModifyError as e:
        return [TextContent(type="text", text=json.dumps(_wrap({"error": str(e)}), ensure_ascii=False))]
    payload = {
        "build": modified,
        "modifications_applied": len(args["modifications"]),
    }
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


def _do_theorycraft_compare(args: dict[str, Any]) -> list[TextContent]:
    from kb.builder.modify import ModifyError, modify_build
    target_overpower = bool(args.get("target_overpower", True))  # default True for theorycraft
    try:
        modified_dict = modify_build(args["build"], args["modifications"])
    except ModifyError as e:
        return [TextContent(type="text", text=json.dumps(_wrap({"error": str(e)}), ensure_ascii=False))]
    build_before = Build.from_dict(args["build"])
    build_after = Build.from_dict(modified_dict)
    agg_before = aggregate(build_before, target_overpower=target_overpower)
    agg_after = aggregate(build_after, target_overpower=target_overpower)
    diff = diff_buckets(agg_before.buckets, agg_after.buckets)
    payload = {
        "modifications_applied": len(args["modifications"]),
        "before": agg_before.to_dict(),
        "after": agg_after.to_dict(),
        "diff": diff.to_dict(),
    }
    return [TextContent(type="text", text=json.dumps(_wrap(payload), ensure_ascii=False))]


_PLURAL = {"fact": "facts", "artifact": "artifacts", "heuristic": "heuristics", "lesson": "lessons"}


def _do_get(args: dict[str, Any]) -> list[TextContent]:
    entry_type = args["entry_type"]
    eid = args["id"]
    table = _PLURAL.get(entry_type)
    if table is None:
        return [TextContent(type="text", text=json.dumps({"error": f"bad entry_type: {entry_type}"}))]
    conn = _conn()
    try:
        row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (eid,)).fetchone()
    finally:
        conn.close()
    if row is None:
        return [TextContent(type="text", text=json.dumps({"error": "not found"}))]
    return [TextContent(type="text", text=json.dumps(dict(row), ensure_ascii=False))]


async def _do_web_lookup(args: dict[str, Any]) -> list[TextContent]:
    import httpx

    query = args["query"]
    url = args.get("url") or pick_source(query)
    patch_id = args.get("patch_id")

    if not is_allowed(url):
        return [TextContent(type="text", text=json.dumps({"error": f"url not on trusted whitelist: {url}"}))]

    try:
        async with httpx.AsyncClient(
            timeout=10.0,
            headers={"User-Agent": "d4research/0.1 (private research; respectful crawl)"},
            follow_redirects=True,
        ) as client:
            resp = await client.get(url)
            resp.raise_for_status()
    except httpx.HTTPError as e:
        return [TextContent(type="text", text=json.dumps({"error": f"fetch failed: {e}"}))]

    text = _extract_relevant_text(resp.text, query)
    if not text:
        return [TextContent(type="text", text=json.dumps({"error": "no relevant text extracted"}))]

    conn = _conn()
    try:
        result = write_web_finding(
            conn,
            query=query,
            url=url,
            extracted_text=text,
            source_type=_classify_source(url),
            patch_id=patch_id,
        )
        fid = result["fact_id"]
        row = conn.execute("SELECT topic, body FROM facts WHERE id = ?", (fid,)).fetchone()
        result["topic"] = row["topic"] if row else None
        result["body"] = row["body"] if row else None
    finally:
        conn.close()
    return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]


def _extract_relevant_text(html: str, query: str, max_paragraphs: int = 3) -> str:
    """Phase-2 lightweight extraction: strip HTML to paragraphs, keep ones overlapping the query.

    LLM-driven extraction lands in Phase 4 (kb/extract.py).
    """
    from selectolax.parser import HTMLParser

    tree = HTMLParser(html)
    for tag in ["script", "style", "nav", "header", "footer", "aside", "noscript"]:
        for node in tree.css(tag):
            node.decompose()

    qtokens = {t.lower() for t in query.split() if len(t) > 2}
    paragraphs: list[tuple[int, str]] = []
    for p in tree.css("p, li, h2, h3"):
        txt = p.text(strip=True)
        if not txt or len(txt) < 30:
            continue
        ptokens = {t.lower().strip(".,;:()[]'\"") for t in txt.split()}
        overlap = len(qtokens & ptokens)
        if overlap > 0:
            paragraphs.append((overlap, txt))

    paragraphs.sort(key=lambda kv: kv[0], reverse=True)
    chosen = [p for _, p in paragraphs[:max_paragraphs]]
    return "\n\n".join(chosen)


def _classify_source(url: str) -> str:
    if "maxroll" in url:
        return "maxroll_guide"
    if "icy-veins" in url:
        return "icy_veins_guide"
    if "fextralife" in url:
        return "wiki"
    if "blizzard" in url:
        return "patch_notes"
    return "other"


async def _main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(_main())
