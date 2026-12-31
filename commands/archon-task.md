---
description: Manually trigger the full Archon workflow for ONE task ID (runs /in-your-own-words + Shift-Left check automatically; pass --quick to skip on 1-line fixes).
---

1. If the user provided a task ID (e.g., `T-003`), run `archon todo run <ID>` to lock it as the sole active task in `.archon/active_task.json`. If no ID was given, run `archon todo list --status queued` and ask the Boss which single task ID to trigger.
2. Execute the **full Archon pipeline** for **THIS task only**:
   - Stage 0A/0B: Verify relevant `docs/context/SYSTEM_MAP.md` slice and `docs/standards/services/` docs.
   - Stage 1: Grill & Spec with the Boss, then **automatically run `/in-your-own-words` + Shift-Left check** against `docs/PRODUCT.md`, `DESIGN.md`, `SECURITY.md`, and `docs/GOALS.md` (skip only if the Boss explicitly passed `--quick` for a trivial 1-line fix).
   - Stage 2: Claim disjoint path leases (`archon lease claim`) and build with strict TDD in isolated worktrees via `swarm-orchestrator`.
   - Stage 3: Adversarial peer review (`REVIEW.md` + `/code-review`), `/no-comments`, `verification-loop` (`/maintain-verification-skill`), and `archon score`.
   - Stage 4: Present verified diff/PR handoff for Boss approval.
3. Once the Boss accepts the task, run `archon todo done <ID>` and **STOP**. Never auto-pull or start the next queued TODO in `manual` trigger mode.
