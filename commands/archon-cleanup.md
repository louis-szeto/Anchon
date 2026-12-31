---
description: One-click swarm workflow (Planner -> Sub-Planner -> Implementer + Verifier) to incrementally clean codebase and diet AGENTS.md/CLAUDE.md/skills.
---

Load `skills/codebase-and-prompt-cleanup/SKILL.md`.
1. Optionally register this run on the TODO board (`archon todo add "Codebase & Prompt Cleanup"`).
2. Run **Phase 1** (`archon map` + `archon prompt-audit`) to partition into disjoint module beds + a prompt-diet bed.
3. Execute **Phase 2** (deterministic lints first -> incremental module refactoring in leased worktrees -> cross-model `Verifier` runs `/maintain-verification-skill` & `/no-comments`) and **Phase 3** (`/no-prose` diet on `AGENTS.md`, `CLAUDE.md`, and skills).
4. Return ONE consolidated before/after scorecard, token-budget delta, and deferred `PRODUCT_BUG` list for Boss approval.
