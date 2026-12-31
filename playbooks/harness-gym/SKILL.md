---
name: harness-gym
description: Cross-run tool registry workflow (Attempt -> Reflect -> Build -> Qualify -> Replay) inspired by Patrick Toulme's HarnessGym so agents retain qualified debugging, benchmarking, and verification tools across fresh sessions.
---

# HarnessGym — Cross-Run Qualified Tool Registry

> *"The conversation resets; the registry does not."* — Patrick Toulme

The gap between a generic coding agent and a domain expert is usually missing specialized tools (profilers, schema diffing scripts, parameter sweeps, held-out eval runners), not raw model intelligence.

## 5-Phase Tool Retention Loop
1. **Attempt**: Execute the primary engineering task in a clean session using existing tools in `.archon/tools/`.
2. **Reflect (Same Session)**: Before resetting context—while concrete friction is still in working memory—ask one question:
   > *"Which single tool would make the next iteration of this task fastest and most reliable?"*
3. **Build**: Implement **only that one tool** with deterministic unit/integration tests and clear CLI usage.
4. **Qualify (Clean-Workspace Isolation)**:
   - Copy a clean workspace + the candidate tool into a fresh temporary directory.
   - Run the deterministic test suite there.
   - **If PASS**: Move the tool to `.archon/tools/<tool_name>`, document its command and test in `.archon/tools/REGISTRY.md`.
   - **If FAIL**: Quarantine the candidate under `.archon/tools/quarantine/<tool_name>` with failure logs (kept as audit evidence, **never** exposed to future sessions).
5. **Replay**: Launch the next task session fresh with the updated `.archon/tools/REGISTRY.md`.
