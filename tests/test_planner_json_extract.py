"""JSON-API planner extraction (synthetic payloads — no network)."""

from __future__ import annotations

from kb.planners.maxroll import PlannerStats


def _stats(**kw):
    base = dict(
        base_weapon_damage=0.0, main_stat_value=0.0, additive_pct=0.0,
        multiplicative_globals_pct=[], crit_chance_pct=0.0, crit_damage_pct=0.0,
        vulnerable_damage_pct=0.0, overpower_damage_pct=0.0,
        attack_speed_bonus_pct=0.0, attack_power=0.0, main_stat_name=None,
        items=[], skills=[], talisman_charms=[],
    )
    base.update(kw)
    return PlannerStats(**base)


def test_merge_json_overlays_tempers_and_charms():
    """The extractor upgrade (issue #44): JSON fields overlay the DOM
    extraction — tempers/affixes per slot, charms/skills wholesale; DOM
    keeps its aspect mapping; unmatched JSON items append, never drop."""
    from kb.scrape.maxroll_guide import merge_json_into_extracted

    dom = _stats(items=[
        {"slot": "Helm", "item_id": "Helm_X", "aspect_id": None,
         "affixes": [], "tempers": [], "gems": []},
        {"slot": "Chest", "item_id": "_aspect:Something",
         "aspect_id": "legendary_y", "affixes": [], "tempers": [], "gems": []},
        {"slot": "Helm2H", "item_id": "Some_Unique", "aspect_id": None,
         "affixes": [], "tempers": [], "gems": []},
    ])
    js = _stats(
        items=[
            {"slot": "Helm", "id": "Helm_X",
             "explicits": [{"id": "AffixA", "values": [10], "greater": True}],
             "tempers": [{"id": "TemperB", "values": [0.3]}], "sockets": ["Gem1"]},
            {"slot": "Boots", "id": "Boots_Z", "explicits": [], "tempers": [
                {"id": "TemperC", "values": []}], "sockets": []},
        ],
        talisman_charms=["Talisman_Charm_Set_Q_01"],
        skills=["SkillA"],
    )
    out = merge_json_into_extracted(dom, js)
    # PR #50 review KILL regression: merged items must keep the
    # PlannerStats key shape (id/explicits/tempers/sockets) that
    # to_build_dict consumes — NOT pre-converted Build-dict keys
    helm = next(i for i in out.items if i["slot"] == "Helm")
    assert helm["id"] == "Helm_X"
    assert helm["tempers"] == [{"id": "TemperB", "values": [0.3]}]
    assert helm["explicits"][0]["id"] == "AffixA" and helm["explicits"][0]["greater"]
    # DOM aspect-callout leftovers are dropped as redundant (the JSON
    # path resolves imprints by nid); non-aspect DOM leftovers survive
    assert not any(i["slot"] == "Chest" for i in out.items)
    assert any(i.get("item_id") == "Some_Unique" for i in out.items)
    boots = next(i for i in out.items if i["slot"] == "Boots")
    assert boots["tempers"][0]["id"] == "TemperC"  # appended, not dropped
    assert out.talisman_charms == ["Talisman_Charm_Set_Q_01"]
    assert out.skills == ["SkillA"]


def test_merge_routes_seal_and_to_build_dict_lands_affixes():
    """End-to-end through to_build_dict (the layer the first draft broke):
    explicits land as Build affixes with values; the seal's explicits route
    to talisman_seal, not the item walk."""
    from kb.scrape.maxroll_guide import merge_json_into_extracted

    dom = _stats(items=[])
    js = _stats(items=[
        {"slot": "Helm", "id": "Helm_X",
         "explicits": [{"id": "AffixA", "values": [42]}],
         "tempers": [], "sockets": []},
        {"slot": "Talisman_Seal", "id": "Seal_Y",
         "explicits": [{"id": "SealAffixZ", "values": [3]}],
         "tempers": [], "sockets": []},
    ])
    out = merge_json_into_extracted(dom, js)
    body = out.to_build_dict(class_name="Barbarian")
    helm = next(i for i in body["items"] if i["slot"] == "Helm")
    assert helm["affixes"] == [{"id": "AffixA", "values": [42]}]
    assert body["talisman_seal"] == [{"affix_id": "SealAffixZ", "values": [3]}]
    assert not any(i["slot"] == "Talisman_Seal" for i in body["items"])


def test_json_extractor_filters_to_the_profile_pool():
    """The pre-existing pool bug (issue #44): data.items is a POOL shared
    by all profiles; profile.items maps slot->pool index. Walking the pool
    wholesale merged 10 profiles' gear (224 items) into one build."""
    import kb.planners.maxroll as pm

    payload = {
        "name": "B", "class": "Barbarian",
        "data": {
            "items": {
                "100": {"id": "Helm_A", "tempered": [], "explicits": []},
                "101": {"id": "Helm_B_OTHER_PROFILE", "tempered": [], "explicits": []},
            },
            "profiles": [
                {"name": "P1", "items": {"4": 100}, "skillTree": {}, "skillBar": [], "paragon": {}},
            ],
        },
    }
    orig = pm.fetch_planner_json
    pm.fetch_planner_json = lambda pid, timeout_s=15.0: payload
    try:
        stats = pm.extract_planner_via_json("https://maxroll.gg/d4/planner/test123", 0)
    finally:
        pm.fetch_planner_json = orig
    ids = [i["id"] for i in stats.items]
    assert ids == ["Helm_A"]  # the other profile's helm must NOT leak in


def test_resolve_entries_handles_both_id_and_nid_shapes():
    """Schema-resilience regression for the silent LoH-3.0 drift: planner
    explicits/aspects arrive EITHER as {id: affix_id, values} (newer planners)
    OR {nid: N, values} (legacy - 6/8 current meta planners). _resolve_entries
    must handle BOTH; the old nid-only resolver silently dropped every id-shaped
    explicit -> empty affixes -> the cold-start build read as near-zero."""
    from kb.planners.maxroll import _resolve_entries

    # id shape passes through directly (the id IS the catalog affix_id) - needs
    # NO catalog (lazy index), so this half runs even in catalog-less CI
    out = _resolve_entries([{"id": "CoreStat_Intelligence", "values": [63]}])
    assert out == [{"affix_id": "CoreStat_Intelligence", "values": [63],
                    "greater": False, "upgrade": None}]
    # entries with neither key drop quietly (no crash, no catalog)
    assert _resolve_entries([{"values": [1]}]) == []
    assert _resolve_entries([]) == []

    # nid shape resolves via the catalog index - skip when the Maxroll data file
    # isn't synced (CI), matching the rest of the catalog-dependent suite
    from kb.sync_maxroll import DATA_PATH
    if DATA_PATH.exists():
        from kb.planners.maxroll import _build_nid_index
        idx = _build_nid_index()
        nid, aid = next(iter(idx.items()))
        out2 = _resolve_entries([{"nid": nid, "values": [1]}])
        assert out2 and out2[0]["affix_id"] == aid
