---
name: archon-autopilot
description: Master automatic project-wide orchestrator active whenever .archon/config.json has enabled=true. Chains codebase cartography, API prefetch, Boss questioning, worktree swarm execution, adversarial peer review, deterministic scoring, AWS delivery, and retro without manual stage triggers.
---

# Archon Autopilot (Always-On When Project Toggle Is ON)

When `.archon/config.json` has `"enabled": true`, follow this end-to-end state machine automatically for every task—the Boss never needs to manually trigger each stage.

## Non-Negotiable Boss-Decides Rule
- **Always ask, never silently decide**: Whenever a task hits an architectural choice, product/UX direction, scope boundary, external vendor/AWS service choice, security trade-off, or cost/latency trade-off, **STOP and ask the Boss**.
- Ask **one question at a time**, state your **recommended option** and why, and check `docs/context/` and `docs/adrs/` first for anything already answered.
- Record every Boss decision immediately in `docs/adrs/` or `GLOSSARY.md` so no future agent asks twice.

## Automatic 7-Stage Pipeline
1. **Stage 0A — Codebase Cartography & Memory Lookup (`codebase-cartography`)**:
   On existing/brownfield repos (or whenever `docs/context/SYSTEM_MAP.md` is missing/stale), detect existing graphical memory systems (`code-graph`, `graphify`, `code-nexus`, `Obsidian`, custom RAG) or ask the Boss, then exhaustively map every non-test service/module into `docs/context/` before grilling specs.
2. **Stage 0B — Verified External API & Service Standards (`api-standards-prefetch`)**:
   Before writing code touching any external service (AWS, Stripe, DBs, Auth, etc.), verify official docs + SDK versions + read-only smoke test, and write `docs/standards/services/<service>.md`.
3. **Stage 1 — Align, Grill & Slice**:
   Read `docs/context/SYSTEM_MAP.md` + `docs/context/SERVICE_CATALOG.md` + `GLOSSARY.md`, run `/grill-with-docs`, write observable pass/fail finish conditions in `DONE.md`, slice into thin vertical tickets tagged `AFK` or `HITL`, and run a fresh "builder check" subagent.
4. **Stage 2 — Piecewise Swarm Execution (`swarm-execute-review`)**:
   Spawn isolated git worktrees. Assign piecewise tasks to fresh subagents running strict Red–Green–Refactor TDD.
5. **Stage 3 — Adversarial Peer Refinement & Deterministic Scoring (`verify-and-score`)**:
   Spend ~70% of effort on verification. Run `/no-comments`, 8-layer CI checks, optional Lean 4 kernel proofs (`lake build`, zero `sorry`), real-surface runtime tests, and cross-model / separate-agent adversarial review. Hard stop & re-plan after 3 failed rounds.
6. **Stage 4 — AWS Delivery**:
   Apply changes via Terraform/CDK across isolated dev/staging/prod accounts. Present one-way-door diffs (IAM, VPC, destructive migrations, prod cutover) to the Boss for approval.
7. **Stage 5 — Production DevOps Swarm (`prod-devops-swarm`) & Stage 6 — Retro Ratchet**:
   Unlocked ONLY when `archon score` >= 90 and revert rate < 1%. Continuously hunts prod/staging issues, files structured tickets, runs verified fix-PR swarms, and converts every bug into a permanent lint rule, Semgrep rule, API ban, or `PreToolUse` hook.

## Context Hygiene
Trigger `context-40-handoff` automatically at **40% context window** usage.
