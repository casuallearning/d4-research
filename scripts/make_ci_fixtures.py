"""Generate the committed CI fixture subset from the local real data.

CI has neither the gitignored d4data clone (vendor/d4data, ~400 MB of datamined
game files) nor the scraped Maxroll catalog (data/maxroll/data.min.json, ~12 MB,
personal-use). So the data-gated tests all skipped there — a growing blind spot
that shipped two bugs (the reprice sentinel in PR #74, the catalog hard-fail in
PR #83). This script reads the real local data and writes a MINIMAL, curated
snapshot to tests/fixtures/ containing exactly the files/entries the tests that
pin SPECIFIC targets touch, so those tests execute in CI. Census, whole-graph
(build_effect_graph), and git-history tests need the full corpus / two versions
and stay local-only — they self-skip via have_full_d4data() / catalog_is_subset().

Run locally after a d4data pull or a `python -m kb.sync_maxroll` sync:

    python scripts/make_ci_fixtures.py

Provenance / licensing: the emitted subset is a small derived excerpt kept only
for CI. Regenerate from source; do not treat as canonical. See
tests/fixtures/README.md.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from kb.db import REPO_ROOT

GBID_REL = "json/GBID.json"

# --- Sources (the REAL local data, never the fixture) ---
D4DATA_SRC = REPO_ROOT / "vendor" / "d4data"
CATALOG_SRC = REPO_ROOT / "data" / "maxroll" / "data.min.json"
SPECS_DIR = REPO_ROOT / "kb" / "builds" / "specs"

# --- Destinations ---
FIX_ROOT = REPO_ROOT / "tests" / "fixtures"
D4_DEST = FIX_ROOT / "d4data_subset"
CAT_DEST = FIX_ROOT / "maxroll_subset"
D4_MARKER = ".d4data_fixture_subset"
CAT_MARKER = ".maxroll_fixture_subset"

META = "json/base/meta"

# --- Banished-era calibration fixture (immutable historical snapshot) ---
# The pre-3.1.0 vendor ref whose d4data reproduces the era decomposition of the
# archived Banished-era spec. VERIFIED to predate the 3.1.0 OP triple-nerf: Heir
# (Helm_Unique_Generic_004) szAttributeFormula 80 (live: 15), Overpower_Power
# SF_6 tMaxStackCount 20 (live: 14), Tidal (legendary_necro_109) `2+(rank-1)`
# (live: `(rank-1)*1`). Unlike d4data_subset this is a FROZEN git ref, not a
# snapshot of live data, so it has no staleness/drift guard — it can't go stale.
ERA_DEST = FIX_ROOT / "d4data_banished_era"
ERA_REF = "8dac42148f"  # DiabloTools/d4data @ 3.0.4.72271
ERA_SPEC = "phil_ww_barb_2026-05_banished_era"

# ---------------------------------------------------------------------------
# d4data subset — exact files the named-file tests parse (no build_effect_graph)
# ---------------------------------------------------------------------------

# Whole GameBalance formula tables. AttributeFormulas + PowerFormulaTables also
# back test_graph_evaluate::test_corpus_coverage (needs the COMPLETE table).
GAMEBALANCE_FILES = [
    f"{META}/GameBalance/AttributeFormulas.gam.json",
    f"{META}/GameBalance/PowerFormulaTables.gam.json",
    f"{META}/GameBalance/DataAttributes.gam.json",
    f"{META}/GameBalance/TemperedItemLabelGroups.gam.json",
]

# d4data root reference files (attributes.json: assign_bucket names).
ROOT_FILES = [
    "attributes.json",
]

# GBID.json is a 1.1 MB name-resolution table; the only test that pins it (and
# executes on the subset) reads group 56 (the skill-tag registry), so ship just
# that group (~27 KB). Add group ids here if a fixturable test needs another.
GBID_KEEP_GROUPS = ["56"]

# Named Affix files pinned by parse_affix_file tests.
AFFIX_FILES = [
    "Talisman_Charm_Affix_Amulet_Unique_Generic_101",
    "Tempered_Generic_Overpower_DamagePerStack_Tier1",
    "CoreStat_StrengthPercent",
    "legendary_paladin_031",
    "legendary_barb_005_x2",
    # Boulder's dual-source Affix_Value cross-ref target (loop2 #15): payload 10
    # resolves `Affix_Value_1#Amulet_Unique_Druid_100` through this affix, so the
    # real-Boulder evaluability test runs in CI against the fixture.
    "Amulet_Unique_Druid_100",
]

# Named Power files pinned by parse_power_file / engine / stackpair tests.
POWER_FILES = [
    "Barbarian_Whirlwind",
    "Barbarian_Rend",
    "Barbarian_HammeroftheAncients",
    "Paladin_Sub_Judgement",
    "Paladin_Oath_Judgement",
    "Paladin_Impale",
    "Paladin_HolyShock_Aura",
    "X1_Sorcerer_Familiar",
    "Warlock_Demon_Wall",
    "legendary_barb_005_x2",
    "Overpower_Power",
    "Spiritborn_Gorilla_Passive",
    "Talisman_SetPower_Barb01_03",
    # loop2 #15: the marquee mod-flag + ternary + affix-cross-ref payload. Its
    # SF_0 carries `Mod.Shapeshift_Default ? SF_15 : 0` and payload 10 pulls
    # Affix_Value_1#Amulet_Unique_Druid_100 — the real-Boulder evaluability test.
    "Druid_Boulder",
    # loop2 #16 clear-time shape extraction (test_graph_power_shape fixtures): Bash
    # is the type-0 single-target melee (radius 1 → single), the discriminator vs
    # Hammer of the Ancients (radius 1.5 → cleave) INSIDE targeting type 0; Call of
    # the Ancients is a type-7 self-buff ultimate (declares no damage area → shape
    # None) carrying a real cooldown [data].
    "Barbarian_Bash",
    "Barbarian_CalloftheAncients",
]

# scan_legendary_conversions asserts an exact count (8) over the whole
# Paragon_*_Legendary_* glob, so the full (small) set must ship.
POWER_GLOBS = ["Paragon_*_Legendary_*.pow.json"]


# ---------------------------------------------------------------------------
# Whole-graph decompose surface — the files build_effect_graph / decompose_build
# READ for the two committed Barb specs. These loaders glob-iterate the tree,
# but a build's decomposition only touches the files its loadout references
# (+ their granted powers, the imprint-doubling Aspect codex, the Sescheron set
# tiers, and the sno_name/incoming_refs reference tables). With the injectable
# data-root seam (this loop) the whole-graph tests resolve the fixture, so
# shipping exactly that surface lets them run in CI instead of self-skipping.
# Multi-class census (meta_build_validation across 8 classes) and the optimizer
# scans (chassis, magnitude score_nuclei neighbourhoods) still need the full
# corpus and stay local-only — see tests/conftest.py.
# ---------------------------------------------------------------------------
WHOLEGRAPH_SPECS = ["phil_ww_barb", "phil_ww_barb_2026-05_banished_era"]

# collect_set_tiers() globs Talisman_SetPower_*; both specs run Sescheron
# (Barb01). Ship the whole tier family so the 5pc capstone (x7.00) resolves.
WHOLEGRAPH_SET_PREFIXES = ["Talisman_SetPower_Barb01_"]

# powers stack_system() reads by name in the decompose/engine path, outside any
# class-prefix glob.
WHOLEGRAPH_EXTRA_POWERS = ["Overpower_Power"]

# SNO groups sno_name() resolves in the decompose path: items.py 73 (Item) /
# 104 (Affix), scorer.py 29 (Power), talisman.py 109 (SetItemBonus). CoreTOC is
# 43 MB whole; these four groups are ~1.2 MB. incomingSnoReferences (51 MB) is
# pruned to the __snoID__s of the shipped affix/power files (the only keys
# collect_set_tiers / carrying_items query for these builds).
CORETOC_REL = "json/base/CoreTOC.dat.json"
CORETOC_KEEP_GROUPS = ["29", "73", "104", "109"]
INCOMING_REFS_REL = "json/incomingSnoReferences.json"

# SetItemBonus (SNO group 109) is sparse-excluded from the working tree, so the
# piece-count gates live only in the vendor git. Materialise the whole group
# (46 files, ~54 KB) into the fixture so setbonus.required_pieces() resolves
# WITHOUT a git clone (CI has neither the clone nor the giant refs).
SETITEMBONUS_SUBDIR = f"{META}/SetItemBonus"

_GRANT_RE = re.compile(
    r'"snoPassivePower"\s*:\s*\{[^}]*?"name"\s*:\s*"([^"]+)"'
)


def _spec_tokens() -> set[str]:
    """Every string appearing in the whole-graph build specs — a superset of
    item_id / affix_id / aspect_id / temper references."""
    ids: set[str] = set()

    def walk(node):
        if isinstance(node, str):
            ids.add(node)
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for name in WHOLEGRAPH_SPECS:
        walk(json.loads((SPECS_DIR / f"{name}.json").read_text()))
    return ids


def wholegraph_affix_power() -> tuple[list[str], list[str]]:
    """(affix_stems, power_stems) the two specs' decomposition touches:
    spec-referenced affix/power files, their snoPassivePower grants, the named
    extra powers, and the Sescheron set-tier family. Deterministic (sorted)."""
    affix_dir = D4DATA_SRC / META / "Affix"
    power_dir = D4DATA_SRC / META / "Power"
    toks = _spec_tokens()
    affixes = {t for t in toks if (affix_dir / f"{t}.aff.json").exists()}
    powers = {t for t in toks if (power_dir / f"{t}.pow.json").exists()}
    for a in list(affixes):
        for g in _GRANT_RE.findall((affix_dir / f"{a}.aff.json").read_text()):
            if (power_dir / f"{g}.pow.json").exists():
                powers.add(g)
    powers.update(WHOLEGRAPH_EXTRA_POWERS)
    for pref in WHOLEGRAPH_SET_PREFIXES:
        for p in affix_dir.glob(f"{pref}*.aff.json"):
            affixes.add(p.name.removesuffix(".aff.json"))
        for p in power_dir.glob(f"{pref}*.pow.json"):
            powers.add(p.name.removesuffix(".pow.json"))
    return sorted(affixes), sorted(powers)


def wholegraph_aspect_relpaths(affix_stems: list[str]) -> list[str]:
    """Aspect codex files whose snoAffix TARGETS a shipped affix — drives
    descshapes.imprint_doubling_applies (the 2H x2 on rolled aspects, e.g.
    Tidal 3->6). Resolved by target, not filename (PR #40)."""
    wanted = set(affix_stems)
    out: list[str] = []
    for path in sorted((D4DATA_SRC / META / "Aspect").glob("*.asp.json")):
        try:
            target = json.loads(path.read_text()).get("snoAffix")
        except (json.JSONDecodeError, OSError):
            continue
        if isinstance(target, dict) and target.get("name") in wanted:
            out.append(f"{META}/Aspect/{path.name}")
    return out


def wholegraph_snoids() -> list[int]:
    """__snoID__ of every shipped affix + power file — the keys the
    incomingSnoReferences slice must keep (collect_set_tiers / carrying_items
    only ever query these for the shipped builds)."""
    affix_dir = D4DATA_SRC / META / "Affix"
    power_dir = D4DATA_SRC / META / "Power"
    affixes, powers = wholegraph_affix_power()
    snoids: set[int] = set()
    for a in affixes:
        sid = json.loads((affix_dir / f"{a}.aff.json").read_text()).get("__snoID__")
        if sid is not None:
            snoids.add(sid)
    for p in powers:
        sid = json.loads((power_dir / f"{p}.pow.json").read_text()).get("__snoID__")
        if sid is not None:
            snoids.add(sid)
    return sorted(snoids)


def coretoc_slice(full: dict) -> dict:
    """CoreTOC pruned to the sno groups sno_name() resolves (deterministic)."""
    return {g: full[g] for g in CORETOC_KEEP_GROUPS if g in full}


def incoming_refs_slice(full: dict, snoids: list[int]) -> dict:
    """incomingSnoReferences pruned to the shipped files' snos (deterministic:
    keyed by ascending sno)."""
    return {str(s): full[str(s)] for s in sorted(snoids) if str(s) in full}


def setitembonus_from_git() -> dict[str, str]:
    """{repo_relpath: file_content} for every group-109 *.set.json, read from
    the vendor git HEAD (the dir is sparse-excluded from the working tree).
    Deterministic (sorted by path)."""
    listing = subprocess.run(
        ["git", "-C", str(D4DATA_SRC), "ls-files", "-z", f"{SETITEMBONUS_SUBDIR}/"],
        capture_output=True, text=True, check=True,
    ).stdout
    out: dict[str, str] = {}
    for rp in sorted(p for p in listing.split("\0") if p.endswith(".set.json")):
        out[rp] = subprocess.run(
            ["git", "-C", str(D4DATA_SRC), "show", f"HEAD:{rp}"],
            capture_output=True, text=True, check=True,
        ).stdout
    return out


def vendor_sha() -> str:
    """HEAD of the real vendor/d4data clone — stamped into the marker so a stale
    fixture is traceable to the exact source it was generated from."""
    try:
        out = subprocess.run(
            ["git", "-C", str(D4DATA_SRC), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def gbid_slice(full: dict) -> dict:
    """GBID pruned to the group(s) a fixturable test pins (deterministic)."""
    return {g: full[g] for g in GBID_KEEP_GROUPS if g in full}


def d4data_copied_relpaths() -> list[str]:
    """Byte-for-byte-copied fixture files (working-tree sources), relative to
    the d4data root. Single source of truth shared by the generator and the
    drift test so the two can never disagree on what belongs. Excludes the
    DERIVED files (pruned GBID/CoreTOC/incomingSnoRefs) and the git-sourced
    SetItemBonus — those are checked separately by the drift test."""
    rels = list(GAMEBALANCE_FILES) + list(ROOT_FILES)
    rels += [f"{META}/Affix/{name}.aff.json" for name in AFFIX_FILES]
    rels += [f"{META}/Power/{name}.pow.json" for name in POWER_FILES]
    for pattern in POWER_GLOBS:
        rels += [
            f"{META}/Power/{src.name}"
            for src in sorted((D4DATA_SRC / META / "Power").glob(pattern))
        ]
    # whole-graph decompose surface (spec-referenced + grants + set tiers + the
    # imprint-doubling Aspect codex) — all working-tree byte-copies.
    affixes, powers = wholegraph_affix_power()
    rels += [f"{META}/Affix/{name}.aff.json" for name in affixes]
    rels += [f"{META}/Power/{name}.pow.json" for name in powers]
    rels += wholegraph_aspect_relpaths(affixes)
    return sorted(set(rels))


def setitembonus_committed_relpaths() -> list[str]:
    """Group-109 *.set.json paths shipped in the fixture (git-sourced)."""
    return sorted(setitembonus_from_git())


def d4data_derived_relpaths() -> list[str]:
    """Fixture files that are NOT byte-copies of a working-tree source: the
    pruned GBID/CoreTOC/incomingSnoReferences slices and the git-materialised
    SetItemBonus group. The drift test validates each against a fresh
    regeneration rather than a byte-compare to a working-tree file."""
    return sorted(
        [GBID_REL, CORETOC_REL, INCOMING_REFS_REL]
        + setitembonus_committed_relpaths()
    )


def _copy(rel: str) -> int:
    src = D4DATA_SRC / rel
    if not src.exists():
        print(f"  WARN missing source: {rel}")
        return 0
    dest = D4_DEST / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return src.stat().st_size


def build_d4data_subset() -> None:
    if D4_DEST.exists():
        shutil.rmtree(D4_DEST)
    D4_DEST.mkdir(parents=True)
    total = 0
    n = 0
    for rel in d4data_copied_relpaths():
        b = _copy(rel)
        total += b
        n += 1 if b else 0
    # GBID.json pruned to the group(s) a fixturable test pins.
    gbid_src = D4DATA_SRC / GBID_REL
    if gbid_src.exists():
        gbid_dest = D4_DEST / GBID_REL
        gbid_dest.parent.mkdir(parents=True, exist_ok=True)
        gbid_dest.write_text(
            json.dumps(gbid_slice(json.loads(gbid_src.read_text())), separators=(",", ":"))
        )
        total += gbid_dest.stat().st_size
        n += 1
    # CoreTOC.dat.json pruned to the sno groups the decompose path resolves.
    coretoc_src = D4DATA_SRC / CORETOC_REL
    if coretoc_src.exists():
        coretoc_dest = D4_DEST / CORETOC_REL
        coretoc_dest.parent.mkdir(parents=True, exist_ok=True)
        coretoc_dest.write_text(
            json.dumps(coretoc_slice(json.loads(coretoc_src.read_text())),
                       separators=(",", ":"))
        )
        total += coretoc_dest.stat().st_size
        n += 1
    # incomingSnoReferences.json pruned to the shipped files' snos.
    inc_src = D4DATA_SRC / INCOMING_REFS_REL
    if inc_src.exists():
        inc_dest = D4_DEST / INCOMING_REFS_REL
        inc_dest.parent.mkdir(parents=True, exist_ok=True)
        inc_dest.write_text(
            json.dumps(
                incoming_refs_slice(json.loads(inc_src.read_text()), wholegraph_snoids()),
                separators=(",", ":"),
            )
        )
        total += inc_dest.stat().st_size
        n += 1
    # SetItemBonus group 109 materialised from the vendor git (sparse-excluded
    # from the working tree) so setbonus.required_pieces() needs no git clone.
    for repo_rel, content in setitembonus_from_git().items():
        dest = D4_DEST / repo_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)
        total += dest.stat().st_size
        n += 1
    (D4_DEST / D4_MARKER).write_text(
        "Curated CI fixture subset of vendor/d4data — NOT the full corpus.\n"
        f"source: DiabloTools/d4data @ {vendor_sha()}\n"
        "Regenerate with `python scripts/make_ci_fixtures.py`.\n"
    )
    print(f"d4data subset: {n} files, {total/1024:.0f} KB -> {D4_DEST.relative_to(REPO_ROOT)}")


# ---------------------------------------------------------------------------
# Maxroll catalog subset — structural tables + entries the tests reference
# ---------------------------------------------------------------------------

# Small structural/formula tables kept WHOLE (game constants the sim reads via
# mc._data().get(...); most are tiny, and pruning them buys little while risking
# the graceful-degradation paths). The three BULK keys (items/affixes/skills)
# are pruned to a referenced set instead.
CATALOG_KEEP_WHOLE = [
    "version",
    "classes",
    "skillTrees",
    "skillTags",
    "skillCategories",
    "paragonBoards",
    "paragonNodes",
    "paragonGlyphs",
    "paragonGlyphAffixes",
    "paragonThresholds",
    "paragonBudget",
    "powerTables",
    "attributeFormulas",
    "attributeDescriptions",
    "attributes",
    "itemTypes",
    "itemRequirements",
    "itemSets",
    "levelScaling",
    "worldTiers",
    "stones",
    "vampiricPowers",
    "vampiricPowerMap",
    "mercenaries",
    "temperingRecipes",
    "temperingGroups",
    "buffItems",
    "rareNames",
    "uiStrings",
    "heroDetails",
    "remap",
    "warPlans",
    "icons",
]

# BULK keys pruned to (referenced-by-specs ∪ allowlist).
CATALOG_BULK = ["items", "affixes", "skills", "oldAffixes"]

# Entries pinned by name in the fixturable catalog tests (inventory §2).
CATALOG_ALLOWLIST = {
    "affixes": [
        "legendary_paladin_031",
        "Talisman_SetPower_Pala01_02",
        "Talisman_SetPower_Pala02_03",
        "Talisman_SealAffix_Normal_Malice_01",
        "Talisman_SealAffix_Normal_Tenacity_01",
        "legendary_rogue_013",
        "1HShield_Unique_Necro_100",
        "1HFocus_Unique_Warlock_002",
        "Ring_Unique_Generic_103",
        "Talisman_Charm_Affix_Amulet_Unique_Generic_101",
        "Talisman_Charm_Affix_Amulet_Unique_Necro_100_x2",
        "Talisman_Charm_Unique_Amulet_Unique_Generic_101",
        "s2_temp_rogue_001",
        "legendary_necro_053",
        "legendary_barb_117",
        "Talisman_SetPower_Sorc03_03",
        "Talisman_SetPower_Sorc01_03",
        "Talisman_SetPower_Spirit04_03",
        # Sescheron (Barb01) tier descs — scan_set_tier_mults reads the escaped-x
        # capstone (2pc x2.20 / 5pc x7.00) from mc.affixes() desc; the specs
        # reference the CHARMS, not these set-power affixes, so pin them for the
        # whole-graph decompose set-scenario tests (pipeline loop2 #10).
        "Talisman_SetPower_Barb01_01",
        "Talisman_SetPower_Barb01_02",
        "Talisman_SetPower_Barb01_03",
    ],
    "skills": [
        "Paladin_Talent_Valor_07",
        "Spiritborn_Talent_Forest_3",
        "Barbarian_Rend",
        "Barbarian_Whirlwind",
        "Barbarian_HammeroftheAncients",
    ],
    "items": [],
}


def _referenced_ids_from_specs() -> set[str]:
    """Every string value appearing anywhere in a committed build spec — a
    superset of item_id / affix_id / aspect_id / gem / skill references. Cheap
    and field-name-agnostic; intersected with catalog keys per bulk table."""
    ids: set[str] = set()

    def walk(node):
        if isinstance(node, str):
            ids.add(node)
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for spec in sorted(SPECS_DIR.glob("*.json")):
        walk(json.loads(spec.read_text()))
    return ids


def catalog_slice(data: dict) -> dict:
    """Pure catalog slice (deterministic): structural tables whole, bulk tables
    pruned to referenced ∪ allowlist. Shared by the generator and drift test.

    The slice is flagged via the sibling .maxroll_fixture_subset marker file
    (kb.sync_maxroll.catalog_is_subset), not an in-payload key, so the JSON shape
    stays byte-identical to the real dump and no top-level iterator trips on it."""
    referenced = _referenced_ids_from_specs()
    out: dict = {}
    for key in CATALOG_KEEP_WHOLE:
        if key in data:
            out[key] = data[key]
    for key in CATALOG_BULK:
        table = data.get(key, {})
        keep = set(referenced) | set(CATALOG_ALLOWLIST.get(key, []))
        out[key] = {k: v for k, v in table.items() if k in keep}
    return out


def catalog_slice_bytes(data: dict) -> str:
    return json.dumps(catalog_slice(data), separators=(",", ":"))


def build_catalog_subset() -> None:
    data = json.loads(CATALOG_SRC.read_text())
    out = catalog_slice(data)
    CAT_DEST.mkdir(parents=True, exist_ok=True)
    dest = CAT_DEST / "data.min.json"
    dest.write_text(json.dumps(out, separators=(",", ":")))
    (CAT_DEST / CAT_MARKER).write_text(
        "Curated CI fixture slice of the Maxroll catalog — NOT the full dump.\n"
        f"source: Maxroll data.min.json version {data.get('version', 'unknown')}\n"
        "Structural tables kept whole; items/affixes/skills pruned to referenced.\n"
        "Regenerate with `python scripts/make_ci_fixtures.py`.\n"
    )
    kept = {k: len(out[k]) for k in CATALOG_BULK if isinstance(out.get(k), dict)}
    print(
        f"catalog subset: {dest.stat().st_size/1024:.0f} KB, bulk kept {kept} "
        f"-> {CAT_DEST.relative_to(REPO_ROOT)}"
    )


# ---------------------------------------------------------------------------
# Banished-era calibration fixture — the SAME whole-graph decompose surface as
# above, but for the archived Banished-era spec, read from the FROZEN pre-3.1.0
# vendor ref (ERA_REF). Points the restored calibration test (via the data-root
# seam) at era-vintage formulas so it certifies "the decomposition still
# reproduces the era data" (package x10.6) under CURRENT code. Immutable — built
# once from a git ref, so no drift guard. Regenerate only if ERA_REF changes:
#     python scripts/make_ci_fixtures.py --era
# ---------------------------------------------------------------------------
def _git_show(ref: str, repo_relpath: str) -> str | None:
    out = subprocess.run(
        ["git", "-C", str(D4DATA_SRC), "show", f"{ref}:{repo_relpath}"],
        capture_output=True, text=True,
    )
    return out.stdout if out.returncode == 0 else None


def _git_ls(ref: str, subdir: str) -> list[str]:
    out = subprocess.run(
        ["git", "-C", str(D4DATA_SRC), "ls-tree", "-r", "--name-only", ref, subdir],
        capture_output=True, text=True, check=True,
    )
    return [line for line in out.stdout.splitlines() if line]


def _era_spec_referenced(ref: str) -> tuple[list[str], list[str]]:
    """(affix_stems, power_stems) the Banished-era spec touches AT ERA_REF:
    spec-referenced files that exist at the ref, their snoPassivePower grants,
    Overpower_Power, and the Sescheron tier family."""
    aff_all = {
        Path(p).name.removesuffix(".aff.json")
        for p in _git_ls(ref, f"{META}/Affix")
        if p.endswith(".aff.json")
    }
    pow_all = {
        Path(p).name.removesuffix(".pow.json")
        for p in _git_ls(ref, f"{META}/Power")
        if p.endswith(".pow.json")
    }
    toks: set[str] = set()

    def walk(node):
        if isinstance(node, str):
            toks.add(node)
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(json.loads((SPECS_DIR / f"{ERA_SPEC}.json").read_text()))
    affixes = {t for t in toks if t in aff_all}
    powers = {t for t in toks if t in pow_all}
    for a in list(affixes):
        for g in _GRANT_RE.findall(_git_show(ref, f"{META}/Affix/{a}.aff.json") or ""):
            if g in pow_all:
                powers.add(g)
    powers.update(WHOLEGRAPH_EXTRA_POWERS)
    for pref in WHOLEGRAPH_SET_PREFIXES:
        affixes |= {n for n in aff_all if n.startswith(pref)}
        powers |= {n for n in pow_all if n.startswith(pref)}
    return sorted(affixes), sorted(powers)


def build_banished_era_fixture() -> None:
    if ERA_DEST.exists():
        shutil.rmtree(ERA_DEST)
    affixes, powers = _era_spec_referenced(ERA_REF)
    (ERA_DEST / META / "Affix").mkdir(parents=True)
    (ERA_DEST / META / "Power").mkdir(parents=True)
    (ERA_DEST / META / "GameBalance").mkdir(parents=True)
    (ERA_DEST / META / "Aspect").mkdir(parents=True)
    (ERA_DEST / META / "SetItemBonus").mkdir(parents=True)
    snoids: set[int] = set()
    n = 0

    def _write(sub: str, name: str, ext: str) -> None:
        nonlocal n
        content = _git_show(ERA_REF, f"{META}/{sub}/{name}.{ext}")
        if content is None:
            return
        (ERA_DEST / META / sub / f"{name}.{ext}").write_text(content)
        n += 1
        try:
            sid = json.loads(content).get("__snoID__")
            if sid is not None:
                snoids.add(sid)
        except json.JSONDecodeError:
            pass

    for a in affixes:
        _write("Affix", a, "aff.json")
    for p in powers:
        _write("Power", p, "pow.json")
    for gam in ("AttributeFormulas", "PowerFormulaTables", "DataAttributes",
                "TemperedItemLabelGroups"):
        c = _git_show(ERA_REF, f"{META}/GameBalance/{gam}.gam.json")
        if c:
            (ERA_DEST / META / "GameBalance" / f"{gam}.gam.json").write_text(c)
            n += 1
    attrs = _git_show(ERA_REF, "attributes.json")
    if attrs:
        (ERA_DEST / "attributes.json").write_text(attrs)
        n += 1
    # Aspect codex targeting the shipped affixes (2H imprint doubling).
    wanted = set(affixes)
    for ap in _git_ls(ERA_REF, f"{META}/Aspect"):
        if not ap.endswith(".asp.json"):
            continue
        c = _git_show(ERA_REF, ap)
        try:
            target = json.loads(c).get("snoAffix")
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(target, dict) and target.get("name") in wanted:
            (ERA_DEST / META / "Aspect" / Path(ap).name).write_text(c)
            n += 1
    # SetItemBonus group 109 at the era ref.
    for sp in _git_ls(ERA_REF, f"{META}/SetItemBonus"):
        if sp.endswith(".set.json"):
            c = _git_show(ERA_REF, sp)
            if c:
                (ERA_DEST / META / "SetItemBonus" / Path(sp).name).write_text(c)
                n += 1
    # CoreTOC + incomingSnoReferences slices at the era ref.
    ct = json.loads(_git_show(ERA_REF, CORETOC_REL))
    (ERA_DEST / "json" / "base").mkdir(parents=True, exist_ok=True)
    (ERA_DEST / CORETOC_REL).write_text(
        json.dumps(coretoc_slice(ct), separators=(",", ":"))
    )
    n += 1
    inc = json.loads(_git_show(ERA_REF, INCOMING_REFS_REL))
    (ERA_DEST / INCOMING_REFS_REL).write_text(
        json.dumps(incoming_refs_slice(inc, sorted(snoids)), separators=(",", ":"))
    )
    n += 1
    (ERA_DEST / D4_MARKER).write_text(
        "Immutable Banished-era CI fixture — pre-3.1.0 d4data for the calibration "
        "anchor.\n"
        f"source: DiabloTools/d4data @ {ERA_REF} (3.0.4.72271), whole-graph "
        f"decompose surface of {ERA_SPEC}.json.\n"
        "FROZEN historical git ref — no staleness guard. Rebuild only if ERA_REF "
        "changes: `python scripts/make_ci_fixtures.py --era`.\n"
    )
    print(f"banished-era fixture: {n} files -> {ERA_DEST.relative_to(REPO_ROOT)}")


def main(era: bool = False) -> None:
    if not D4DATA_SRC.exists():
        raise SystemExit(f"real d4data not found at {D4DATA_SRC} — clone it first")
    if era:
        build_banished_era_fixture()
        return
    if not CATALOG_SRC.exists():
        raise SystemExit(f"real catalog not found at {CATALOG_SRC} — sync it first")
    build_d4data_subset()
    build_catalog_subset()


if __name__ == "__main__":
    import sys

    main(era="--era" in sys.argv[1:])
