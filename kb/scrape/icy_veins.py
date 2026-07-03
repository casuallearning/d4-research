"""Icy-Veins D4 scraper — class guides + skill detail."""

from __future__ import annotations

from typing import AsyncIterator

import httpx
from selectolax.parser import HTMLParser

from . import ScrapedPage, fetch

INDEX_URL = "https://www.icy-veins.com/d4/"


async def discover_guide_urls(client: httpx.AsyncClient) -> list[str]:
    page = await fetch(client, INDEX_URL)
    tree = HTMLParser(page.raw_html)
    urls: set[str] = set()
    for a in tree.css("a[href]"):
        href = a.attributes.get("href") or ""
        if "/d4/" in href and ("guide" in href or "build" in href):
            if href.startswith("/"):
                href = "https://www.icy-veins.com" + href
            if href.startswith("https://www.icy-veins.com/d4/"):
                urls.add(href.split("#")[0])
    return sorted(urls)


async def iter_guides(client: httpx.AsyncClient) -> AsyncIterator[ScrapedPage]:
    for url in await discover_guide_urls(client):
        try:
            yield await fetch(client, url)
        except httpx.HTTPError as e:
            print(f"[icy_veins] skip {url}: {e}")
