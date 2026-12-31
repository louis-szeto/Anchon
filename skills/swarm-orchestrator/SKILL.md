---
name: swarm-orchestrator
description: Hierarchical Planner->Sub-Planner->Implementer+Verifier worktree swarm with DAG frontier dispatch, disjoint leases, cross-model review, and /goal Judge.
---

# Swarm Orchestrator (Orca + Worktree Ready)

See `playbooks/swarm-execute-review/SKILL.md`, `playbooks/goal-hillclimb/SKILL.md`, and `playbooks/prod-devops-swarm/SKILL.md` for deep playbooks.

## Scale-Adaptive Topology
- **1 slice**: Stay single-agent.
- **2-8 disjoint slices**: Subagents in isolated git worktrees with `archon lease claim --worker <id> --paths <p>`. Dispatch across the **ready frontier** of tickets with explicit blocking edges (`to-tickets` / `implement-spec` DAG).
- **Large / multi-module runs**: **3-role hierarchy** — `Planner` -> recursive `Sub-Planner` -> `Implementer` + independent `Verifier` on separate worktrees (configured via `.archon/MODEL_ROUTING.json` and `archon route check`). Track multi-session decision tickets via a `wayfinder` map.

## Guardrails
- **Isolated Contexts & Proposals**: Subagents act as isolated research/build contexts returning concise structured findings — not fictional "frontend/backend/QA" personas. Treat tool calls as proposals checked by the deterministic dispatcher.
- **Cross-Model Independence**: Reviewers and Judges MUST use a different model family than `worker_build` (3-round stop rule, task-scoped review dispatch).
- **Refutation Loops**: Verifiers try to *refute* candidates; stop after 2 rounds with zero new findings; deduplicate against `.archon/dead-ends.md`.
- **Outer-Loop `/goal` Judge**: Tool-less evidence-only Judge (`done | continue | blocked | paused | wait`); 3 stalls -> auto-pause; 50-round cap.
- **Shared Worktree State**: All git/Orca worktrees share `.archon/` via `git-common-dir` (kill switch, leases, Boss approvals, active TODO lock).
