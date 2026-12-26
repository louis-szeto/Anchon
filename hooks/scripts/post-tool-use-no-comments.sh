#!/usr/bin/env bash
set -euo pipefail

CFG=".archon/config.json"
if [ ! -f "$CFG" ]; then
  exit 0
fi

ENABLED=$(python3 -c "import json; print(str(json.load(open('$CFG')).get('enabled', False)).lower())" 2>/dev/null || echo "false")
if [ "$ENABLED" != "true" ]; then
  exit 0
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/scripts"
if [ -x "$SCRIPT_DIR/no_comments_check.py" ] && git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  python3 "$SCRIPT_DIR/no_comments_check.py" --diff || true
fi
exit 0
