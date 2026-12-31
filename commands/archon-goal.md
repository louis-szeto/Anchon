---
description: Convert a natural-language objective into a structured /goal + immutable verifier spec and run a judged outer-loop hillclimb.
---

Load `playbooks/goal-hillclimb/SKILL.md`.
1. Read the Boss's natural-language goal, constraints, and desired outcome.
2. Draft a concrete `/goal` specification: machine-checkable verifier command, reference oracle (if any), held-out eval path, max rounds (<= 50), and budget ceiling.
3. Present the `/goal` specification to the Boss for approval before launching any autonomous rounds.
4. Once approved, run the outer loop with an independent tool-less Judge after every round (`done | continue | blocked | paused | wait`), auto-pausing on 3 stalls or any verifier-tampering attempt.
