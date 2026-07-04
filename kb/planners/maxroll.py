"""Extract bucket-aggregated stats from a Maxroll D4 planner share URL.

Headless-renders the page, waits for hydration, scrapes the Stats panel (the
section that Maxroll computes client-side: Attack Power 8,133 / Crit Damage
428.0% / Vulnerable Damage 368.5% / etc.). Maps those into the input shape
`kb.sim.engine.simulate_from_stats` expects.

Why this exists: pure-Python derivation from gear specs requires a Maxroll-
formula evaluator + skill DB + DoT modeling (Phase 6.5+, ~4 days). Maxroll's
planner already does the bucket aggregation across all classes/aspects/
paragon. We borrow their result, do our own multiplier formula, output a
flat DPS breakdown.

Failure mode is DELIBERATELY LOUD — if Cloudflare challenges, the DOM has
changed, or the stats panel is empty, raise PlannerExtractionError. The
caller falls back to manual stat entry via `simulate_from_stats`.
"""

from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass

from playwright.async_api import TimeoutError as PWTimeoutError
from playwright.async_api import async_playwright

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)
HYDRATION_WAIT_S = 18  # planner is heavy; takes ~10-15s to fully hydrate

BLOCKED_HOSTS = (
    "googletagmanager",
    "doubleclick",
    "intergient",
    "pwxyz",
    "adsystem",
    "cloudflareinsights",
    "rubiconproject",
    "adnxs",
)


class PlannerExtractionError(RuntimeError):
    """Raised when the Maxroll planner page can't be scraped reliably.

    Always preferable to silently returning bad numbers — the caller's
    `simulate_from_stats` fallback path stays correct."""


