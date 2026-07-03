"""Build proposer: given (class, focus_skill, goal), retrieve a Build.

Three modes per Phase 9 plan:
  - "exact_meta" (v1) — pull highest-scoring artifacts.kind='build' from KB.
  - "class_skill_custom" (deferred to KNOWN_GAPS) — assemble from atoms.
  - "off_meta_exploration" (deferred) — LLM reasoning.

Phase 9 critic amendments included: prefer_user_baseline=True flag that
queries user_vibes for a measured outperforming variant before defaulting
to the published meta.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass

from ..build import Build


@dataclass
class ProposalResult:
    build: Build | None
    source: str  # "user_vibe" | "kb_artifact" | "no_match"
    artifact_id: int | None
    notes: list[str]

    def to_dict(self) -> dict:
        return {
            "build": self.build.to_dict() if self.build else None,
            "source": self.source,
            "artifact_id": self.artifact_id,
            "notes": self.notes,
        }


def propose_build(
    conn: sqlite3.Connection,
    class_name: str,
    focus_skill: str,
    goal: str = "bossing",
    prefer_user_baseline: bool = True,
) -> ProposalResult:
    """Retrieve the best matching build for the given class + focus.

    `goal` is informational only at the proposer layer — the optimizer + scorer
    consume it via the Objective enum. Proposer just picks "best meta build."
    """
    notes: list[str] = []

    if prefer_user_baseline:
        vibe_build = _find_user_baseline(conn, class_name, focus_skill, notes)
        if vibe_build is not None:
            return ProposalResult(build=vibe_build, source="user_vibe", artifact_id=None, notes=notes)

    artifact_row = _find_meta_artifact(conn, class_name, focus_skill, notes)
    if artifact_row is None:
        notes.append(
            f"no build artifact found for class={class_name!r} focus={focus_skill!r}. "
            "Run d4_ingest_guide on a relevant Maxroll guide first to populate KB."
        )
        return ProposalResult(build=None, source="no_match", artifact_id=None, notes=notes)

    build = _parse_build_artifact(artifact_row, notes)
    return ProposalResult(
        build=build,
        source="kb_artifact",
        artifact_id=artifact_row["id"],
        notes=notes,
    )


def _find_user_baseline(conn, class_name: str, focus_skill: str, notes: list[str]) -> Build | None:
    """Look in user_vibes for a measured-outperforming variant tagged with this
    class + focus."""
    try:
        rows = conn.execute(
            """SELECT a.id, a.body, a.name, v.observation, v.playtime_context
               FROM user_vibes v
               JOIN artifacts a ON v.subject_artifact_id = a.id
               WHERE a.kind = 'build'""",
        ).fetchall()
    except sqlite3.Error as e:
        notes.append(f"user_vibes lookup failed: {e}")
        return None

    for r in rows:
        body = (r["body"] or "")
        name = (r["name"] or "").lower()
        observation = (r["observation"] or "").lower()
        body_lower = body.lower()

        if class_name.lower() not in name and class_name.lower() not in body_lower:
            continue
        if focus_skill.lower() not in name and focus_skill.lower() not in body_lower:
            continue

        # Crude positive-playtest filter: mentions Pit + clear/tier
        positive_signal = ("pit" in observation and ("clear" in observation or "tier" in observation))
        if not positive_signal:
            continue

        try:
            build_dict = json.loads(body)
        except (json.JSONDecodeError, TypeError):
            continue

        notes.append(f"matched user_vibe: {r['playtime_context'] or 'untagged'}")
        return Build.from_dict(build_dict)

    return None


def _find_meta_artifact(conn, class_name: str, focus_skill: str, notes: list[str]):
    """Scoring lookup over artifacts.kind='build' rows. Class match: +2,
    focus skill match: +3. Highest score wins."""
    rows = conn.execute(
        """SELECT id, name, body FROM artifacts WHERE kind = 'build'""",
    ).fetchall()

    matches = []
    for r in rows:
        name_lower = (r["name"] or "").lower()
        body_lower = (r["body"] or "").lower()
        score = 0
        if class_name.lower() in name_lower or class_name.lower() in body_lower:
            score += 2
        if focus_skill.lower() in name_lower or focus_skill.lower() in body_lower:
            score += 3
        if score > 0:
            matches.append((score, r))

    if not matches:
        return None
    matches.sort(key=lambda x: x[0], reverse=True)
    return matches[0][1]


def _parse_build_artifact(row, notes: list[str]) -> Build | None:
    try:
        body = json.loads(row["body"])
    except (json.JSONDecodeError, TypeError):
        notes.append(f"artifact {row['id']} body is not JSON; cannot parse as Build")
        return None
    if "items" not in body:
        notes.append(f"artifact {row['id']} body has no 'items' field; not Build-shaped")
        return None
    return Build.from_dict(body)
