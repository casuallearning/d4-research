"""LLM-driven entry extraction for ingest sweeps.

Sends scraped markdown to claude-haiku-4-5 via tool-use structured output. Uses
prompt caching on the system prompt + tool schema (constant across pages) so each
page only pays for its own content. Returns a list of proposed KB entries.
"""

from __future__ import annotations

import json
import os
from typing import Any

EXTRACTION_MODEL = "claude-haiku-4-5"
MAX_PAGE_CHARS = 25_000  # truncate long pages — extraction is paragraph-level anyway

SYSTEM_PROMPT = """\
You are extracting D4 (Diablo 4) knowledge-base entries from public guide / wiki / patch-note pages.

Goal: produce structured entries that a retrieval system will surface as authoritative answers. Do NOT speculate. Each entry MUST be supported by an explicit statement in the source text — paraphrasing is fine, invention is not.

Entry types:
- "fact":      Discrete game-mechanic statement (numbers, mechanics, behaviors, patch changes). topic = short noun phrase, body = 1-3 sentence claim.
- "artifact":  Larger reference object (a build, a gear loadout, a paragon board layout, a gem priority chart). name = canonical noun phrase, body = full structured description.
- "heuristic": Common-knowledge play guidance (priorities, rules of thumb). topic = short noun phrase, rule = 1-2 sentence guidance.

Rules:
- Use "reported" confidence by default. Use "canonical" only if the source is the official Blizzard patch notes. Use "disputed" if the source itself flags uncertainty.
- For artifacts, set kind to one of: "build", "rotation", "gear", "gem_priority", "paragon".
- Skip filler (changelogs, navigation, ads, social-media buttons).
- 5-25 entries per page is typical. Don't pad.
"""


def _tool_schema() -> dict[str, Any]:
    return {
        "name": "submit_entries",
        "description": "Submit the extracted KB entries for this page.",
        "input_schema": {
            "type": "object",
            "properties": {
                "entries": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "type": {"type": "string", "enum": ["fact", "artifact", "heuristic"]},
                            "topic": {"type": "string", "description": "Used for fact/heuristic. Short noun phrase."},
                            "name": {"type": "string", "description": "Used for artifact. Canonical noun phrase."},
                            "body": {"type": "string", "description": "Used for fact/artifact. Main content."},
                            "rule": {"type": "string", "description": "Used for heuristic. The guidance text."},
                            "kind": {
                                "type": "string",
                                "enum": ["build", "rotation", "gear", "gem_priority", "paragon"],
                                "description": "Required for artifact entries.",
                            },
                            "confidence": {
                                "type": "string",
                                "enum": ["canonical", "reported", "disputed"],
                                "default": "reported",
                            },
                        },
                        "required": ["type"],
                    },
                }
            },
            "required": ["entries"],
        },
    }


def extract_entries(
    markdown: str,
    source_url: str,
    patch_id: str | None = None,
    *,
    api_key: str | None = None,
) -> list[dict]:
    """Call claude-haiku-4-5 to extract a list of KB entries from `markdown`.

    Returns the entries list verbatim from the model's tool call. Raises if the model
    didn't invoke the tool. Empty list is acceptable (page had nothing extractable).
    """
    from anthropic import Anthropic

    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")

    text = markdown[:MAX_PAGE_CHARS]
    client = Anthropic(api_key=api_key)
    user_blocks = [
        {
            "type": "text",
            "text": (
                f"Source URL: {source_url}\n"
                f"Patch context: {patch_id or 'unknown'}\n\n"
                f"Page content:\n\n{text}"
            ),
        }
    ]

    resp = client.messages.create(
        model=EXTRACTION_MODEL,
        max_tokens=4096,
        # Cache the system prompt + tool schema (constant across pages).
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        tools=[{**_tool_schema(), "cache_control": {"type": "ephemeral"}}],
        tool_choice={"type": "tool", "name": "submit_entries"},
        messages=[{"role": "user", "content": user_blocks}],
    )

    for block in resp.content:
        if getattr(block, "type", None) == "tool_use" and block.name == "submit_entries":
            entries = block.input.get("entries", [])
            return entries

    raise RuntimeError("model did not invoke submit_entries")
