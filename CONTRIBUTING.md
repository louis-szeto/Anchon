# Contributing to Archon

1. Follow the Inverted Trust Pyramid: prefer deterministic lints, hooks, and scripts over adding prose to `AGENTS.md`.
2. Keep every skill modular inside `skills/<skill-name>/SKILL.md` with valid YAML frontmatter (`name`, `description`).
3. Keep all hooks and scripts portable across macOS and Linux, respecting `.archon/config.json` (`enabled: true|false`).
4. Run the repository validation workflow (`bash -n`, `py_compile`, JSON schema check) before opening a PR.
