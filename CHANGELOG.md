# Changelog

## v1.8.0 — 2026-12-31
- **Persisted Self-Update Pipeline & Source Registry**:
  - Added **`templates/UPDATE_SOURCES.json`** listing seed repos (`mattpocock/skills`, `cursor/plugins/tree/main/pstack`, `obra/superpowers`), practitioners/channels (Matt Pocock YouTube, Lauren Tan interviews, Dex Horthy / HumanLayer / Factory), and `https://ai.engineer/#top-talks` (+ AI Engineer MCP), **plus** a required `discover_new_sources` step so future `/update-harness` runs always discover new popular sources.
  - Upgraded **`playbooks/update-harness/SKILL.md`** and **`skills/maintenance-and-updates/SKILL.md`** with the 6-step repeatable update pipeline, including **`pstack`'s stale-default model migration rule** (replace recognized old defaults in `MODEL_ROUTING.json` while preserving user overrides).
- **Frontier Practice Audit Merges (still 6 lean core skills)**:
  - **Matt Pocock (`mattpocock/skills`)**: Added `to-tickets` blocking-edge DAG / `implement-spec` ready-frontier concurrency, `wayfinder` multi-session decision-ticket map, `improve-codebase-architecture` deepening scan, and ranked session-end `retro`.
  - **Dex Horthy (12-Factor Agents / `ai.engineer`)**: Added *tool calls as proposals + deterministic dispatcher*, *pause & resume owned state*, *forward pressure vs. back pressure*, *isolated research contexts over fictional personas*, and *concrete plan review (schema/types/signatures) before multiplying code*.
  - **Lauren Tan (`pstack`)**: Added `/unslop`, `/benchmark-checklist`, and stale-default model migration preserving user overrides.
  - **Superpowers (`obra/superpowers`)**: Added task-scoped review dispatch.
- **Upgrade Fix (`install.sh`)**:
  - Cleans replaced `skills/`, `commands/`, and `playbooks/` directories inside `$ARCHON_HOME` before copying so upgrades from older versions (e.g., 13 -> 6 skills) never leave stale skill folders behind or fail `archon test` / `archon prompt-audit`.

## v1.7.0 — 2026-12-30
- Consolidated to the **lean 6-skill Pyramid v2 core** (`skills/`), archiving 13 deep reference playbooks under `playbooks/`.
- Added `scripts/prompt_audit.py` (`archon prompt-audit`), `templates/docs/GOALS.md`, `FEATURE_MAP.md`, `/in-your-own-words`, `/no-prose`, `/create-verification-skill`, `/maintain-verification-skill`, and `/archon-cleanup`.

## v1.6.0 — 2026-12-29
- Added **Orca multi-worktree/multi-model support**: shared `.archon/` via `git-common-dir`, `archon worktree-sync`, `templates/MODEL_ROUTING.json`, and `archon route <show|for|check>`.

## v1.5.0 — 2026-12-28
- Default-OFF global posture, per-project TODO board (`archon todo`), and manual single-task trigger (`/archon-task <ID>`).

## v1.2.0 — 2026-12-27
- Incorporated **Boris Cherny's late-2026 Claude Code workflow**: Principle Triad (`PRODUCT.md`, `DESIGN.md`, `SECURITY.md`), `REVIEW.md`, `VERIFY.md`, nested `verify`, `weekly-routines` (`/archon-routines`), tiered `/code-review`, Auto Mode + hard-deny hooks, and `.mcp.json`.

## v1.1.0 — 2026-12-26
- Added **`codebase-cartography`**, **`archon map [--detect-only]`**, **`/archon-map`**, and **`scripts/map_codebase.py`**.

## v1.0.0 — 2026-12-26
- Initial public release of **Archon**.
