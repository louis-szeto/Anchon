---
name: context-40-handoff
description: Three-layer memory architecture (in-session 40% cache-safe compaction, cross-session atomic docs/memory/ + Ralph loop resets, and cross-run HarnessGym tool registry) to eliminate context rot and prompt-cache misses.
---

# Three-Layer Memory & 40% Cache-Safe Compaction

> *"We don't have continual learning yet. We have very sophisticated forgetting."* — Patrick Toulme

Even with 1M-token windows, output quality degrades as context grows ("context rot"). Keep the smallest set of high-signal tokens across three time scales:

## Layer 1: In-Session Memory (40% Auto-Compaction + Prompt-Cache Discipline)
1. **40% Threshold**: `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=40` is wired by `archon on`.
2. **Clear Tool Results First**: Drop stale verbose tool outputs before full compaction; pass file paths instead of pasting whole files into context.
3. **Preserve Recent Verbatim Turns**: Keep the **last 2 turns verbatim** and compact only older turns so the agent never forgets the user's latest question.
4. **Lean 7-Field Compaction Template** (prevents summary bloat over long runs):
   - `Goal`
   - `Requirements`
   - `Decisions (Boss-approved)`
   - `Progress`
   - `Next Steps`
   - `Relevant Files`
   - `Key Context`
   Write this to `.archon/handoff-latest.md`.
5. **Prompt-Cache Discipline (Append-Only)**:
   - Never mutate or rewrite middle messages in an active session—doing so invalidates the entire downstream KV cache and multiplies token bills.
   - Re-inject `/goal` reminders near the session head (after the first message) rather than moving the tail cache breakpoint every turn.
   - Start background summarization while the previous cache is still warm.
6. **Compaction Dementia Cap (Ralph Loop Reset)**: After **8-10 compactions** in one session, stop compacting and start a **fresh session** (`Ralph loop` style), loading only repo state, git history, `docs/memory/MEMORY.md`, and `.archon/handoff-latest.md`.

## Layer 2: Cross-Session Memory (`docs/memory/` + Sleep Consolidation)
- Maintain `docs/memory/MEMORY.md` as a pure **index**; store **one verified fact or convention per file** under `docs/memory/<slug>.md`.
- Update or delete stale files immediately; `PreToolUse` blocks any secret/credential writes.
- Run **Sleep Consolidation** (Routine #8 in `playbooks/weekly-routines/SKILL.md`) periodically to prune stale facts, merge duplicates, and promote recurring workflows into reusable skills.

## Layer 3: Cross-Run Memory (HarnessGym Tool Registry)
- Never rebuild throwaway debugging/eval scripts from scratch across runs.
- Invoke `playbooks/harness-gym/SKILL.md` to promote high-leverage one-off scripts into tested, qualified tools in `.archon/tools/`.
