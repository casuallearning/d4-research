"""Maxroll.gg scraper — D4 build guides + class compendium."""

from __future__ import annotations

from typing import AsyncIterator

import httpx
from selectolax.parser import HTMLParser

from . import ScrapedPage, fetch

INDEX_URL = "https://maxroll.gg/d4/build-guides"


async def discover_guide_urls(client: httpx.AsyncClient) -> list[str]:
    """Crawl the build-guide index and return all guide URLs."""
    page = await fetch(client, INDEX_URL)
    tree = HTMLParser(page.raw_html)
    urls: set[str] = set()
    for a in tree.css("a[href]"):
        href = a.attributes.get("href") or ""
        if "/d4/build-guides/" in href and href != "/d4/build-guides":
            if href.startswith("/"):
                href = "https://maxroll.gg" + href
            urls.add(href.split("#")[0])
    return sorted(urls)


async def iter_guides(client: httpx.AsyncClient) -> AsyncIterator[ScrapedPage]:
    """Yield each guide page as a ScrapedPage."""
    for url in await discover_guide_urls(client):
        try:
            yield await fetch(client, url)
        except httpx.HTTPError as e:
            print(f"[maxroll] skip {url}: {e}")
