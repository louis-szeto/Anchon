# Archon Qualified Tool Registry (HarnessGym Pattern)

> *"The conversation resets; the registry does not."* — Patrick Toulme (`HarnessGym`)

Reusable project-specific diagnostic, benchmark, profiling, and verification tools built by agents live in `.archon/tools/` once they pass clean-workspace qualification.

## Lifecycle
1. **Attempt**: Execute main task in a fresh session.
2. **Reflect** (same session): Identify the single tool that would make the next attempt fastest.
3. **Build**: Implement only that tool with deterministic tests.
4. **Qualify**: Copy a clean workspace + the tool to a fresh directory and run tests there.
   - Pass -> Register below and keep in `.archon/tools/`.
   - Fail -> Quarantine under `.archon/tools/quarantine/` (retained as audit evidence, never exposed to future sessions).
5. **Replay**: Next session starts fresh with all qualified tools available.

## Qualified Tools
| Tool | Purpose | Deterministic Test Command | Qualified Date |
| :--- | :--- | :--- | :--- |
| *(none yet)* | — | — | — |
