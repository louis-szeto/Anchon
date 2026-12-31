---
description: Strip bloated prose rules, platitudes, and explanatory comments; convert enforceable rules into lints, types, or CLI scripts.
---

1. Run `archon prompt-audit` and `python3 scripts/no_comments_check.py --diff` (or `--all` in greenfield).
2. For each bloated rule, platitude, or repeated agent mistake:
   - If mechanically checkable -> write a deterministic lint/type/script check and **delete** the prose line.
   - If already handled by the model by default -> **delete** it.
   - If it requires judgment -> rewrite as *"When A and B conflict, choose A because [lesson]."*
3. Report the before/after estimated token savings from `archon prompt-audit`.
