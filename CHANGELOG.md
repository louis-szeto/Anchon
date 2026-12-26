# Changelog

## v1.2.0 — 2026-12-27
- Incorporated **Boris Cherny's late-2026 Claude Code workflow**:
  - Seeded **Principle Triad** (`docs/PRODUCT.md`, `docs/DESIGN.md`, `docs/SECURITY.md` with explicit threat model) plus `REVIEW.md` and `VERIFY.md` automatically on `archon on`.
  - Added nested **`verify` skill** (`skills/verify/SKILL.md`) for real-surface end-to-end booting & adversarial self-testing (Chrome extension, simulator, Docker).
  - Added **`weekly-routines` skill** (`skills/weekly-routines/SKILL.md`) and **`/archon-routines`** slash command covering Boris's 7 weekly cloud maintenance routines with goal-oriented delegation and quantified performance targets.
  - Added risk-tiered **`/code-review` (`low` / `medium` / `high` / `xhigh`)** + `/simplify` routing in `REVIEW.md` and `verify-and-score`.
  - Paired **Auto Mode** guidance with Archon's deterministic `PreToolUse` hard-deny guardrails, standardized `.mcp.json` workplace integrations, and added Boris's `CLAUDE.md` subtraction & habit-lag audit to `/update-harness`.

## v1.1.0 — 2026-12-26
- Added **`codebase-cartography` skill**, **`archon map [--detect-only]`**, **`/archon-map`**, and **`scripts/map_codebase.py`** for graphical/code memory auto-detection (`code-graph`, `graphify`, `code-nexus`, `Obsidian`, `cognee`, custom RAG) and non-test system mapping into `docs/context/`.

## v1.0.0 — 2026-12-26
- Initial public release of **Archon** unifying Superpowers, Matt Pocock's skills, Lauren Tan's `pstack`, 40% auto-compaction, 8+2 cyber-first CI, optional Lean 4 kernel proofs, AWS DevOps Swarm, and `/update-harness` + `/update-standards`.
