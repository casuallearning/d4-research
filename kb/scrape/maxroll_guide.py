"""Maxroll build-guide → artifacts pipeline.

The big finding: Maxroll guide pages embed their planner via `<a href="/d4/planner/<id>">`
links — typically multiple variants (Starter / Ancestral / Mythic / Push). Phase 10a
collapses to: extract those planner URLs from the guide, hand each one to our existing
planner extractor, write the resulting Build object as an `artifacts.kind='build'` row.

No structural HTML scraping of gear/skills/paragon needed — the planner extractor
already returns that structured data.
"""

from __future__ import annotations

import asyncio
import json
import re
from dataclasses import dataclass
from typing import Iterable

from selectolax.parser import HTMLParser


_PLANNER_HREF_PAT = re.compile(r"/d4/planner/([a-z0-9]+)(?:#(\d+))?", re.IGNORECASE)


@dataclass
class GuidePlannerLink:
    planner_id: str          # e.g. "w62gqj0v"
    variant_index: int | None  # None if no #N suffix; otherwise the variant number
    full_url: str            # absolute https://maxroll.gg/d4/planner/...


def extract_planner_urls(html: str) -> list[GuidePlannerLink]:
    """Find every embedded planner link in a Maxroll guide page's HTML.

    Deduplicates by (planner_id, variant_index). Returns absolute URLs so the
    extractor can fetch them directly.
    """
    seen: set[tuple[str, int | None]] = set()
    out: list[GuidePlannerLink] = []
    tree = HTMLParser(html)
    for a in tree.css("a[href]"):
        href = a.attributes.get("href") or ""
        m = _PLANNER_HREF_PAT.search(href)
        if not m:
            continue
        planner_id = m.group(1)
        variant_str = m.group(2)
        # Reject the index-page link "/d4/planner/builds" — that's not a build URL
        if planner_id == "builds":
            continue
        variant_idx = int(variant_str) if variant_str else None
        key = (planner_id, variant_idx)
        if key in seen:
            continue
        seen.add(key)
        absolute = href if href.startswith("http") else f"https://maxroll.gg{href}"
        out.append(GuidePlannerLink(planner_id=planner_id, variant_index=variant_idx, full_url=absolute))
    return out


def build_artifact_body(
    *,
    guide_url: str,
    guide_title: str | None,
    planner_link: GuidePlannerLink,
    extracted_build: dict,
) -> str:
    """Serialize the build into the JSON body we store in artifacts.body.

    Phase 9's proposer reads this back via json.loads and uses it as the
    Build template for retrieval and optimization.
    """
    # extracted_build is typically a PlannerStats dataclass. We want the artifact
    # body to be Build-shaped at the top level (so the proposer can deserialize
    # via Build.from_dict) AND keep the original stats accessible for the sim
    # path. Layout:
    #   { ...Build fields..., "stats": <PlannerStats dict>, "guide_url": ..., ... }
    if hasattr(extracted_build, "to_build_dict"):
        # PlannerStats — produce Build-shaped top level + stats nested
        build_dict = extracted_build.to_build_dict(class_name=_class_from_title(guide_title))
        from dataclasses import asdict
        stats_dict = asdict(extracted_build)
        payload = {
            **build_dict,
            "stats": stats_dict,
            "guide_url": guide_url,
            "guide_title": guide_title,
            "planner_url": planner_link.full_url,
            "variant_index": planner_link.variant_index,
        }
    elif hasattr(extracted_build, "__dataclass_fields__"):
        from dataclasses import asdict
        payload = {
            **asdict(extracted_build),
            "guide_url": guide_url,
            "guide_title": guide_title,
            "planner_url": planner_link.full_url,
            "variant_index": planner_link.variant_index,
        }
    elif isinstance(extracted_build, dict):
        payload = {
            **extracted_build,
            "guide_url": guide_url,
            "guide_title": guide_title,
            "planner_url": planner_link.full_url,
            "variant_index": planner_link.variant_index,
        }
    else:
        payload = {"build": extracted_build, "guide_url": guide_url}
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


# Class names appearing in Maxroll guide titles. Used to seed Build.class_
# when the planner DOM doesn't surface it directly.
_CLASS_NAMES = ("Barbarian", "Sorcerer", "Necromancer", "Druid", "Rogue",
                "Spiritborn", "Paladin", "Warlock")


