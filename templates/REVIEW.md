# Code Review Instructions (REVIEW.md)

*Injected at highest priority into `/code-review` agents (distinct from `AGENTS.md`/`CLAUDE.md`).*

## Severity Calibration
- **Important (Blocking)**: Real functional bugs, logic/concurrency races, security or multi-tenant data-leakage vulnerabilities, broken `DONE.md` acceptance criteria, or missing error handling on critical paths.
- **Nit (Non-blocking, max 5 per PR)**: Minor naming or readability suggestions. Style/formatting belongs to deterministic linters—do not report formatting nits.
- **Pre-existing**: Tag pre-existing tech debt explicitly so PR scope never bloats.

## Scope & Skip Rules
- Skip generated files, lockfiles, and vendor bundles.
- Only block a PR when backed by concrete reasoning or reproduction evidence.

## Mandatory Effort Tier Routing
- `/code-review low` (~30s): Trivial 1-line fixes or doc edits.
- `/code-review medium` (default, ~2–3m): Routine everyday PRs.
- `/code-review high` (~5–8m, 5 parallel angles): Standard feature PRs before push.
- `/code-review xhigh` (~10–15m, max recall): Mandatory for auth, billing, multi-tenancy, IAM/IaC, security, and `kernel-lean/` boundaries.