@dataclass
class PlannerStats:
    """Bucket-aggregated stats extracted from Maxroll's planner stats panel,
    plus the gear/skill list scraped from the planner DOM.

    Maps directly to the `simulate_from_stats` input shape via .to_stats_dict()
    AND can be converted to a `kb.build.Build` via .to_build_dict() so the
    Phase 9 proposer / validator / aggregator chain has real items to walk.
    """

    base_weapon_damage: float
    main_stat_value: float
    additive_pct: float
    multiplicative_globals_pct: list[float]
    crit_chance_pct: float
    crit_damage_pct: float
    vulnerable_damage_pct: float
    overpower_damage_pct: float
    attack_speed_bonus_pct: float
    attack_power: float
    main_stat_name: str | None = None
    raw_panel: dict[str, str] | None = None  # the full key→value map for debugging
    items: list[dict] | None = None   # [{slot, name, ...optional: tempers/explicits/sockets/upgrade}, ...]
    skills: list[str] | None = None   # ['Whirlwind', 'War Cry', ...]
    talisman_charms: list[str] | None = None  # JSON-API path populates; DOM path leaves None
    talisman_seal: list[dict] | None = None  # seal explicits [{affix_id, values}] (JSON path)
    profile_name: str | None = None    # e.g. 'Variant 1' from JSON API
    build_name: str | None = None      # e.g. 'Firewind OP Build' from JSON API
    class_name: str | None = None      # e.g. 'Paladin' from JSON API — drives
    # class-aware display-name disambiguation in to_build_dict (a shared aspect
    # prefix like "Duelist's" must resolve to an ID the class can actually equip).
    technique: str | None = None       # e.g. 'Barbarian_WeaponExpertise_2HSword'
    profile_skill_tree_data: dict | None = None  # raw {node_id: rank} from JSON
    profile_paragon_data: list | None = None     # list of board dicts from JSON

    def to_stats_dict(self) -> dict:
        """Return the dict shape `simulate_from_stats` consumes."""
        return {
            "base_weapon_damage": self.base_weapon_damage,
            "main_stat_value": self.main_stat_value,
            "additive_pct": self.additive_pct,
            "multiplicative_globals_pct": self.multiplicative_globals_pct,
            "crit_chance_pct": self.crit_chance_pct,
            "crit_damage_pct": self.crit_damage_pct,
            "vulnerable_damage_pct": self.vulnerable_damage_pct,
            "overpower_damage_pct": self.overpower_damage_pct,
            "attack_speed_bonus_pct": self.attack_speed_bonus_pct,
        }

    def to_build_dict(self, class_name: str | None = None) -> dict:
        """Return the dict shape `kb.build.Build.from_dict` consumes.

        Resolves the displayed slot title against the catalog: if it matches
        a unique/mythic ITEM (e.g. 'Heir of Perdition'), populate item_id
        with that catalog ID. If it matches an ASPECT (e.g. 'Walloping' is
        the aspect 'Walloping' shown on a legendary), populate aspect_id and
        leave item_id empty (we don't know which generic legendary base the
        aspect is on). Plain display name is preserved as fallback when
        nothing resolves.
        """
        from .. import maxroll_catalog as mc

        # Class drives collision-safe display-name resolution. Prefer an
        # explicit arg (guide-title parser), else the planner's own class
        # (JSON API populates self.class_name).
        resolve_class = class_name or self.class_name

        items = []
        for it in (self.items or []):
            display = (it.get("name") or "").strip()
            slot = it.get("slot") or ""
            item_id = ""
            aspect_id = None
            resolution_warning = None
            id_candidates = None
            if display:
                item_res = mc.resolve_item_by_display_name(
                    display, class_name=resolve_class, slot=slot)
                if item_res["id"]:
                    item_id = item_res["id"]
                    if item_res["ambiguous"]:
                        resolution_warning = item_res["warning"]
                        id_candidates = item_res["candidates"]
                else:
                    aspect_res = mc.resolve_affix_by_display_name(
                        display, class_name=resolve_class, slot=slot)
                    if aspect_res["id"]:
                        aspect_id = aspect_res["id"]
                        # Without a known item, mark the slot as resolved-by-aspect
                        item_id = f"_aspect:{display}"
                        if aspect_res["ambiguous"]:
                            resolution_warning = aspect_res["warning"]
                            id_candidates = aspect_res["candidates"]
                    else:
                        item_id = display  # fallback so validator can still report
            # Pass through tempers/explicits/sockets/item_power/upgrade if the
            # JSON-API extractor populated them. DOM scraper produces only
            # name+slot, so these fields default empty for that path.
            tempers = list(it.get("tempers") or [])
            explicits = list(it.get("explicits") or [])
            sockets = list(it.get("sockets") or [])
            item_power = int(it.get("power") or 925)
            mw_rank = int(it.get("upgrade") or 12)
            # If JSON-API gave us an item id / aspect_id directly, prefer
            # them over display-name resolution (the API is canonical and
            # nid-resolved — PR #50 review).
            if it.get("id"):
                item_id = it["id"]
                # Canonical (nid-resolved) id from the JSON API supersedes any
                # display-name resolution — clear a stale display-collision warning.
                resolution_warning = None
                id_candidates = None
            if it.get("aspect_id"):
                aspect_id = it["aspect_id"]
            entry = {
                "slot": slot,
                "item_id": item_id,
                "affixes": explicits,
                "tempers": tempers,
                "gems": sockets,
                "aspect_id": aspect_id,
                "item_power": item_power,
                "masterwork_rank": mw_rank,
            }
            # Never silently ship an ambiguous pick — surface the collision so
            # downstream (validator / caller) can flag it.
            if resolution_warning:
                entry["resolution_warning"] = resolution_warning
                entry["id_candidates"] = id_candidates
            items.append(entry)
        return {
            "class": resolve_class or "",
            "items": items,
            "skills": list(self.skills or []),
            "paragon_boards": [],
            "glyphs": {},
            "talisman_charms": list(getattr(self, "talisman_charms", []) or []),
            "talisman_seal": list(getattr(self, "talisman_seal", []) or []),
            "technique": getattr(self, "technique", None),
            "profile_skill_tree_data": getattr(self, "profile_skill_tree_data", {}) or {},
            "profile_paragon_data": getattr(self, "profile_paragon_data", {}) or {},
        }


_MAXROLL_PLANNER_PAT = re.compile(
    r"^https?://(?:www\.)?maxroll\.gg/d4/planner/[A-Za-z0-9_-]+/?(?:#\d+)?$"
)


def _is_valid_planner_url(url: str) -> bool:
    return bool(_MAXROLL_PLANNER_PAT.match(url.strip()))


# Stat-panel parser ---------------------------------------------------------

# The stats panel shows lines like:
#   "Critical Strike Chance"
#   "38.4%"
# in alternating rows. parse_stats_text takes the full inner_text of the
# stats panel and returns a {label → value-string} dict.


# Markers that delimit the stats panel block within the body.
_STATS_HEADER_PAT = re.compile(r"\bStats\b\s*\n", re.IGNORECASE)
_STATS_FOOTER_PAT = re.compile(r"\bTerms of Service\b|\bPrivacy Policy\b", re.IGNORECASE)


