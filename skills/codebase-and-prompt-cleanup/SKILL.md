---
name: codebase-and-prompt-cleanup
description: One-click swarm workflow that incrementally cleans codebase (lints first, /unslop, deepening scan, dead code) and diets AGENTS.md/CLAUDE.md/skills.
---

# Codebase & System-Prompt Cleanup Swarm (`/archon-cleanup`)

Feels like **one-click** to the Boss while executing **incrementally module-by-module** via the hierarchical swarm (`Planner -> Sub-Planner -> Implementer + Verifier`) on isolated leased worktrees.

## Phase 1 — Planner Partitioning (Read-Only)
1. Run `archon map` (codebase modules), an architecture **deepening scan** (`improve-codebase-architecture`), and `archon prompt-audit` (always-loaded prose/skill token budget).
2. Partition into disjoint cleanup beds:
   - **Code beds** (one top-level module/service per bed).
   - **Prompt bed** (`AGENTS.md`, `CLAUDE.md`, `docs/{PRODUCT,DESIGN,SECURITY,GOALS}.md`, `skills/*/SKILL.md`).
3. Spawn Sub-Planners for large subsystems; every bed gets a disjoint `archon lease claim`.

## Phase 2 — Deterministic Rules First (Code Gardening & `/unslop`)
For each recurring anti-pattern, workaround, or boundary leak found in code:
1. Encode a **deterministic lint/type/script rule first** (with a root-cause error message, never a prose warning).
2. Refactor old occurrences inside the bed's isolated worktree; delete dead code, slop abstractions, and redundant explanatory comments (`/no-comments`, `/unslop`).
3. Cross-model **Verifier** runs `/maintain-verification-skill`, unit/integration tests, and `no_comments_check.py` (never edits product code to hide failures).

## Phase 3 — System-Prompt & Skill Diet (`/no-prose`)
1. Run `/no-prose` across `AGENTS.md`, `CLAUDE.md`, and skills:
   - Delete platitudes and model-default rules.
   - Move repeatable procedures out of always-loaded prose into scripts or on-demand `/commands`.
   - Rewrite remaining rules as falsifiable *"When A and B conflict, choose A because..."* tie-breakers.
2. Re-run `archon prompt-audit` and confirm **zero regression** on safety/Boss-Decides guardrails.

## Phase 4 — Single Boss Handoff & Session Retro
Present ONE consolidated report: before/after `archon score`, before/after `archon prompt-audit` token counts, new deterministic lints added, modules cleaned, any `PRODUCT_BUG` items deferred, and ranked environment improvements (`retro`, most severe first).
