# d4Research

Authoritative D4 assistant — knowledge base, hybrid retrieval, and an MCP server (`d4-research`) that Claude Code calls for any Diablo 4 question.

**The mission: find the edge and break the meta, every season.** See [ROADMAP.md](ROADMAP.md) for the seasonal loop and epics, [docs/PROCESS.md](docs/PROCESS.md) for how work flows (PRs, review, claims discipline), [docs/build-logs/](docs/build-logs/) for season write-ups, and [KNOWN_GAPS.md](KNOWN_GAPS.md) for the debt ledger.

> **Public snapshot.** This is a point-in-time mirror of an actively developed private repo, published as a code sample. It is research-grade and in motion — retrieval, ingest, and the KB are mature; simulation accuracy is the current work front. [KNOWN_GAPS.md](KNOWN_GAPS.md) is the honest ledger of what's not solved yet. Test fixtures derived from Maxroll's catalog dump (and the CI workflow that consumes them) are excluded from this mirror; regenerate them locally with `scripts/make_ci_fixtures.py` after a catalog sync — the affected tests self-skip while the fixture is absent.

## Architecture

- **kb/** — SQLite + sqlite-vec KB. FTS5 keyword + vector semantic + concept-synonym query expansion, fused via Reciprocal Rank Fusion.
- **d4_mcp/** — stdio MCP server exposing `d4_search`, `d4_get`, `d4_web_lookup`, `d4_add_discovery`, etc. (named to avoid shadowing the installed `mcp` SDK).
- **skills/d4-research/** — Claude Code skill that triggers the tools.
- **ingestion/** — broad scrape pipeline for Maxroll, Icy-Veins, Fextralife, Blizzard patch notes.

## First-run setup

**macOS prerequisite:** stdlib `sqlite3` from python.org installer disables loadable extensions. Use Homebrew Python instead:

```bash
brew install python@3.14   # any version >= 3.11 with extension loading enabled
```

```bash
# 1. Create venv with brew Python and install deps
/opt/homebrew/bin/python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 2. Bootstrap KB + warm embedding cache (~30 MB model download on first run)
python -c "from kb.db import connect; connect('d4_kb.db')"

# 3. Run tests
pytest
```

The `sqlite-vec` Python package ships the platform binary; no manual download needed. The `enable_load_extension` runtime check in `kb/db.py` will fail loudly if your Python lacks extension support.

## Install as a Claude plugin

This repo is structured as a Claude Code plugin (manifest at `.claude-plugin/plugin.json`, skills at `skills/d4-research/` and `skills/d4-theorycraft/`). One install gives you the MCP server + both skills in Claude Code, Cowork, and Claude Desktop.

### Prerequisite

Finish "First-run setup" above so `.venv/` exists at the repo root. The plugin's MCP server config points to `${CLAUDE_PLUGIN_ROOT}/.venv/bin/python`, so the venv must be in place before the MCP server can launch.

### One-time MCP config

Copy the bundled template into place (Cowork blocks AI from writing `.mcp.json` directly — it has to be created by you):

```bash
cp .claude-plugin/mcp.json.template .mcp.json
```

This declares the `d4-research` stdio server using `${CLAUDE_PLUGIN_ROOT}` so the plugin works from any install location.

### Claude Code / Cowork

```bash
claude plugins add /path/to/d4Research
```

After install, both skills become namespaced: `d4-research:d4-research` (the routing/decision-tree skill) and `d4-research:d4-theorycraft` (the perturb-and-compare loop). Skill descriptions trigger them automatically — no `/command` needed.

### Claude Desktop

Claude Desktop loads MCP servers from `~/Library/Application Support/Claude/claude_desktop_config.json`. Skills don't auto-trigger in Desktop the way they do in Cowork, but the MCP tools (`d4_search`, `d4_simulate_build`, etc.) are fully available. Add this block to the `mcpServers` map in that file:

```json
"d4-research": {
  "command": "/path/to/d4Research/.venv/bin/python",
  "args": ["-m", "d4_mcp.d4_research_server"],
  "cwd": "/path/to/d4Research"
}
```

Restart Claude Desktop. Verify with the slider/hammer icon — `d4_search` and the rest should be listed.

### Verifying the install

In Claude Code or Cowork, ask any D4 question (e.g. "what's the cap on Overpower stacks for Barbarian?"). Claude should route through `d4_search` and answer from the KB. If the MCP server fails to start, check that `.venv/bin/python` exists and that `pip install -e .` was run inside it.