def parse_stats_text(body_text: str) -> dict[str, str]:
    """Extract the stats panel from the page's full inner_text.

    Returns a dict like {"Critical Strike Chance": "38.4%", "Strength": "913", ...}.
    Raises PlannerExtractionError if no stats panel is found.
    """
    header = _STATS_HEADER_PAT.search(body_text)
    if header is None:
        raise PlannerExtractionError("stats panel header not found in page text")
    tail = body_text[header.end():]
    footer = _STATS_FOOTER_PAT.search(tail)
    panel = tail[: footer.start()] if footer else tail

    out: dict[str, str] = {}
    lines = [ln.strip() for ln in panel.splitlines() if ln.strip()]
    # The panel pairs label/value lines, but section headers appear alone
    # ("CORE STATS", "OFFENSIVE", "DEFENSIVE", "UTILITY", "PVP"). Skip those.
    section_headers = {
        "CORE STATS", "OFFENSIVE", "DEFENSIVE", "UTILITY", "PVP", "RESISTANCES",
    }
    i = 0
    while i < len(lines) - 1:
        label = lines[i]
        if label in section_headers:
            i += 1
            continue
        value = lines[i + 1]
        # Heuristic: a value line should contain digits or a percentage
        if not re.search(r"\d", value):
            i += 1
            continue
        out[label] = value
        i += 2
    if not out:
        raise PlannerExtractionError("stats panel parsed empty — DOM may have changed")
    return out


_NUM_PAT = re.compile(r"-?[\d,]+(?:\.\d+)?")


def _num(value: str) -> float:
    """Parse a Maxroll stat value string ('428.0%', '8,133', '1.00') to float."""
    if value is None:
        return 0.0
    m = _NUM_PAT.search(value)
    if m is None:
        return 0.0
    return float(m.group(0).replace(",", ""))


# Mapping: panel label → which PlannerStats field it populates.
# The exact set of present labels depends on the build's class; missing labels
# fall through as 0.0 which is the right default for the formula.
_MAIN_STATS = {"Strength", "Intelligence", "Dexterity", "Willpower"}


def stats_from_panel(panel: dict[str, str]) -> PlannerStats:
    """Convert a parsed stats panel dict → PlannerStats."""
    # Maxroll's CORE STATS section lists the class's primary main stat FIRST.
    # We iterate panel keys (insertion-ordered, matching page layout) so
    # whichever main stat appears first is taken as primary.
    main_stat_name = next((label for label in panel if label in _MAIN_STATS), None)
    main_stat_value = _num(panel.get(main_stat_name, "0")) if main_stat_name else 0.0

    # Pick the highest base weapon damage of whatever weapon types are listed.
    weapon_keys = [k for k in panel if k.startswith("Base ") and "Weapon Damage" in k]
    base_weapon_damage = max((_num(panel[k]) for k in weapon_keys), default=0.0)

    crit_chance = _num(panel.get("Critical Strike Chance", "0"))
    crit_damage = _num(panel.get("Critical Strike Damage", "0"))
    vuln_damage = _num(panel.get("Vulnerable Damage", "0"))
    overpower_damage = _num(panel.get("Overpower Damage", "0"))
    attack_speed = _num(panel.get("Attack Speed Bonus", "0"))
    attack_power = _num(panel.get("Attack Power", "0"))

    # Maxroll's panel splits the additive bucket into named lines:
    #   "All Damage", "Damage with Core", "Damage to <type>", etc.
    # Sum every "...Damage" line that's not crit/vuln/overpower/base into
    # additive_pct. Crit/Vuln/OP go into their own dedicated fields.
    additive_pct = 0.0
    additive_skip = {
        "Critical Strike Damage",
        "Vulnerable Damage",
        "Overpower Damage",
        "Critical Strike Chance",
        "Attack Power",
    }
    for label, val in panel.items():
        if label in additive_skip:
            continue
        if label.startswith("Base ") and "Weapon Damage" in label:
            continue
        # Defensive lines containing "Damage" — Damage Reduction, Damage Reduction from Close/Distant, etc.
        if "Reduction" in label:
            continue
        # All Damage / Damage with X / Damage to X / Damage vs X / Damage Type %
        if "Damage" in label and "%" in val:
            additive_pct += _num(val)

    return PlannerStats(
        base_weapon_damage=base_weapon_damage,
        main_stat_value=main_stat_value,
        additive_pct=additive_pct,
        multiplicative_globals_pct=[],  # Maxroll panel doesn't enumerate per-aspect mult globals
        crit_chance_pct=crit_chance,
        crit_damage_pct=crit_damage,
        vulnerable_damage_pct=vuln_damage,
        overpower_damage_pct=overpower_damage,
        attack_speed_bonus_pct=attack_speed,
        attack_power=attack_power,
        main_stat_name=main_stat_name,
        raw_panel=panel,
    )


