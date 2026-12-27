#!/usr/bin/env bash
set -euo pipefail

GIT_COMMON="$(git rev-parse --git-common-dir 2>/dev/null || true)"
if [ -n "$GIT_COMMON" ]; then
  COMMON_ROOT="$(cd "$GIT_COMMON/.." && pwd)"
  ARCHON_DIR="${COMMON_ROOT}/.archon"
else
  ARCHON_DIR=".archon"
fi
CFG="${ARCHON_DIR}/config.json"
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
