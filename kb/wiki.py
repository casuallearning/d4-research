"""URL helpers + source-picking heuristic for trusted D4 sources.

Trusted whitelist (no reddit, no random fan sites):
  maxroll.gg          — guides, builds
  icy-veins.com       — class skill detail, leveling
  d4.wiki.fextralife  — items, skills, mechanics reference
  news.blizzard.com   — official patch notes
"""

from __future__ import annotations

import re

MAXROLL = "https://maxroll.gg"
ICY_VEINS = "https://www.icy-veins.com"
FEXTRALIFE = "https://d4.wiki.fextralife.com"
BLIZZARD = "https://news.blizzard.com"

ALLOWED_HOSTS = {
    "maxroll.gg",
    "www.maxroll.gg",
    "icy-veins.com",
    "www.icy-veins.com",
    "d4.wiki.fextralife.com",
    "news.blizzard.com",
}


def slugify(name: str) -> str:
    s = name.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def maxroll_build_url(slug: str) -> str:
    return f"{MAXROLL}/d4/build-guides/{slug}"


def icy_veins_class_url(class_name: str) -> str:
    return f"{ICY_VEINS}/d4/{slugify(class_name)}-guide"


def fextralife_url(slug: str) -> str:
    return f"{FEXTRALIFE}/{slug}"


def patch_notes_url() -> str:
    return f"{BLIZZARD}/topic/diablo-iv"


_BUILD_PAT = re.compile(r"\b(build|leveling|endgame|guide|optim)", re.I)
_CLASS_PAT = re.compile(r"\b(class|paragon|skill\s+tree|leveling\s+order)", re.I)
_PATCH_PAT = re.compile(r"\b(patch|hotfix|nerf|buff|update|version)\b", re.I)


def pick_source(query: str) -> str:
    """Heuristic: which trusted host should we try first for this query?"""
    if _PATCH_PAT.search(query):
        return BLIZZARD
    if _BUILD_PAT.search(query):
        return MAXROLL
    if _CLASS_PAT.search(query):
        return ICY_VEINS
    return FEXTRALIFE


def is_allowed(url: str) -> bool:
    """Cheap whitelist check — caller is responsible for full URL parsing."""
    return any(host in url for host in ALLOWED_HOSTS)
