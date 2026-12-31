---
description: "Exhaustively map the existing codebase (skipping tests) using detected graph/memory systems (code-graph, graphify, code-nexus, Obsidian, custom RAG) or Archon's built-in cartographer, saving docs/context/ for spec building."
---
Execute `playbooks/codebase-cartography/SKILL.md` in full. First detect existing memory/graph systems via `archon map --detect-only` and ask the Boss if needed, then populate `docs/context/SYSTEM_MAP.md`, `docs/context/SERVICE_CATALOG.md`, and `GLOSSARY.md` to power `/grill-with-docs` and specs.