# JSON-API extractor (preferred — captures tempers, explicits, sockets, MW)
# ---------------------------------------------------------------------------
# Maxroll's planner has a backend API at planners.maxroll.gg/profiles/load/d4/<id>
# that returns the full structured build state. This is dramatically better than
# DOM scraping because it includes:
#   - tempers (item.tempered) with rolled scalar values
#   - explicits (item.explicits) with affix nid + rolled values + greater/upgrade flags
#   - sockets/runes (item.sockets)
#   - masterwork rank (item.upgrade)
#   - paragon, skill bar, skill tree
# DOM scraping gets only display name + slot type. We keep the DOM scraper as
# a fallback for stats-panel-only use cases (the JSON API doesn't compute the
# Crit Damage % aggregate — that's done client-side after the JSON loads).


_PLANNER_ID_PAT = re.compile(r"/d4/planner/([A-Za-z0-9_-]+)")


def _planner_id_from_url(url: str) -> str | None:
    m = _PLANNER_ID_PAT.search(url)
    return m.group(1) if m else None


def _build_nid_index() -> dict[int, str]:
    """Build a {nid: affix_id} lookup from the catalog. Cached on the module."""
    global _NID_INDEX
    cached = globals().get("_NID_INDEX")
    if cached is not None:
        return cached
    from .. import maxroll_catalog as mc
    out: dict[int, str] = {}
    for aid, aff in mc._data().get("affixes", {}).items():
        n = aff.get("id")
        if n is not None:
            try:
                out[int(n)] = aid
            except (TypeError, ValueError):
                continue
    globals()["_NID_INDEX"] = out
    return out


def _resolve_nids(entries: list[dict]) -> list[str]:
    """Map a list of `{nid, values, ...}` to affix_id strings, dropping unmatched.

    Use `_resolve_nids_with_values` instead when you need the rolled values
    (tempers especially — the rolled value IS the per-stack/per-effect %).
    """
    if not entries:
        return []
    idx = _build_nid_index()
    out: list[str] = []
    for e in entries:
        nid = e.get("nid")
        if nid is None:
            continue
        aid = idx.get(int(nid))
        if aid:
            out.append(aid)
    return out


def _resolve_nids_with_values(entries: list[dict]) -> list[dict]:
    """Map `{nid, values, greater?, upgrade?}` → `{affix_id, values, greater, upgrade}`.

    Preserves the rolled scalar values so the aggregator doesn't have to
    re-evaluate the formula (and for tempered-only affixes that aren't in
    `attributeFormulas`, can't).
    """
    if not entries:
        return []
    idx = _build_nid_index()
    out: list[dict] = []
    for e in entries:
        nid = e.get("nid")
        if nid is None:
            continue
        aid = idx.get(int(nid))
        if not aid:
            continue
        out.append({
            "affix_id": aid,
            "values": list(e.get("values") or []),
            "greater": bool(e.get("greater") or False),
            "upgrade": e.get("upgrade"),
        })
    return out


def _resolve_entries(entries: list[dict]) -> list[dict]:
    """Map planner JSON affix entries -> {affix_id, values, greater, upgrade}.

    LoH 3.0 schema (2026): explicits / tempered / legendaryPower entries carry
    the affix_id directly as `id` (e.g. {"id": "CoreStat_Intelligence",
    "values": [63]}). Older planners used a numeric `nid` needing a catalog
    lookup. This handles BOTH: `id` is used directly when present, else `nid`
    is resolved via the catalog index. (Before this, _resolve_nids_with_values
    keyed only on `nid` and silently dropped every id-keyed explicit -> empty
    affixes -> the cold-start build read as near-zero.)

    The `id` path is passed through WITHOUT catalog validation, deliberately:
    keeping it catalog-free is what lets the common LoH-3.0 case resolve with no
    Maxroll data file (decoupled, CI-runnable). An unknown/garbage id is harmless
    — the downstream consumer (graph.affixes_by_name.get(...) -> None -> skip)
    drops it. Do NOT add a catalog-membership guard here: it would re-couple the
    id path to the catalog for no functional gain (PR #72 review).
    """
    if not entries:
        return []
    idx = None  # lazy: id-shaped entries (the common LoH-3.0 case) need no catalog
    out: list[dict] = []
    for e in entries:
        aid = e.get("id")
        if not aid:
            nid = e.get("nid")
            if nid is not None:
                if idx is None:
                    idx = _build_nid_index()
                aid = idx.get(int(nid))
        if not aid:
            continue
        out.append({
            "affix_id": aid,
            "values": list(e.get("values") or []),
            "greater": bool(e.get("greater") or False),
            "upgrade": e.get("upgrade"),
        })
    return out


