---
name: prod-devops-swarm
description: Outer-loop autonomous production DevOps swarm (Lauren Tan pattern). Strictly gated on clean-codebase score >= 90 and revert rate < 1%. Hunts prod/staging issues, files tickets, and runs verified fix-PR swarms.
---

# Production DevOps Swarm (Outer Loop)

## Hard Prerequisite Gate
NEVER enable this loop on a messy codebase. Verify:
1. `archon score` >= 90
2. Rolling 30-day revert rate < 1.0%
3. `.archon/config.json` has `"prod_devops_swarm_enabled": true` (explicitly toggled by the Boss)

## Continuous Operations Loop
1. **Read-Only Observe Layer**: Connect AWS DevOps Agent (isolated read-only Linux sandbox, AWS Organizations, zero `Put`/`Delete`/`Update`/`Create` IAM permissions) plus CloudWatch, Sentry/Datadog, and nightly DAST/fuzzing (OWASP ZAP, Nuclei, AWS Security Agent, AWS Continuum, Promptfoo).
2. **Autonomous Issue Discovery**: After every release, synthetic QA/fuzz agents exercise live staging/prod flows, correlate anomalies with recent deploys/logs, and open structured issues with reproducible failing tests.
3. **Swarm Fix & Cross-Verification**: Dispatch piecewise worker agents in isolated worktrees to fix triaged `AFK`-safe issues; independent verifier agents validate `DONE.md` evidence and 8-layer CI.
4. **Two-Way vs. One-Way Merge Policy**: Reversible two-way-door fixes with full green CI + verifier proof can auto-merge with canary rollback; one-way doors (IAM, networking, schema drops, billing logic, security waivers) always pause for Boss approval.
5. **Watchdog, Daily Sampling & Kill Switch**: Hourly liveness watchdog replaces stalled agents; Boss performs daily QA sampling feeding `retro`; `archon stop` halts all autonomous writes immediately.
