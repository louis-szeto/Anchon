# Project Constitution — Archon (Keep Lean, Never Auto-Generate via /init)

## Boss Decision Rule
- Always ask the Boss (1 question at a time + recommended option) on architecture, product/UX, scope, pricing/cost, security, or ambiguity. Never silently decide.

## Deterministic Commands (Shared Across Claude Code, Codex & Antigravity)
- Codebase Cartography & Memory Detect: `archon map`
- Readiness Score: `archon score`
- No-Comments Check: `python3 ~/.archon/scripts/no_comments_check.py --diff` (or `--all` in greenfield)
- Verify All: `make verify` (replace with your project's lint + typecheck + test + security command)
- Lean 4 Kernel (optional): `cd kernel-lean && lake build` (zero `sorry` allowed)

## Core Non-Negotiables
1. Read `docs/context/SYSTEM_MAP.md`, `GLOSSARY.md`, and `docs/standards/services/` before grilling specs or coding.
2. Never add explanatory comments in code—express intent via types, naming, and lints.
3. Every task requires observable pass/fail finish conditions in `DONE.md` with command output proof.
4. Every recurring agent mistake must become a lint rule, Semgrep rule, API wrapper/ban, or hook—never just another line here.