def fetch_planner_json(planner_id: str, timeout_s: float = 15.0) -> dict:
    """Fetch the structured build state from Maxroll's JSON API.

    Returns the parsed top-level dict (with `data` already JSON-decoded).
    Raises PlannerExtractionError on non-200 / malformed JSON.
    """
    import json as _json
    import httpx
    url = f"https://planners.maxroll.gg/profiles/load/d4/{planner_id}"
    try:
        r = httpx.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout_s)
    except httpx.HTTPError as e:
        raise PlannerExtractionError(f"planner JSON fetch failed: {e}") from e
    if r.status_code != 200:
        raise PlannerExtractionError(f"planner JSON returned HTTP {r.status_code}")
    try:
        outer = r.json()
        outer["data"] = _json.loads(outer["data"]) if isinstance(outer.get("data"), str) else outer.get("data")
    except (ValueError, KeyError) as e:
        raise PlannerExtractionError(f"planner JSON malformed: {e}") from e
    return outer


def _class_from_json(url: str) -> str | None:
    """Best-effort class name for a planner URL, read from the JSON API's top-level
    `class` field. Returns None on ANY failure so callers degrade gracefully.

    The DOM scrape carries no reliable class token — the stats panel names skills
    and stats, never the class (see tests/test_planner_extract.py SAMPLE_BODY) — so
    the class-aware display-name resolver in to_build_dict would fall back to
    class-BLIND resolution on the DOM path, re-opening the #79 'Duelist's' aspect
    collision. Reading just this one field keeps the DOM route on the SAME
    class-aware resolver the JSON route uses, without pulling in the full JSON item
    walk. Cheap (one GET) next to the headless render, and a JSON-API outage simply
    leaves class None — the DOM path's pre-#18 behavior."""
    try:
        planner_id = _planner_id_from_url(url)
        if not planner_id:
            return None
        return fetch_planner_json(planner_id).get("class") or None
    except Exception:
        return None


# Map from planner JSON item-slot index → canonical Build slot name.
# Indices 1-10 are primary gear, 11-12 are alternate weapons (swap set), 13 is
# the Talisman Seal, 14-19 are the 6 Talisman charm slots (with +1 charm-slot
# seals raising the cap). Talisman slots are routed by ID-prefix downstream
# rather than this map alone — see extract_planner_via_json.
_JSON_SLOT_INDEX_MAP = {
    # Decoded against a live planner via item-ID prefixes (PR #50 review —
    # the previous map was pool-insertion order of a single-profile planner,
    # not slot indices; wrong for every LoH index).
    "4": "Helm",
    "5": "Chest",
    "8": "Weapon_Alt_Main",
    "9": "Weapon_Alt_Off",
    "11": "Weapon_Main",
    "12": "Weapon_Off",
    "13": "Gloves",
    "14": "Pants",
    "15": "Boots",
    "16": "Ring1",
    "17": "Ring2",
    "18": "Amulet",
    "20": "Talisman_Seal",
    "21": "Talisman_Charm_1",
    "22": "Talisman_Charm_2",
    "23": "Talisman_Charm_3",
    "24": "Talisman_Charm_4",
    "25": "Talisman_Charm_5",
    "26": "Talisman_Charm_6",
}


async def extract_planner_unified_async(url: str) -> PlannerStats:
    """JSON build content + DOM stats panel in one PlannerStats.

    JSON API returns structured items/tempers/aspects/charms but NOT the
    live-computed Stats panel (additive %, crit damage %, vuln %, etc.).
    DOM scrape returns the panel but no item internals. This function does
    both: starts with the JSON-driven extract, then layers the DOM-derived
    panel stats on top so simulators have access to both views.

    Note: DOM scrape is the slower / more fragile path. If DOM fails the
    JSON-only stats are still returned (panel fields stay 0); caller can
    inspect by checking attack_power == 0.
    """
    # JSON first — fast, reliable
    json_stats = extract_planner_via_json(url)
    # Then layer panel stats from DOM
    try:
        dom_stats = await _extract_async(url)
    except PlannerExtractionError:
        return json_stats
    # Copy panel-only fields from DOM onto JSON-derived dataclass
    for fld in (
        "base_weapon_damage", "main_stat_value", "additive_pct",
        "crit_chance_pct", "crit_damage_pct", "vulnerable_damage_pct",
        "overpower_damage_pct", "attack_speed_bonus_pct", "attack_power",
        "main_stat_name", "raw_panel",
    ):
        v = getattr(dom_stats, fld, None)
        if v is not None and v != 0 and v != []:
            setattr(json_stats, fld, v)
    return json_stats


