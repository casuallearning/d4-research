"""Fextralife D4 wiki scraper — items, skills, mechanics reference."""

from __future__ import annotations

from typing import AsyncIterator

import httpx
from selectolax.parser import HTMLParser

from . import ScrapedPage, fetch

INDEX_URL = "https://d4.wiki.fextralife.com/Diablo+4+Wiki"


async def discover_page_urls(client: httpx.AsyncClient, max_pages: int = 200) -> list[str]:
    """Walk the wiki index for internal page URLs (cap so we don't crawl forever)."""
    page = await fetch(client, INDEX_URL)
    tree = HTMLParser(page.raw_html)
    urls: set[str] = set()
    for a in tree.css("a[href]"):
        href = a.attributes.get("href") or ""
        if href.startswith("/") and "wiki" not in href.lower()[:5]:
            href = "https://d4.wiki.fextralife.com" + href
        if href.startswith("https://d4.wiki.fextralife.com/"):
            urls.add(href.split("#")[0])
        if len(urls) >= max_pages:
            break
    return sorted(urls)


async def iter_pages(client: httpx.AsyncClient) -> AsyncIterator[ScrapedPage]:
    for url in await discover_page_urls(client):
        try:
            yield await fetch(client, url)
        except httpx.HTTPError as e:
            print(f"[fextralife] skip {url}: {e}")
