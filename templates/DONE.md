# Active Task Finish Conditions (DONE.md)

The task is ONLY done when every check below passes with concrete command + output evidence (working for N hours is never a finish condition).

1. [ ] Observable behavior 1 verified by automated test + real-surface run
2. [ ] Zero regressions on existing critical path tests
3. [ ] `no_comments_check.py` passes with 0 violations
4. [ ] All 8 PR CI security/quality gates green (plus `lake build` if `kernel-lean/` touched)
5. [ ] Independent second-model / separate-agent adversarial review passed (0 evidence-backed blockers)

## Explicitly Out of Scope
- [List what the agent must NOT touch or add]
