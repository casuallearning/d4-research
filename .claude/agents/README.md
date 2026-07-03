# d4Research Agent Roster

## Usage

Invoke via the `/d4-team` skill. The **main agent IS the coordinator** — it reads the question, spawns the specialists it needs from this roster via `Agent(subagent_type='general-purpose', name='<specialist>', team_name='d4-research', ...)`, collects their reports, synthesizes a verdict, and returns to Phil. See `~/.claude/skills/d4-team/SKILL.md` for the full orchestration process and verdict template.

**Spawning pattern** (per the Band convention): custom agents like these aren't addressable via `subagent_type` directly — the main agent uses `subagent_type='general-purpose'` plus `name=<filename-without-.md>` and `team_name=...`, and the prompt points the agent at its spec file.

## The team (13 specialists)

### Cross-class specialists (5)
- **mechanics-expert** — damage buckets, breakpoints, main-stat scaling. Owns `kb/lib/core_math/`.
- **itemization-expert** — items, aspects, runes, affix priorities, tempering. Uses `kb/lib/wiki.py` for on-demand lookup.
- **paragon-expert** — boards, glyphs, node routing.
- **skill-interaction-expert** — snapshot behavior, buff uptime, Lucky Hit chains, interaction bugs.
- **sim-verifier** — numerical sanity check via `core_math`. Final math arbiter.

### Class specialists
- **barb-specialist** — Phil's primary class (bleed WW + thorns WW active builds)
- **sorc-specialist**
- **necro-specialist**
- **druid-specialist**
- **rogue-specialist**
- **spiritborn-specialist**

### Ingestion pair
- **ingestion-specialist** — decomposes a single source into proposed KB entries.
- **ingestion-reviewer** — adversarial critique on faithfulness, coherence, confidence calibration.

## Shared resources

- **KB**: `kb/d4_kb.db` (SQLite + FTS5). Schema in `kb/migrations/001_initial.sql`.
- **Write helpers**: `kb/lib/{sources,writer,concepts,corrections,patches}.py` — the only sanctioned path to modify the DB.
- **Core math**: `kb/lib/core_math/{damage,breakpoints,stats,dot}.py` — the only place damage/bucket/breakpoint math lives.
- **Wiki lookup**: `kb/lib/wiki.py` — URL helpers + WebFetch prompt templates for on-demand reference lookup.
- **Memory hook**: `~/.claude/hooks/d4-memory-hook.py` — auto-injects `<d4_context>` on every UserPromptSubmit.

## KB-vs-wiki split (important)

The KB holds **synthesis, playtest vibes, formulas, frameworks, patch notes, corrections**. The wiki is the canonical reference for **individual items, aspects, skills, paragon nodes** — agents look those up on-demand via `kb.lib.wiki.*_url()` + WebFetch. Don't mirror the wiki into the KB.

Exceptions to the "don't mirror" rule:
- Items with Phil's playtest vibes → ingest as artifact + `user_vibes` row
- Items with known bug/exploit status (e.g., Butcher's Cleaver Thorns-crit) → ingest as artifact
- Patch notes → ingest fully on patch day

## Patch-day flow (LoH Tuesday 2026-04-28)

1. Cron fires `ingestion-specialist` → fetch LoH patch notes via `wiki.patch_notes_index_url()` + WebFetch
2. Specialist inserts new `patches` row, flips `is_current`
3. Specialist proposes corrections (`supersede` / `retract` / `annotate`) against affected KB entries
4. `ingestion-reviewer` critiques
5. Approved corrections commit; disputed ones land as `status='disputed'` with both positions
6. Phil wakes up, sees `<d4_context>` cloud reflecting new patch state on first prompt
