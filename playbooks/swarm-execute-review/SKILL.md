---
name: swarm-execute-review
description: Scale-adaptive multi-agent swarm orchestration with Cursor 3-role hierarchy (Planner/Sub-Planner/Worker/Judge), Matt Pocock DAG ready-frontier dispatch, Dex Horthy 12-Factor Agents patterns, Superpowers task-scoped review dispatch, OpenCode refutation patterns, isolated git worktrees, and cross-model adversarial peer review.
---

# Swarm Execution & Adversarial Peer Review

## 1. When Is a Swarm Worth It? (Cost & Parallelism Gate)
Multi-agent swarms consume ~15x the tokens of standard chat (vs. ~4x for a single agent). Do **not** trigger spurious parallelism:
- **1 slice or tightly coupled shared context** -> Stay single-agent.
- **2-8 independent vertical slices** -> Subagents-as-tools in isolated git worktrees, returning concise JSON-Schema summaries so the lead's context stays clean.
- **10+ slices or multi-day brownfield refactor** -> **Hierarchical 3-Role Swarm** (Cursor Jan 2026 / Google XLA session-tree pattern).
- **Boss Budget Gate**: Always confirm with the Boss before launching >5 concurrent workers.

## 2. Scale-Adaptive Topology & DAG Dispatch
Flat equal-peer teams using file locks degrade at scale (lock starvation and risk-averse tiny edits). Use the **3-Role Hierarchy** for large runs:
1. **Planner (recursive)**: Reads `docs/context/SYSTEM_MAP.md` and code, splits work into **tracer-bullet tickets with explicit blocking edges** (`mattpocock/skills` `to-tickets` / `implement-spec`), and spawns **Sub-Planners** for large subsystems.
2. **Ready-Frontier Worker Dispatch**: Dispatch implementer subagents only across the **unblocked ready frontier** for maximum safe concurrency without merge conflicts. Each worker runs in its own isolated git worktree (`git worktree add`) and, where applicable, an isolated app instance with dedicated logs/metrics.
3. **Multi-Session Decision Maps (`wayfinder`)**: Track unresolved cross-session architectural decisions as explicit decision tickets on the tracker rather than burying them in chat transcripts.
4. **Judge**: Evaluates round completion strictly on evidence (never worker self-attestation) and decides `done | continue | blocked | paused | wait`.
5. **Periodic Fresh Restarts**: Restart planner/worker sessions periodically to prevent drift and tunnel vision; state lives in git, `docs/memory/`, and `.archon/checkpoints/`.

## 3. 12-Factor Agents Guardrails (Dex Horthy / HumanLayer)
- **Tool Calls as Proposals**: Models emit structured tool-call proposals; deterministic hooks/controllers inspect, enforce permissions, execute, and curate only relevant results/errors back into context.
- **Pause & Resume Owned State**: Serialize workflow state and pending Boss approvals to `.archon/` so async or interrupted jobs resume cleanly.
- **Forward Pressure vs. Back Pressure**: Incidents and tickets create *forward pressure*; deterministic tests, linters, typechecks, and review checks apply *back pressure* before any human reviews.
- **Isolated Research Contexts (Not Fictional Personas)**: Spawn subagents for isolated context windows that return concise findings — do not invent "frontend/backend/QA" roleplay personas.
- **Concrete Plan Review Before Code Multiplies**: Review explicit plans containing exact schemas, types, and function signatures before spawning parallel implementation workers (prevents "afternoon to read a 1-minute generated doc" slop).

## 4. Three Frontier Swarm Patterns (OpenCode / Google XLA)
- **Wide Net, Then Refute**: Finder agents propose candidate bugs/fixes; independent verifier agents try to **refute** each candidate. Keep only survivors.
- **Compare Solutions**: For high-stakes architecture or perf hotspots, spawn 2-3 workers with distinct approaches, score against the immutable verifier, and keep the winner.
- **Loop Until Nothing New**: Stop after **2 consecutive rounds** with zero new findings. Deduplicate against ALL prior results—including rejected ones in `.archon/dead-ends.md`—so loops always terminate.

## 5. Long-Running Stability Controls
- **Anti-Collision Oracle Slicing** (Carlini GCC-oracle pattern): Partition failures/files using a reference oracle or module boundary so parallel workers never overwrite each other fixing the same root bug.
- **Resumable Checkpoints**: Orchestrate multi-stage runs via scripts that log each step to `.archon/checkpoints/` so crashes resume from the last checkpoint.
- **Zero-Token Waiting**: Never burn LLM turns polling CI or builds. Run a lightweight watcher script that sleeps until tests/builds finish and wakes an agent only when the condition triggers.
- **Shared Safety Invariant** (Google XLA): *"Fix root causes, never disable tests, and take no externally visible action without human (Boss) approval."*

## 6. Independent Task-Scoped Adversarial Peer Review (3-Round Stop Rule)
- Use **task-scoped review dispatch** (`obra/superpowers`): scope each review request to the exact ticket diff, acceptance criteria, and verification output rather than dumping full history.
- Every PR/slice faces an independent reviewer (a **different model family** from `worker_build`, verified via `archon route check`).
- Follow `REVIEW.md` and tiered `/code-review` (`low` / `medium` / `high` / `xhigh` for auth, billing, IAM, cryptography).
- Cap review-fix ping-pong at **3 rounds**; if unresolved, escalate to the Boss with the minimal diff and trade-offs.
