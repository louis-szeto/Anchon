---
name: archon-core
description: Archon autopilot entry: Stage 0A/0B mapping, Boss-Decides, 40% cache-safe compaction, and Shift-Left task gating.
---

# Archon Core Autopilot

Read detailed reference playbooks on demand from `playbooks/` only when a stage needs them (keeps idle prompt budget minimal).

## Operating Contract
1. **Boss Decides**: Never silently decide architecture, product/UX, scope, cost, or security trade-offs. Ask 1 question at a time with your recommended option.
2. **Automatic Pipeline**:
   - **Stage 0A (Cartography)**: Run `archon map` (respects `.archonignore`, detects existing graph/memory systems like `code-graph`, `graphify`, `code-nexus`, `Obsidian`, or custom RAG, and tracks SHA-256 `changed_since_last_map`).
   - **Stage 0B (Verified API Standards)**: Fetch official SDK docs and write `docs/standards/services/*.md` before coding.
   - **Stage 1 (Grill + Echo)**: Interview ambiguities (`/grill-me`), then run `/in-your-own-words` + Shift-Left Principles/Goals check (automatic on every `/archon-task`, skip only with `--quick`).
   - **Stage 2 (Swarm Build)**: Hand off to `swarm-orchestrator`.
   - **Stage 3 (Verify & Score)**: Hand off to `verification-loop`.
   - **Stage 4 (Release & Ops)**: Present verified diff/PR handoff; prod DevOps swarm stays gated on score `>= 90` and revert rate `< 1%`.
3. **3-Layer Memory (`playbooks/context-40-handoff/SKILL.md`)**: 40% auto-compaction keeping last 2 turns verbatim + lean 7-field `.archon/handoff-latest.md` + fresh Ralph reset after 8-10 compactions; atomic `docs/memory/MEMORY.md` index (secret-write blocked); cross-run `.archon/tools/REGISTRY.md`.
