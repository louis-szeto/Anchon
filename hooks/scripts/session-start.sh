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

MODE=$(python3 -c "import json; print(json.load(open('$CFG')).get('mode', 'brownfield'))" 2>/dev/null || echo "brownfield")
PCT=$(python3 -c "import json; print(json.load(open('$CFG')).get('autocompact_pct', 40))" 2>/dev/null || echo "40")
TASK_TRIGGER=$(python3 -c "import json; print(json.load(open('$CFG')).get('task_trigger', 'manual'))" 2>/dev/null || echo "manual")
ACTIVE_LINE="NO ACTIVE TASK TRIGGERED (task_trigger=${TASK_TRIGGER}). Wait for Boss to run \`archon todo run <ID>\` or \`/archon-task <ID>\` before starting queued TODOs."
if [ -f "${ARCHON_DIR}/active_task.json" ]; then
  ACTIVE_LINE=$(ARCHON_DIR="$ARCHON_DIR" python3 -c "import json, os; t=json.load(open(os.path.join(os.environ['ARCHON_DIR'], 'active_task.json'))); print(f\"ACTIVE TASK: {t['id']} — {t['title']} (Execute full Archon workflow for THIS task only, then mark done and STOP.)\")" 2>/dev/null || echo "$ACTIVE_LINE")
fi

if [ -f "${ARCHON_DIR}/STOP_ALL_WRITES" ]; then
  echo "[ARCHON] KILL SWITCH ACTIVE (.archon/STOP_ALL_WRITES). All writes are halted. Report status and await Boss instruction."
  exit 0
fi

cat <<EOF
[ARCHON ACTIVE v1.7.0 | mode=${MODE} | autocompact=${PCT}%]
Mandatory project operating contract:
1. BOSS DECIDES: Never silently decide architecture, product/UX, scope, pricing/cost, security trade-offs, or ambiguous requirements. Stop and ask 1 question at a time with your recommended option.
2. AUTOMATIC PIPELINE: Follow skills/archon-core/SKILL.md automatically across stages:
   Stage 0A (Codebase Cartography via code-graph/graphify/code-nexus/Obsidian/RAG -> docs/context/) -> Stage 0B (Verified API/Service Standards Docs) -> Stage 1 (Grill + Spec + Vertical Slices) -> Stage 2 (Scale-Adaptive Hierarchical Swarm + TDD) -> Stage 3 (Adversarial Peer Review + /no-comments + Score Gate + Optional Lean 4) -> Stage 4 (AWS IaC Delivery) -> Stage 5 (Prod DevOps Swarm, gated on score>=90) -> Stage 6 (Retro Ratchet + HarnessGym Tool Registry).
3. DETERMINISTIC OVER PROSE: Enforce numeric scores in .archon/SCORE_RUBRIC.json, zero comments in code, immutable verifiers (.archon/verifiers/), and ~70% effort on real-surface verification evidence (DONE.md).
4. PRINCIPLE TRIAD & REVIEW: Align with docs/PRODUCT.md, docs/DESIGN.md, docs/SECURITY.md (threat model), docs/GOALS.md (4-part targets), and REVIEW.md (use /code-review xhigh on critical paths, verify skill end-to-end, cross-model review).
5. THREE-LAYER MEMORY: Cache-safe compaction at ${PCT}% (keep last 2 turns verbatim, lean 7-field handoff in .archon/handoff-latest.md, fresh Ralph reset after 8-10 compactions), atomic docs/memory/MEMORY.md index, and .archon/tools/REGISTRY.md.
6. TASK TRIGGER (${TASK_TRIGGER}): ${ACTIVE_LINE}
7. OUTER-LOOP /goal JUDGE: Never self-attest completion; every /goal round is ruled by an independent tool-less evidence Judge (3-stall auto-pause, 50-round cap).
EOF
