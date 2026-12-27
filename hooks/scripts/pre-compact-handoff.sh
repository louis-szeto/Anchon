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

OUT="${ARCHON_DIR}/handoff-latest.md"
TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
BRANCH="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo 'unknown')"
COMMITS="$(git log -n 5 --oneline 2>/dev/null || echo 'none')"
STATUS="$(git status --short 2>/dev/null || echo 'clean')"

cat > "$OUT" <<EOF
# Archon Pre-Compaction Handoff Snapshot
- Timestamp: ${TS}
- Branch: ${BRANCH}
- Trigger: Auto-compaction at configured 40% context threshold

## Recent Commits
\`\`\`
${COMMITS}
\`\`\`

## Working Tree Status
\`\`\`
${STATUS}
\`\`\`

## Active Finish Conditions
See \`DONE.md\` and \`.archon/SCORE_RUBRIC.json\`.

## Mandatory Next-Session Reminder
1. Re-verify current branch, \`docs/context/SYSTEM_MAP.md\`, \`GLOSSARY.md\`, and \`docs/standards/services/\`.
2. Check ruled-out dead ends in \`.archon/dead-ends.md\` before retrying approaches.
3. Never silently decide architecture, product, security, or cost trade-offs—ask the Boss.
EOF

echo "[ARCHON] Pre-compaction handoff saved to ${OUT}" >&2
exit 0
