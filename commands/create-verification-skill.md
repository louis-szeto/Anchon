---
description: Interview the repo (not the user) to scaffold a Feature Map and reusable verify-<app> CLI/skill, proven with a deliberate break-test.
---

Load `skills/verification-loop/SKILL.md`.
1. **Interview the repo** (entrypoints, routes, CLIs, docker-compose, test runners) — only ask the Boss what cannot be observed.
2. Scaffold/update `docs/verification/FEATURE_MAP.md` with user-facing journeys, driver commands, and observable pass signals.
3. Generate a reusable CLI/script driver (project-local `.claude/skills/verify-app/SKILL.md` if desired) so future runs avoid token-heavy exploration.
4. **Prove it fails**: Temporarily break one guarded assertion/fixture, confirm the verifier catches it, restore cleanly, and record passing evidence.
