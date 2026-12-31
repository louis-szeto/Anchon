---
name: maintenance-and-updates
description: Self-update harness (seed registry + new source discovery), security/API standards, and 8 weekly routines including Sleep Consolidation.
---

# Maintenance, Updates & Weekly Routines

See `playbooks/update-harness/SKILL.md`, `templates/UPDATE_SOURCES.json`, `playbooks/update-standards/SKILL.md`, and `playbooks/weekly-routines/SKILL.md` for deep playbooks.

- **`/update-harness`**: Audit `templates/UPDATE_SOURCES.json` seed repos/talks **plus discover new popular frontier sources**; refresh `MODEL_ROUTING.json` defaults while preserving user overrides; **subtract** obsolete prose; keep `archon test` + `archon prompt-audit` green.
- **`/update-standards`**: Refresh UI/protocol/cybersecurity/API standards, retroactively re-scan existing code, and file follow-up issues on `TODO_BOARD.md`.
- **`/archon-routines`**: Goal-oriented weekly routines — (1) dead code, (2) app fuzzing, (3) shipped feature-flag cleanup, (4) flaky tests, (5) CI speed, (6) bundle/latency, (7) doc sync, (8) **Sleep Consolidation** for `docs/memory/`.
