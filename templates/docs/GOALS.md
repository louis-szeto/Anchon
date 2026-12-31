# Project Goals (4-Part Measurable Targets & Non-Regression Guardrails)

Write concrete targets for the project and each active subsystem so agents never optimize blindly or Goodhart a metric.

## Format (All 4 Fields Required)
For every goal, define:
1. **Metric** — exact measurable number or command
2. **Baseline** — current verified value
3. **Target** — desired outcome
4. **Must NOT degrade** — guardrail invariant preventing shortcuts/Goodharting

## Active Goals
| Subsystem | Metric | Baseline | Target | Must NOT Degrade |
| :--- | :--- | :--- | :--- | :--- |
| Reliability | CI pass rate & P90 duration | *(measure)* | 100% pass, P90 < 5 min | Test coverage & security gates |
| Verification | Runtime Feature Map coverage | *(measure)* | 100% core user journeys | Zero skipped/weakened assertions |
| Prompt Diet | Always-loaded context (`archon prompt-audit`) | *(measure)* | <= 6 core skills, <= 4000 est. tokens | Boss-Decides & safety guardrails |
| Code Health | New comment violations (`no_comments_check.py`) | 0 | 0 | Existing public API compatibility |
