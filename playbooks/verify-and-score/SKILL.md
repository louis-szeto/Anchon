---
name: verify-and-score
description: Enforces Lauren Tan's Inverted Trust Pyramid (~70% verification effort, zero comments, deterministic numeric rubric scores, 8+2 cyber-first CI, optional Lean 4 verified kernel) combined with Boris Cherny's risk-tiered /code-review (low/medium/high/xhigh), /simplify, REVIEW.md, and Auto Mode + hard-deny guardrails.
---

# Verification, Tiered Code Review & Optional Lean 4 Kernel

## 1. Inverted Trust Pyramid Priority (Fix at the Highest Layer Possible)
1. **Lean 4 Verified Kernel & Safe APIs**: Isolate catastrophic invariants (multi-tenant isolation, RBAC/Cedar, billing/ledger state machines, crypto protocols) in `kernel-lean/` (or Rust + Aeneas/Hax). Require `lake build` with **zero `sorry`**. Ban footgun APIs in app code.
2. **Deterministic Lints, Types & Hooks**: Run `no_comments_check.py`, Biome/Ruff, strict typecheck, Semgrep, CodeQL, OSV-Scanner, Gitleaks, Checkov, Trivy. Pair Claude Code **Auto Mode** (classifier catches ~89% of dangerous tool calls and removes approval fatigue) with Archon's **hard-deny `PreToolUse` hook** for prod DBs, secrets, IAM, and governance files (closing Auto Mode's ~7–11% residual leakage).
3. **End-to-End Verify & Tiered `/code-review`**:
   - Run the subsystem `verify` skill (`playbooks/verify/SKILL.md`) to prove real-surface behavior.
   - Run `/simplify` for automated code-smell cleanup (separate from bug hunting).
   - Run `/code-review` governed by `REVIEW.md` at the risk-appropriate effort tier:
     - **`low`** (~30s, 1 agent): Trivial 1-line fixes or doc edits.
     - **`medium`** (~2–3m, 2–3 agents): Routine everyday PRs.
     - **`high`** (~5–8m, 5 parallel angles + verification): Standard feature PRs before push.
     - **`xhigh`** (~10–15m, 5 angles × 8 candidates + vote + sweep): **Mandatory** for auth, billing, multi-tenancy, IAM/IaC, `docs/SECURITY.md` trust boundaries, and `kernel-lean/`.
   - Cross-check critical diffs with a second model family (Claude Code ↔ Codex).
4. **Thin Text Rules (`AGENTS.md` + `docs/PRODUCT|DESIGN|SECURITY.md`)**: Keep short; periodically subtract obsolete prose rules.
5. **Boss Gates**: Reserved for one-way doors and daily QA sampling.

## 2. Numeric Gate (`archon score`)
- `< 70`: Hard block—fix structural gaps before merging.
- `70–89`: Inner-loop PRs allowed with Boss review.
- `>= 90` (plus revert rate `< 1%`): Eligible to unlock `prod-devops-swarm` and automated weekly routines.
