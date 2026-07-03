"""Blizzard official D4 patch-notes scraper."""

from __future__ import annotations

from typing import AsyncIterator

import httpx
from selectolax.parser import HTMLParser

from . import ScrapedPage, fetch

INDEX_URL = "https://news.blizzard.com/en-us/topic/diablo-iv"


async def discover_patch_urls(client: httpx.AsyncClient) -> list[str]:
    page = await fetch(client, INDEX_URL)
    tree = HTMLParser(page.raw_html)
    urls: set[str] = set()
    for a in tree.css("a[href]"):
        href = a.attributes.get("href") or ""
        # Patch-note articles live under /en-us/article/<id>/<slug-with-patch-notes>
        if "/article/" in href and ("patch" in href.lower() or "hotfix" in href.lower()):
            if href.startswith("/"):
                href = "https://news.blizzard.com" + href
            urls.add(href.split("#")[0])
    return sorted(urls)


async def iter_patches(client: httpx.AsyncClient) -> AsyncIterator[ScrapedPage]:
    for url in await discover_patch_urls(client):
        try:
            yield await fetch(client, url)
        except httpx.HTTPError as e:
            print(f"[patch_notes] skip {url}: {e}")
