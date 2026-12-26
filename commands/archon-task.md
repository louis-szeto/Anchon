---
description: Manually trigger the entire Archon workflow for ONE specific task ID from the project TODO board, then stop and wait for the Boss.
---

1. If the user provided a task ID (e.g., `T-003`), run `archon todo run <ID>` to lock it as the sole active task in `.archon/active_task.json`. If no ID was given, run `archon todo list --status queued` and ask the Boss which single task ID to trigger.
2. Execute the **full Archon pipeline** for **THIS task only**:
   - Stage 0A/0B: Verify relevant `docs/context/SYSTEM_MAP.md` slice and `docs/standards/services/` docs.
   - Stage 1: Grill & Spec with the Boss (ask 1 question at a time with recommended option; never silently decide).
   - Stage 2: Claim disjoint path leases (`archon lease claim`) and build with strict TDD in isolated worktrees.
   - Stage 3: Adversarial peer review (`REVIEW.md` + `/code-review`), `/no-comments`, live-app `verify` skill, and `archon score`.
   - Stage 4: Present verified diff/PR handoff for Boss approval.
3. Once the Boss accepts the task, run `archon todo done <ID>` and **STOP**. Never auto-pull or start the next queued TODO in `manual` trigger mode.