def extract_planner_via_json(url: str, profile_index: int = 0) -> PlannerStats:
    """Fetch the planner via Maxroll's JSON API and assemble a PlannerStats.

    Notes:
      - Stats panel fields (additive_pct, crit_damage_pct, etc.) are NOT in
        the JSON API — those are computed client-side after the JSON loads.
        This extractor zeros them; if you need the panel stats, layer the
        DOM extractor on top, or call the JSON path for items+tempers and
        the DOM path for the panel.
      - Item display names are NOT in the JSON either — only catalog IDs.
        Display-name resolution happens client-side. The aggregator works
        directly with catalog IDs so this is fine for sim purposes.
    """
    planner_id = _planner_id_from_url(url)
    if not planner_id:
        raise PlannerExtractionError(f"no planner id in URL: {url}")

    payload = fetch_planner_json(planner_id)
    build_name = payload.get("name")
    class_name = payload.get("class")
    data = payload.get("data") or {}
    profiles = data.get("profiles") or []
    if not profiles:
        raise PlannerExtractionError("planner JSON has no profiles")
    if profile_index >= len(profiles):
        raise PlannerExtractionError(
            f"profile_index {profile_index} out of range ({len(profiles)} profiles)"
        )
    profile = profiles[profile_index]
    profile_name = profile.get("name")

    # data.items is the canonical item POOL shared by every profile;
    # profile.items maps slot_index -> item index INTO that pool. Walking
    # the pool wholesale merged all profiles' gear into one build (issue
    # #44 extractor upgrade: the WW guide planner pools 224 items across
    # 10 profiles; the selected profile wears ~14).
    items_pool = data.get("items") or {}
    profile_item_refs = profile.get("items") or {}
    items_out: list[dict] = []
    talisman_charms_out: list[str] = []  # charm IDs for Build.talisman_charms
    for slot_idx, item_ref in profile_item_refs.items():
        raw = items_pool.get(str(item_ref))
        if not isinstance(raw, dict):
            continue
        slot = _JSON_SLOT_INDEX_MAP.get(str(slot_idx)) or f"Slot_{slot_idx}"
        item_id = raw.get("id") or ""
        # ID-prefix routing: Talisman items go into the dedicated charm list
        # so the aggregator's existing _aggregate_talisman_charm path picks
        # them up. Seal goes through the regular item walk because its set-
        # bonus affix is a normal explicit, not a per-OP-stack mechanic.
        if item_id.startswith("Talisman_Charm_"):
            talisman_charms_out.append(item_id)
            continue
        # aspect: TWO planner shapes coexist in S13. Newer planners use
        # raw["legendaryPower"] = {"id": "legendary_sorc_115", "values": [20]}
        # (string id). MOST current meta planners (6/8 in the cross-class run)
        # still use the legacy raw["aspects"] = [{"nid": 1064169, "values": [...]}]
        # (numeric nid). Read legendaryPower first, then FALL BACK to aspects via
        # the nid index — without this fallback the carry aspect chain silently
        # dropped on Druid/Barb/Necro/Spiritborn/Paladin/Warlock (aspect_id=None).
        leg = raw.get("legendaryPower") or {}
        aspect_resolved = leg.get("id") if isinstance(leg, dict) else None
        if not aspect_resolved:
            fallback = _resolve_entries(raw.get("aspects") or [])
            aspect_resolved = fallback[0]["affix_id"] if fallback else None
        tempers_resolved = _resolve_entries(raw.get("tempered") or [])
        # Explicits carry the affix_id directly as `id` (+ greater flag — greater
        # affixes roll 1.25× the normal range, LoH 1.2.0). Resolve id-or-nid so
        # the aggregator gets the real rolled affix values, not an empty list.
        explicits_resolved = _resolve_entries(raw.get("explicits") or [])
        items_out.append({
            "slot": slot,
            "id": item_id,
            "aspect_id": aspect_resolved,
            "name": None,
            "power": raw.get("power", 925),
            "upgrade": raw.get("upgrade", 12),
            "explicits": explicits_resolved,
            "tempers": tempers_resolved,
            "sockets": list(raw.get("sockets") or []),
            "raw": raw,
        })

    # Stats panel fields aren't in JSON — caller should layer DOM scrape
    # if they need crit damage %, vuln %, etc.
    # Pull raw skillTree + paragon allocation dicts for detection-only walks
    skill_tree_data = {}
    skill_tree_steps = (profile.get("skillTree") or {}).get("steps") or []
    if skill_tree_steps and isinstance(skill_tree_steps[0], dict):
        skill_tree_data = skill_tree_steps[0].get("data") or {}
    # LoH 3.0: profile.paragon is a LIST of boards [{"id": "Paragon_Sorc_00",
    # "nodes": {...}}] (was {"steps": [{"data": [...]}]}, which crashed here on
    # the list). Keep the boards list for detection-only walks; tolerate the old
    # shape too.
    paragon_field = profile.get("paragon")
    paragon_data: list = []
    if isinstance(paragon_field, list):
        paragon_data = paragon_field
    elif isinstance(paragon_field, dict):
        steps = paragon_field.get("steps") or []
        if steps and isinstance(steps[0], dict):
            pdata = steps[0].get("data") or []
            if isinstance(pdata, list):
                paragon_data = pdata

    return PlannerStats(
        base_weapon_damage=0.0,
        main_stat_value=0.0,
        additive_pct=0.0,
        multiplicative_globals_pct=[],
        crit_chance_pct=0.0,
        crit_damage_pct=0.0,
        vulnerable_damage_pct=0.0,
        overpower_damage_pct=0.0,
        attack_speed_bonus_pct=0.0,
        attack_power=0.0,
        main_stat_name=None,
        items=items_out,
        skills=list(profile.get("skillBar") or []),
        talisman_charms=talisman_charms_out,
        profile_name=profile_name,
        build_name=build_name,
        class_name=class_name,
        technique=profile.get("technique"),
        profile_skill_tree_data=skill_tree_data,
        profile_paragon_data=paragon_data,
    )


