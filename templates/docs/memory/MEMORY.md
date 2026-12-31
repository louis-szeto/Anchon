# Team Memory Index (One Fact Per File)

This file is an **index only**. Store one verified fact, architectural invariant, or convention per file under `docs/memory/<slug>.md`.

## Rules (OpenCodeMAX / Anthropic Memory Pattern)
- Never dump prose or raw session transcripts here; link to atomic files.
- Update or delete stale facts immediately when code or decisions change.
- **Secret Guard**: Archon's `PreToolUse` hook rejects any write under `docs/memory/` containing API keys, tokens, private keys, or credentials.
- Consolidated periodically by **Routine #8 (Sleep Consolidation)** in `playbooks/weekly-routines/SKILL.md`.

## Indexed Facts
- *(Add links as `[Short Title](./slug.md)` as verified project facts accumulate.)*
