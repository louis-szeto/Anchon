---
name: verification-loop
description: Runtime & formal verification: Feature Map, create/maintain-verification-skill, /no-comments, benchmark checklist, Lean 4 audit, and scorecard.
---

# Verification Loop (70% Effort Target)

See `playbooks/verify/SKILL.md`, `playbooks/verify-and-score/SKILL.md`, and `playbooks/harness-gym/SKILL.md` for deep playbooks.

1. **`/create-verification-skill`**: Interview the repo (not the user). Scaffold `docs/verification/FEATURE_MAP.md` + reusable CLI driver (`verify-<app>`). Prove the check works with a deliberate break-test before handoff.
2. **`/maintain-verification-skill`**: Audit Feature Map & verification scripts against current code. **Only edit verification files — never edit product code or weaken assertions.** Output: `PASS | UPDATED_HARNESS | PRODUCT_BUG`.
3. **Back-Pressure Static & Formal Gates**: Deterministic back pressure catches bugs before human eyes — `no_comments_check.py`, `archon lean-check` (zero `sorry`/`admit`/`axiom`/`unsafe`/`extern`), `archon sandbox -- <cmd>`, benchmark checklist, and `archon score` (0-100; prod swarm requires `>= 90`).
4. **HarnessGym Tool Registry**: Promote reusable debugging/eval scripts via *Attempt -> Reflect -> Build -> Qualify -> Replay* into `.archon/tools/REGISTRY.md`.
