---
description: Restate requirements, edge cases, non-goals, and Shift-Left Principles/Goals verdict in your own words before editing code.
---

Before modifying any file, output a concise echo-back:
1. **Goal & Non-Goals** (what is explicitly in scope vs. out of scope).
2. **Edge Cases & Failure Modes** (auth/tenant, empty/malformed inputs, concurrency, rollback).
3. **Shift-Left Check** against `docs/PRODUCT.md`, `DESIGN.md`, `SECURITY.md`, and `docs/GOALS.md` (metric + what must NOT degrade).
4. **Verdict**: `PASS` | `REVISE` | `REJECT` | `ASK BOSS` (1 question + recommended option).

Do not write code until ambiguities are resolved with the Boss.
