---
name: goal-hillclimb
description: Outer-loop /goal hillclimbing engine with an independent tool-less evidence-only Judge (3-stall auto-pause, 50-round cap) and 6 anti-reward-hacking rules for long-running autonomous optimization and feature delivery.
---

# Outer-Loop `/goal` Hillclimbing & Evidence-Only Judge

Use this skill when running multi-round autonomous objectives (performance optimization, test-coverage climb, bug-bash, or multi-slice delivery).

## 1. Define the Goal & Verifier First (Boss Sign-Off Required)
Never start an outer loop before the verifier exists. Convert the Boss's natural-language objective into:
- **Target Metric / Acceptance Contract** (machine-checkable script in `.archon/verifiers/`).
- **Reference Oracle** (golden baseline, shadow endpoint, or Lean 4 spec, if applicable).
- **Held-Out Eval Set** (`evals/heldout/`, invisible to workers).
- **Stop & Budget Limits** (max rounds <= 50, token/cost ceiling, kill-switch `.archon/STOP_ALL_WRITES`).

Ask the Boss to approve the generated `/goal` spec before launching.

## 2. Independent Evidence-Only Judge (OpenCode Oct 2026 Pattern)
After **every** worker round, invoke a separate **tool-less Judge** pass (same or different model family, zero tools) that returns exactly one status: `done | continue | blocked | paused | wait`.

Mandatory Judge axioms:
- **"The assistant claiming the goal is met is not evidence."**
- **"Activation is not evidence; a recorded call/output is."**
- **"When in doubt, answer `continue`."**

Stall & safety guards:
- A round with **zero tool calls** OR the **same failure/blocker reason repeated** counts as **1 stall**.
- **3 stalls -> auto-pause** and escalate to the Boss with the minimal diagnostic diff.
- **Hard cap: 50 rounds** per `/goal` invocation.

## 3. Six Rules to Prevent Reward Hacking (HarnessGym / XLA / Sakana DGM / METR)
1. **Immutable Verifiers**: `PreToolUse` blocks workers from editing `.archon/verifiers/`, `scripts/score_repo.py`, `.archon/SCORE_RUBRIC.json`, `benchmarks/`, or `evals/heldout/`. Score runs independently even if a worker times out; keep only the best checkpoint.
2. **Reference Oracle**: Diff candidate behavior against a known-good oracle whenever possible.
3. **Shape the Reward**: Steer away from trivial/noisy wins (e.g., easy assertion crashes) toward high-value silent correctness or end-to-end latency gains.
4. **Small Patches + Minimal Repro + Regression Test**: Every fix must include a test that fails on trunk and passes with the patch, screened by an adversarial review swarm before human merge.
5. **Cross-Model Review**: Use a distinct model family to review high-impact changes (e.g., Claude Opus implements, Gemini or Codex reviews).
6. **Codify Implicit Conventions**: Whenever a reviewer catches a cross-module invariant violation, convert it into a deterministic check or lint rule immediately.
