---
name: update-harness
description: Update Button #1 (/update-harness). Audits the seed registry in templates/UPDATE_SOURCES.json, discovers new popular frontier sources, benchmarks latest models & migrates stale MODEL_ROUTING.json defaults while preserving user overrides, prunes obsolete prose rules, and proposes a diffed PR.
---

# Update Button #1: Self-Updating Harness & Model-Fit Audit

Triggered when the Boss runs `/update-harness`.

## Repeatable Procedure
1. **Audit Seed Registry (`templates/UPDATE_SOURCES.json`)**:
   - Check every repo, practitioner/channel, and hub listed in `templates/UPDATE_SOURCES.json` (starting with `mattpocock/skills`, `cursor/plugins/tree/main/pstack`, `obra/superpowers`, Matt Pocock's YouTube, Lauren Tan's interviews, Dex Horthy / HumanLayer / Factory, and `https://ai.engineer/#top-talks` / AI Engineer MCP).
   - Flag any source that is archived, stale (>6 months), or superseded.
2. **Discover New Popular Sources (`discover_new_sources`)**:
   - Never rely solely on the static seed list. Run fresh web searches using the queries in `templates/UPDATE_SOURCES.json` for newly popular frontier harness repos, conference talks, benchmark posts, and official Claude Code / Codex / Antigravity release notes.
   - Promote high-signal additions back into `templates/UPDATE_SOURCES.json` inside the update PR.
3. **Model Benchmark & Stale-Default Migration (`MODEL_ROUTING.json`)**:
   - Check latest benchmarks comparing planning, implementation, migration, and judge-alignment quality for the user's active models.
   - Follow the **`pstack` stale-default migration rule**: replace only recognized old official defaults in `MODEL_ROUTING.json` while **preserving all user overrides** (never silently clobber custom models). Keep `must_differ_from` cross-model reviewer independence intact (`archon route check`).
4. **Subtraction & Habit-Lag Audit**:
   - Test whether tasks that previously needed step-by-step prose now pass with high-level goal delegation.
   - Apply **Boris Cherny's subtraction test** + **Pyramid v2**: delete bloated rules, platitudes, and redundant prose from `AGENTS.md`/`CLAUDE.md`/`skills/`. Keep `skills/` strictly within the lean 6-skill core; put deep procedures in `playbooks/` or deterministic scripts.
5. **Draft Upgrade Proposal**:
   - Create branch `chore/update-archon-YYYY-MM-DD`.
   - Write `docs/audits/YYYY-MM-DD-harness-update.md` (*Sources Audited*, *New Sources Discovered*, *Adopted Practices*, *Subtracted Obsolete Constraints*, *Model Routing Updates*).
   - Run `archon test` and `archon prompt-audit` — both must pass.
6. **Ask the Boss**: Present the diff summary and ask the Boss to approve merging. Never self-merge governance updates.
