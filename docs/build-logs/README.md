# Build logs

One log per season. The log is the project's output artifact: what edge we hunted, what the model predicted, what playtest showed, and what lessons fed back into the KB.

Filename: `YYYY-sNN-short-name.md` (e.g. `2026-s13-loh-ww-barb.md`).

## Format

```markdown
# Season NN — <name>

**Patch / season:** <patch version, season start date>
**Class / build:** <what we ran>
**Status:** in-progress | season-closed

## The edge we hunted
What we thought the exploit/mispricing was, and why.

## Predictions
Concrete, falsifiable, dated. "Sim says X" with the calibration band attached.

## Playtest results
What actually happened in-game. Anchors collected (dummy hits, stat
panels, Pit tiers). Deltas vs prediction, explained or marked open.

## Lessons
What went back into the KB (lessons table entries, corrected facts,
new heuristics). Link the KB ids.

## Open threads at season close
What carries into next season.
```

Every claim carries a provenance tag per `docs/PROCESS.md`. A build log with untagged claims doesn't merge.