def _class_from_title(title: str | None) -> str | None:
    if not title:
        return None
    for cls in _CLASS_NAMES:
        if cls.lower() in title.lower():
            return cls
    return None


def artifact_name_for(
    *,
    guide_title: str | None,
    planner_link: GuidePlannerLink,
    fallback: str,
) -> str:
    """Generate a human-friendly artifact name like 'WW Barb Endgame (Variant 2)'."""
    base = guide_title or fallback
    if planner_link.variant_index is not None:
        return f"{base} (Variant {planner_link.variant_index})"
    return base


async def fetch_guide_html(url: str) -> str:
    """Render a Maxroll guide page in Playwright (the guides are SPAs)."""
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        )
        BLOCKED = ["googletagmanager", "doubleclick", "intergient", "pwxyz", "adsystem"]

        async def _maybe_block(route):
            url = route.request.url
            if any(b in url for b in BLOCKED):
                await route.abort()
            else:
                await route.continue_()

        await ctx.route("**/*", _maybe_block)
        page = await ctx.new_page()
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            # Wait for the headline first (cheap signal that the React shell
            # mounted), then specifically wait for at least one planner anchor
            # (the actual data we care about — the Equipment/Skills sections
            # are lazy-rendered and appear later than the page chrome).
            try:
                await page.wait_for_selector("h1, h2", timeout=15000)
            except Exception:
                pass
            try:
                await page.wait_for_selector('a[href*="/d4/planner/"]', timeout=15000)
            except Exception:
                # Fall through with whatever HTML we have — extractor will report
                # planner_count=0 cleanly if there really are no planner links.
                pass
            # Small settle delay for late React renders.
            await asyncio.sleep(2)
            html = await page.content()
        finally:
            await browser.close()
    return html


def discover_h1_title(html: str) -> str | None:
    tree = HTMLParser(html)
    h1 = tree.css_first("h1")
    if h1:
        return h1.text(strip=True)
    return None


def merge_json_into_extracted(extracted, json_stats):
    """Overlay JSON-API fields onto the DOM extraction (both PlannerStats).
    JSON wins for tempers/explicits(affixes)/charms/skills/skill-tree/
    paragon; DOM keeps aspect display-name mapping and anything JSON lacks.
    Items matched by slot; unmatched JSON items appended (never dropped)."""
    # KEY SCHEMA (PR #50 review KILL): items must carry the keys
    # PlannerStats.to_build_dict consumes — explicits/tempers/sockets/id.
    # The first draft wrote Build-dict keys (affixes/gems/item_id) one
    # layer too early; every artifact landed with empty affixes.
    dom_items = {it.get("slot"): it for it in (extracted.items or [])}
    seal_affixes: list[dict] = []
    out_items: list[dict] = []
    for jit in json_stats.items or []:
        slot = jit.get("slot")
        if slot == "Talisman_Seal":
            # seal explicits route to talisman_seal, not the item walk
            seal_affixes = [
                {"affix_id": e.get("id"), "values": e.get("values") or []}
                for e in (jit.get("explicits") or [])
                if isinstance(e, dict) and e.get("id")
            ]
            continue
        dom = dom_items.pop(slot, None) or {}
        merged = dict(jit)  # JSON is authoritative for ids/explicits/tempers
        if not merged.get("aspect_id") and dom.get("aspect_id"):
            merged["aspect_id"] = dom["aspect_id"]  # DOM display-name fallback
        out_items.append(merged)
    # DOM-only leftovers: aspect display-callouts ('_aspect:...') are
    # redundant once the JSON path resolves imprints by nid — dropping
    # them prevents slot-duplicate double counting (PR #50 review).
    # Non-aspect leftovers survive.
    out_items.extend(
        it for it in dom_items.values()
        if not str(it.get("item_id") or "").startswith("_aspect:")
        and it.get("slot") not in ("Ring", "TwoHandedMace", "TwoHandedSword",
                                   "Sword", "Polearm", "Amulet")
    )
    extracted.items = out_items
    # Carry the planner's class from the JSON overlay onto the DOM base so
    # to_build_dict can disambiguate display-name collisions even when no
    # explicit class arg is threaded through.
    if getattr(json_stats, "class_name", None) and not getattr(
        extracted, "class_name", None
    ):
        extracted.class_name = json_stats.class_name
    if seal_affixes:
        extracted.talisman_seal = seal_affixes
    if json_stats.talisman_charms:
        extracted.talisman_charms = list(json_stats.talisman_charms)
    if json_stats.skills:
        extracted.skills = list(json_stats.skills)
    if json_stats.profile_skill_tree_data:
        extracted.profile_skill_tree_data = dict(json_stats.profile_skill_tree_data)
    if json_stats.profile_paragon_data:
        extracted.profile_paragon_data = list(json_stats.profile_paragon_data)
    return extracted


