---
name: update-harness
description: Update Button #1 (/update-harness). Searches latest frontier developer practices (Boris Cherny, Matt Pocock, Lauren Tan, Superpowers, Addy Osmani) and evaluates new AI model capabilities to prune obsolete constraints (CLAUDE.md subtraction & habit-lag audit) and upgrade Archon via a diffed PR.
---

# Update Button #1: Self-Updating Harness & Model-Fit Audit

Triggered when the Boss runs `/update-harness`.

## Procedure
1. **Search Frontier Dev Practices**: Run fresh web searches for updates in the last 90 days from Boris Cherny (Claude Code team), Matt Pocock (`mattpocock/skills`), Lauren Tan (`poteto`, `pstack`), Jesse Vincent (`obra/superpowers`), Addy Osmani, and official Claude Code / Codex / Antigravity release notes.
2. **Model-Capability, Subtraction & Habit-Lag Audit**:
   - Inspect the latest frontier model release notes (e.g., Opus / GPT / Gemini updates) and test whether tasks that failed 1–2 months ago now succeed with high-level goal delegation.
   - Apply **Boris Cherny's subtraction test**: flag bloated rules in `AGENTS.md`/`CLAUDE.md`, overly prescriptive micro-step prompts, or redundant graph MCPs that hold newer models back—keep only rules addressing proven recurring errors.
   - Identify new deterministic primitives (hook events, sandbox flags, Auto Mode permissions, `/code-review` updates, MCP servers, Lean 4 tools).
3. **Draft Upgrade Proposal**:
   - Create branch `chore/update-archon-YYYY-MM-DD`.
   - Write `docs/audits/YYYY-MM-DD-harness-update.md` (*Adopted New Practices*, *Subtracted Obsolete Constraints*, *Verified Unchanged Rules*) and apply updates on the branch.
4. **Ask the Boss**: Present the diff summary and ask the Boss to approve merging. Never self-merge governance updates.
