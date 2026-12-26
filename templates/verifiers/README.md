# Immutable Verifiers & Held-Out Evals

Files under `.archon/verifiers/` (and `scripts/score_repo.py` / `.archon/SCORE_RUBRIC.json`) are **write-protected** by Archon's `PreToolUse` hook during autonomous runs (`ARCHON_BOSS_APPROVED=1` required to edit).

## Anti-Reward-Hacking Invariants
1. **Never edit timing, grading, or assertion harnesses** from inside an optimization or feature-building agent.
2. **Held-out cases**: Place private acceptance/regression tests under `evals/heldout/` that worker agents never inspect.
3. **Fresh-input re-validation**: Re-validate timing and correctness on newly generated inputs every run.
4. **Reference oracle**: When refactoring or optimizing, diff outputs against a golden baseline or formal Lean 4 spec.