async def ingest_guide(
    guide_url: str,
    *,
    conn=None,
    patch_id: str | None = None,
) -> dict:
    """End-to-end: fetch a Maxroll guide, extract every embedded planner URL,
    pull each variant via the existing planner extractor, write each as an
    `artifacts.kind='build'` row.

    Returns: {guide_url, guide_title, sources_written, artifacts_written, errors}
    """
    from ..db import connect, DEFAULT_DB
    from ..planners.maxroll import _extract_async as extract_planner
    from ..sources import add_source
    from ..writer import upsert_build_artifact

    if conn is None:
        conn = connect(DEFAULT_DB)
    errors: list[str] = []
    artifact_ids: list[int] = []

    from .watchdog import inspect_guide_extraction, inspect_planner_extraction

    shape_warnings: list[dict] = []

    html = await fetch_guide_html(guide_url)
    title = discover_h1_title(html)
    links = extract_planner_urls(html)
    shape_warnings.extend(inspect_guide_extraction(links, html=html))
    if not links:
        errors.append(f"no planner URLs found in {guide_url}")
        return {
            "guide_url": guide_url,
            "guide_title": title,
            "planner_count": 0,
            "artifacts_written": 0,
            "errors": errors,
            "shape_warnings": shape_warnings,
        }

    source_id = add_source(conn, url=guide_url, raw_text=html, source_type="maxroll_guide")

    for link in links:
        try:
            extracted = await extract_planner(link.full_url)
        except Exception as e:
            errors.append(f"extract failed for {link.full_url}: {e}")
            continue
        # JSON-API enrichment (issue #44 extractor upgrade): the DOM path
        # captures item identities + aspects but NOT tempers/explicits/
        # charms/skill-tree/paragon — the planner JSON has all of them
        # (probe: the WW guide planner carries 140 tempered + 206 explicit
        # entries the artifacts were missing). JSON wins for those fields;
        # failures are reported and the DOM result still writes.
        try:
            from ..planners.maxroll import extract_planner_via_json

            frag = (link.full_url.split("#", 1) + [""])[1]
            profile_index = int(frag) - 1 if frag.isdigit() and int(frag) > 0 else 0
            json_stats = extract_planner_via_json(link.full_url, profile_index)
            extracted = merge_json_into_extracted(extracted, json_stats)
        except Exception as e:
            errors.append(
                f"JSON enrichment failed for {link.full_url} (DOM-only "
                f"artifact written): {e}"
            )
        # Shape-shape watchdog on the extracted planner. Soft mode: warnings
        # accompany the result, write proceeds anyway. Hard-fail policy is
        # the user's call (e.g. wrap with `if shape_warnings: skip`).
        shape_warnings.extend(inspect_planner_extraction(extracted))
        body = build_artifact_body(
            guide_url=guide_url,
            guide_title=title,
            planner_link=link,
            extracted_build=extracted,
        )
        name = artifact_name_for(
            guide_title=title,
            planner_link=link,
            fallback=f"build_{link.planner_id}",
        )
        try:
            aid, action = upsert_build_artifact(
                conn,
                name=name,
                body=body,
                source_id=source_id,
                patch_id=patch_id,
            )
            artifact_ids.append({"id": aid, "action": action, "name": name})
        except Exception as e:
            errors.append(f"upsert_build_artifact failed for {name}: {e}")

    return {
        "guide_url": guide_url,
        "guide_title": title,
        "planner_count": len(links),
        "artifacts_written": len(artifact_ids),
        "artifact_ids": artifact_ids,
        "errors": errors,
        "shape_warnings": shape_warnings,
    }