# Live extractor ------------------------------------------------------------


async def _extract_async(url: str, timeout_s: float = 45.0) -> PlannerStats:
    if not _is_valid_planner_url(url):
        raise PlannerExtractionError(
            f"URL {url!r} is not a Maxroll planner share URL "
            f"(expected https://maxroll.gg/d4/planner/<id>)"
        )

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            ctx = await browser.new_context(
                user_agent=USER_AGENT,
                viewport={"width": 1280, "height": 900},
            )

            async def maybe_block(route):
                if any(b in route.request.url for b in BLOCKED_HOSTS):
                    await route.abort()
                else:
                    await route.continue_()

            await ctx.route("**/*", maybe_block)
            page = await ctx.new_page()
            try:
                await page.goto(url, wait_until="domcontentloaded", timeout=int(timeout_s * 1000))
            except PWTimeoutError as e:
                raise PlannerExtractionError(f"page navigation timed out: {e}") from e

            # Wait for the equipment panel to populate. Maxroll uses
            # CSS-modules-style class names with hashed suffixes (e.g.
            # `equipment_Slot__32n4P`); we match by prefix.
            try:
                await page.wait_for_selector('[class*="equipment_Slot__"]', timeout=25000)
            except PWTimeoutError:
                pass
            # Additional settle so the stats panel computation is committed.
            await asyncio.sleep(4)

            body = await page.inner_text("body")

            # Gear: outer Slot containers (skip title/info/icon inner subclasses)
            # have text like "Heir of Perdition | Mythic Unique Helm".
            items: list[dict] = []
            try:
                slot_locators = await page.locator('[class*="equipment_Slot__"]').all()
                for slot_el in slot_locators:
                    cls = await slot_el.get_attribute("class") or ""
                    if any(x in cls for x in ("title", "info", "icon", "image", "tooltip")):
                        continue
                    txt = (await slot_el.inner_text()).strip()
                    if not txt:
                        continue
                    parsed = _parse_gear_slot_text(txt)
                    if parsed:
                        items.append(parsed)
            except Exception:
                pass

            # Skills: try CSS-modules skill selectors first, fall back to alt-text.
            skills: list[str] = []
            try:
                skill_imgs = await page.locator(
                    '[class*="skill"] img[alt], [class*="Skill"] img[alt]'
                ).all()
                for img in skill_imgs:
                    alt = await img.get_attribute("alt")
                    if alt and alt.strip().lower() not in ("dropdown arrow", "", "skill"):
                        if alt not in skills:  # dedupe
                            skills.append(alt)
            except Exception:
                pass
        finally:
            await browser.close()

    if "challenge" in body.lower() and "cloudflare" in body.lower():
        raise PlannerExtractionError("Cloudflare challenge intercepted the page; bot-blocked")

    panel = parse_stats_text(body)
    stats = stats_from_panel(panel)
    stats.items = items if items else None
    stats.skills = skills if skills else None
    # Class-aware resolution parity with the JSON route (#18): the DOM scrape has
    # no class token, so pull just the class field from the JSON API and let
    # to_build_dict feed it to the collision-safe resolver (#79). None on any
    # failure keeps the DOM path usable when the JSON API is unavailable.
    stats.class_name = _class_from_json(url)
    return stats


