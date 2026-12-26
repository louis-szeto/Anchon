---
name: weekly-routines
description: Configures and runs Boris Cherny's 7 scheduled weekly maintenance Routines (/schedule / cloud routines) using goal-oriented delegation and quantified performance targets.
---

# Weekly Maintenance Routines (Cloud Scheduled Tasks)

Use goal-oriented prompts (state the target outcome, trusted data sources, and cadence—never micro-script intermediate steps for frontier models). Schedule via `/schedule` or `claude.ai/code/routines` once your main branch is protected and CI gates are green.

## The 7 Weekly Routines
1. **Delete Dead Code**: Locate unreachable modules, unused exports, and orphaned assets; verify zero references across repos/MCP; open a small cleanup PR.
2. **App Fuzzing & Crash Hunting**: Run randomized/property-based fuzzing against staging/local builds to uncover crashes or unhandled exceptions; file reproducible failing tests and fix PRs.
3. **Inline Shipped Feature Flags**: Identify feature flags rolled out to 100% for > 30 days; inline the winning branch and delete stale experiment code.
4. **Fix Flaky Tests**: Pull CI historical failure datasets via GitHub MCP, locate root causes behind flaky tests, fix them thoroughly, and verify stability.
5. **Optimize CI Speed (Quantified Target)**: Profile CI pipeline stages and iterate until P90 CI runtime stays below target (e.g., `< 5 minutes`).
6. **Shrink Bundle Size & Latency (Quantified Target)**: Profile bundle size and key user interactions (e.g., `< 500ms` click-to-render from `docs/PRODUCT.md`) and open measured optimization PRs.
7. **Synchronize Documentation**: Compare `docs/context/SYSTEM_MAP.md`, `GLOSSARY.md`, `docs/standards/services/`, and `README.md` against recent merged commits and open a doc-sync PR.

## Safety Rule
Routines run under your user identity—always keep branch protection on `main`, never allow routines to self-merge one-way-door diffs (IAM, migrations, security waivers), and inspect the first 2–3 runs personally before letting them run unattended.

### 8. Sleep Consolidation ("Nobody Is Watching" Memory Maintenance)
- **Goal**: Consolidate cross-session memory (`docs/memory/`) and promote recurring workflows into reusable skills or `.archon/tools/` entries.
- **Trusted Sources**: Recent session handoffs (`.archon/handoff-latest.md`), merged PRs, `docs/memory/MEMORY.md`, `.archon/dead-ends.md`.
- **Action**: Add newly verified facts (one per file), update changed invariants, delete stale entries, merge duplicates, reject any secret-like strings, and propose skill/tool extractions for patterns repeated >= 3 times.

