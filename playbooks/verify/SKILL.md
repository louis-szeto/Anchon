---
name: verify
description: End-to-end real-surface verification skill (Boris Cherny pattern). Boots the actual app, container, browser, or simulator, actively tries to break the change, and records concrete command/visual evidence before declaring any task done. Supports nested per-subsystem .claude/skills/verify/ overrides in large repos.
---

# End-to-End Verify Skill (Nested Subsystem Pattern)

Never declare a task complete based on static code reading or unit tests alone.

## Procedure
1. **Check for a nested subsystem `verify` skill or `VERIFY.md`**: In large monorepos or giant SaaS codebases, check if the directory under edit defines its own `.claude/playbooks/verify/SKILL.md` or `VERIFY.md`. Use the most specific one.
2. **Boot the real artifact**:
   - **Frontend / Web**: Launch the app and drive real user flows (Chrome extension / Playwright), inspecting console errors, network requests, and rendered layout.
   - **Backend / API**: Boot the service in Docker / local stack with real dependencies and exercise endpoints end-to-end.
   - **Mobile**: Build and verify inside the iOS/Android simulator.
3. **Actively try to break it**: Test boundary conditions, malformed inputs, auth/tenant isolation, error recovery, and performance targets (e.g., latency thresholds from `docs/PRODUCT.md`).
4. **Capture proof**: Record the exact commands run and observed pass/fail outputs in `DONE.md` / PR description. If no `verify` recipe existed yet, persist the working verification steps into `VERIFY.md` (or a nested `.claude/playbooks/verify/SKILL.md`) so every future session reuses it automatically.
