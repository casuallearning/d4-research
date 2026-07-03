"""Shared scraping helpers (polite HTTP, HTML → text)."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from datetime import datetime, timezone

import httpx
from selectolax.parser import HTMLParser

USER_AGENT = "d4research/0.1 (private research; respectful crawl; contact via project repo)"
MIN_INTERVAL = 1.0  # seconds between requests per host


@dataclass
class ScrapedPage:
    url: str
    fetched_at: str
    markdown: str  # text-stripped page body
    raw_html: str


_last_fetch: dict[str, float] = {}


def _host_of(url: str) -> str:
    # Cheap: trim scheme, take up to first slash.
    s = url.split("://", 1)[-1]
    return s.split("/", 1)[0]


async def fetch(client: httpx.AsyncClient, url: str) -> ScrapedPage:
    """Polite per-host fetch (1 req/s) → ScrapedPage."""
    host = _host_of(url)
    now = time.monotonic()
    last = _last_fetch.get(host, 0)
    wait = MIN_INTERVAL - (now - last)
    if wait > 0:
        await asyncio.sleep(wait)
    _last_fetch[host] = time.monotonic()

    resp = await client.get(url)
    resp.raise_for_status()
    return ScrapedPage(
        url=url,
        fetched_at=datetime.now(timezone.utc).isoformat(),
        markdown=html_to_text(resp.text),
        raw_html=resp.text,
    )


def html_to_text(html: str) -> str:
    """Strip HTML to readable text. Drops nav/scripts/style; keeps headings + paragraphs + lists."""
    tree = HTMLParser(html)
    for tag in ["script", "style", "nav", "header", "footer", "aside", "noscript", "form"]:
        for node in tree.css(tag):
            node.decompose()

    parts: list[str] = []
    for node in tree.css("h1, h2, h3, h4, p, li, dt, dd, table"):
        txt = node.text(strip=True)
        if not txt:
            continue
        if node.tag in ("h1", "h2"):
            parts.append("\n# " + txt)
        elif node.tag in ("h3", "h4"):
            parts.append("\n## " + txt)
        elif node.tag == "li":
            parts.append("- " + txt)
        else:
            parts.append(txt)
    return "\n\n".join(parts).strip()


async def http_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        timeout=15.0,
        headers={"User-Agent": USER_AGENT},
        follow_redirects=True,
    )