_SLOT_KEYWORDS = (
    # Order matters — multi-word slots first so we don't mis-prefix-match.
    # Canonical names match kb.rules.{ONE_HANDED_WEAPONS, TWO_HANDED_WEAPONS, OFFHAND_TYPES}
    # so the validator can resolve weapon configs without an extra mapping.
    ("Two-Handed Sword", "TwoHandedSword"),
    ("Two-Handed Mace", "TwoHandedMace"),
    ("Two-Handed Axe", "TwoHandedAxe"),
    ("Two-Handed Scythe", "Scythe"),  # 2H scythe is just "Scythe" in rules
    ("Polearm", "Polearm"),
    ("Crossbow", "Crossbow"),
    ("Bow", "Bow"),
    ("Staff", "Staff"),
    ("Wand", "Wand"),
    ("Dagger", "Dagger"),
    ("Sword", "Sword"),
    ("Mace", "Mace"),
    ("Axe", "Axe"),
    ("Scythe", "Scythe"),
    ("Flail", "Flail"),
    ("Shield", "Shield"),
    ("Quiver", "Quiver"),
    ("Focus", "Focus"),
    ("Talisman", "Talisman"),
    ("Chest Armor", "Chest"),
    ("Helm", "Helm"),
    ("Gloves", "Gloves"),
    ("Pants", "Pants"),
    ("Boots", "Boots"),
    ("Amulet", "Amulet"),
    ("Ring", "Ring"),
)


_RARITY_WORDS = ("Mythic", "Unique", "Legendary", "Rare", "Magic", "Common")


def _parse_gear_slot_text(txt: str) -> dict | None:
    """Maxroll renders gear slots in two flavors depending on variant view:
      with pipe:  'Heir of Perdition | Mythic Unique Helm'
      no pipe:    'Anger Management Legendary Helm'

    In both cases the trailing tokens are 'RarityPrefix [More] SlotType' and the
    leading tokens are the item name. Strategy: find the longest matching
    slot keyword anywhere in the text, then strip rarity words + the slot
    keyword from what's left to get the item name.
    """
    cleaned = txt.replace("\n", " ").strip()
    if not cleaned:
        return None
    # Pipe-separated form: item_name | rest
    if "|" in cleaned:
        parts = [p.strip() for p in cleaned.split("|", 1)]
        if len(parts) >= 2 and parts[0]:
            item_name, slot_label = parts[0], parts[1]
            for needle, canonical in _SLOT_KEYWORDS:
                if needle.lower() in slot_label.lower():
                    return {"slot": canonical, "name": item_name}
            # Fallback: last word of slot_label
            last = slot_label.split()[-1] if slot_label else ""
            return {"slot": last, "name": item_name}

    # No-pipe form: scan for trailing slot keyword, strip rarity + slot
    # to recover item name.
    lower = cleaned.lower()
    for needle, canonical in _SLOT_KEYWORDS:
        idx = lower.rfind(needle.lower())
        if idx < 0:
            continue
        # Check the keyword is at end (or only followed by whitespace)
        tail = cleaned[idx + len(needle):].strip()
        if tail:
            continue
        # Item name is everything before the slot, minus any rarity prefix.
        prefix = cleaned[:idx].strip()
        # Strip trailing rarity word(s)
        words = prefix.split()
        while words and words[-1] in _RARITY_WORDS:
            words.pop()
        item_name = " ".join(words).strip()
        if item_name:
            return {"slot": canonical, "name": item_name}
    # Last-resort fallback
    return {"slot": "", "name": cleaned}


def extract_planner_stats(url: str, timeout_s: float = 45.0) -> PlannerStats:
    """Sync wrapper around the async extractor."""
    return asyncio.run(_extract_async(url, timeout_s=timeout_s))
