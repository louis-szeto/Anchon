---
name: principles-and-goals
description: Lauren Tan's 3-pillar decision core: falsifiable tie-breaker Principles, 4-part Goals, and Shift-Left empirical acceptance.
---

# Principles, Goals & Shift-Left Acceptance

1. **Design Principles (`docs/PRODUCT.md`, `DESIGN.md`, `SECURITY.md`)**:
   - Every rule uses: *"When A and B conflict, choose A because [concrete lesson/risk]."*
   - Never add platitudes or rules the model already follows by default.
2. **Project Goals (`docs/GOALS.md`)**:
   - Every target needs 4 fields: **metric**, **baseline**, **target**, and **must NOT degrade** (prevents Goodharting).
3. **Shift-Left Empirical Acceptance (Before Editing Code)**:
   - Filter every proposed change/idea against Principles first, then Goals using concrete evidence.
   - Return exactly one verdict: **`PASS`** (proceed), **`REVISE`** (adjust plan), **`REJECT`** (violates principle), or **`ASK BOSS`** (1 unresolved question + recommendation).
   - Run `/in-your-own-words` to restate scope, edge cases, and non-goals before coding.
