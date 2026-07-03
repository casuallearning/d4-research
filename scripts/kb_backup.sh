#!/bin/bash
# Nightly KB backup (issue #10): d4_kb.db is the project's ONLY unregenerable
# asset. VACUUM INTO a timestamped copy in an off-repo synced location; keep
# the newest 14. Hardened per PR #34 review (P4/P5): refuses empty/missing
# source, asserts real content, space-safe retention.
#
# launchd note: StartCalendarInterval fires once at next WAKE if the machine
# was asleep at 02:30, and is skipped entirely if powered off.
# Install:   cp scripts/com.d4research.kb-backup.plist ~/Library/LaunchAgents/
#            launchctl load ~/Library/LaunchAgents/com.d4research.kb-backup.plist
# Restore:   cp <backup> d4_kb.db && sqlite3 d4_kb.db 'PRAGMA integrity_check;'
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$REPO/d4_kb.db"
[ -s "$SRC" ] || { echo "FATAL: $SRC missing or empty — refusing to back up nothing" >&2; exit 1; }
ICLOUD="$HOME/Library/Mobile Documents/com~apple~CloudDocs"
if [ -d "$ICLOUD" ]; then DEST="$ICLOUD/d4research-backups"; else DEST="$HOME/.d4research-backups"; fi
mkdir -p "$DEST"
OUT="$DEST/d4_kb-$(date +%Y%m%d-%H%M%S).db"
sqlite3 -cmd ".timeout 30000" "$SRC" "VACUUM INTO '$OUT'"
sqlite3 "$OUT" "PRAGMA integrity_check;" | grep -q "^ok$" || { echo "backup integrity FAILED: $OUT" >&2; exit 1; }
# content assertion: an empty-but-valid db must not pass (PR #34 P4)
ROWS=$(sqlite3 "$OUT" "SELECT (SELECT COUNT(*) FROM facts) + (SELECT COUNT(*) FROM discoveries);")
[ "$ROWS" -ge 1 ] || { echo "backup content assertion FAILED ($ROWS rows): $OUT" >&2; exit 1; }
# space-safe retention (PR #34 P5): keep newest 14
find "$DEST" -name 'd4_kb-*.db' -print0 | xargs -0 ls -t | tail -n +15 | while IFS= read -r f; do rm -f "$f"; done
echo "kb backup ok: $OUT ($(du -h "$OUT" | cut -f1), $ROWS rows)"
