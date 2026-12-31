---
description: Sync Feature Map and verification harness with recent code changes without ever modifying product code or weakening checks.
---

Load `skills/verification-loop/SKILL.md`.
1. Run `archon map` and inspect `changed_since_last_map` against `docs/verification/FEATURE_MAP.md`.
2. Update stale selectors, routes, or CLI invocations **inside verification files only**.
3. **Hard rule**: NEVER edit product code or soften assertions to make a failing check pass.
4. Report each journey as `PASS`, `UPDATED_HARNESS`, or `PRODUCT_BUG` (with minimal repro steps).
