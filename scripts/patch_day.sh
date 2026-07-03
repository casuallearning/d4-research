#!/bin/bash
# Patch-day wrapper: run the repo venv against scripts/patch_day.py.
# Install (launchd, daily 06:00 — uses the venv python directly per Phil's
# convention of invoking the real binary, not a bash-wrapped interpreter):
#   cp scripts/com.d4research.patch-day.plist ~/Library/LaunchAgents/
#   launchctl load ~/Library/LaunchAgents/com.d4research.patch-day.plist
# Logs: /tmp/d4research-patch-day.log
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
exec "$REPO/.venv/bin/python" "$REPO/scripts/patch_day.py"
