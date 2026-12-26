---
name: swarm-execute-review
description: Scale-adaptive multi-agent swarm orchestration with Cursor 3-role hierarchy (Planner/Sub-Planner/Worker/Judge), OpenCode refutation patterns, isolated git worktrees, anti-collision oracles, zero-token wait loops, and cross-model adversarial peer review.
---

# Swarm Execution & Adversarial Peer Review

## 1. When Is a Swarm Worth It? (Cost & Parallelism Gate)
Multi-agent swarms consume ~15x the tokens of standard chat (vs. ~4x for a single agent). Do **not** trigger spurious parallelism:
- **1 slice or tightly coupled shared context** -> Stay single-agent.
- **2-8 independent vertical slices** -> Subagents-as-tools in isolated git worktrees, returning JSON-Schema summaries so the lead's context stays clean.
- **10+ slices or multi-day brownfield refactor** -> **Hierarchical 3-Role Swarm** (Cursor Jan 2026 / Google XLA session-tree pattern).
- **Boss Budget Gate**: Always confirm with the Boss before launching >5 concurrent workers.

## 2. Scale-Adaptive Topology (Why Flat Teams Break)
Flat equal-peer teams using file locks degrade at scale (lock starvation and risk-averse tiny edits). Use the **3-Role Hierarchy** for large runs:
1. **Planner (recursive)**: Reads `docs/context/SYSTEM_MAP.md` and code, splits work into disjoint vertical slices, and spawns **Sub-Planners** for large subsystems.
2. **Worker**: Runs in its own isolated git worktree (`git worktree add`) and, where applicable, an isolated app instance with dedicated logs/metrics (OpenAI pattern). Executes strict TDD, zero comments, and returns structured JSON evidence.
3. **Judge**: Evaluates round completion strictly on evidence (never worker self-attestation) and decides `done | continue | blocked | paused | wait`.
4. **Periodic Fresh Restarts**: Restart planner/worker sessions periodically to prevent drift and tunnel vision; state lives in git, `docs/memory/`, and `.archon/checkpoints/`.

## 3. Three Frontier Swarm Patterns (OpenCode / Google XLA)
- **Wide Net, Then Refute**: Finder agents propose candidate bugs/fixes; independent verifier agents try to **refute** each candidate (verifiers trying to refute catch far more real issues than verifiers trying to confirm). Keep only survivors.
- **Compare Solutions**: For high-stakes architecture or perf hotspots, spawn 2-3 workers with distinct approaches, score against the immutable verifier, and keep the winner.
- **Loop Until Nothing New**: Stop after **2 consecutive rounds** with zero new findings. Deduplicate against ALL prior results—including rejected ones in `.archon/dead-ends.md`—so loops always terminate.

## 4. Long-Running Stability Controls
- **Anti-Collision Oracle Slicing** (Carlini GCC-oracle pattern): Partition failures/files using a reference oracle or module boundary so parallel workers never overwrite each other fixing the same root bug.
- **Resumable Checkpoints**: Orchestrate multi-stage runs via scripts that log each step to `.archon/checkpoints/` so crashes resume from the last checkpoint.
- **Zero-Token Waiting**: Never burn LLM turns polling CI or builds. Run a lightweight watcher script that sleeps until tests/builds finish and wakes an agent only when the condition triggers.
- **Shared Safety Invariant** (Google XLA): *"Fix root causes, never disable tests, and take no externally visible action without human (Boss) approval."*

## 5. Independent Adversarial Peer Review (3-Round Stop Rule)
- Every PR/slice faces an independent reviewer (ideally a **different model family**, e.g., Claude builds, Gemini or Codex reviews: *"different models are like different scientists; copies of one model are like clones of one person"*).
- Follow `REVIEW.md` and tiered `/code-review` (`low` / `medium` / `high` / `xhigh` for auth, billing, IAM, cryptography).
- Cap review-fix ping-pong at **3 rounds**; if unresolved, escalate to the Boss with the minimal diff and trade-offs.
