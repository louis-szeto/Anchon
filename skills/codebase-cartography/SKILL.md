---
name: codebase-cartography
description: Exhaustively maps an existing codebase or giant SaaS (skipping tests and noise) to understand every service, module, data flow, and boundary. First detects existing graphical/memory systems (code-graph, graphify, code-nexus, Obsidian, custom RAG) or asks the Boss, then saves durable context docs in docs/context/ to power /grill-with-docs and specification building.
---

# Codebase Cartography & Graphical Memory Reader

Use this skill automatically before planning or refactoring on any existing codebase (`brownfield`), or whenever the Boss runs `/archon-map`.

## Purpose
Understand **every corner of what the software, services, and data flows actually do**—without wasting context reading unit test files, lockfiles, or build artifacts—and persist that understanding into `docs/context/` so Matt Pocock's `/grill-with-docs` and spec-building stages start from complete architectural truth.

## Procedure

### 1. Check Existing Graphical / Code Memory Systems First
Run `archon map --detect-only` (which calls `scripts/map_codebase.py --detect-only`) to look for existing memory backends:
- **code-graph** (`code-graph` MCP / `.code-graph/`)
- **graphify** (`graphify` MCP / `.graphify/`)
- **code-nexus** (`code-nexus` MCP / `.codenexus/`)
- **Obsidian** (`.obsidian/` vault or Obsidian MCP)
- **cognee** or **custom RAG / vector index**

**Boss Check**:
- If one or more memory systems are found, confirm with the Boss which one is authoritative and query it first instead of brute-forcing raw files.
- If none are detected, ask the Boss (1 question): *"Do you already have a code-graph, graphify, code-nexus, Obsidian vault, or custom RAG I should connect to? If not, I'll run Archon's built-in cartographer (`archon map`) and piecewise subagents to build `docs/context/`."*

### 2. Exhaustive Non-Test Structural & Functional Sweep
- Run `archon map` to generate the baseline `docs/context/DEPENDENCY_GRAPH.json` and `docs/context/SYSTEM_MAP.md` (automatically excluding `tests/`, `__tests__/`, `*.test.*`, `*.spec.*`, lockfiles, and build outputs).
- For giant codebases, dispatch **piecewise read-only subagents** (one per top-level service or domain module) so the main session stays well below the **40% context window** limit.
- Each subagent inspects entrypoints, routes/controllers, background jobs/queues, DB schemas/migrations, auth & multi-tenant boundaries, IaC (`infra/`/`terraform/`), and external SDK calls—ignoring test suites.

### 3. Persist Durable Context & Memory Docs
Write and maintain three concise reference documents in `docs/context/` (and sync a summary note into Obsidian / graph memory if configured and approved by the Boss):
1. `docs/context/SYSTEM_MAP.md`: High-level architecture, service boundaries, request/event flows, data stores, and external integrations.
2. `docs/context/SERVICE_CATALOG.md`: Every corner of what each service/module does—responsibilities, inputs/outputs, side effects, invariants, and coupling/tech-debt hotspots.
3. `docs/context/DEPENDENCY_GRAPH.json`: Machine-readable module/service adjacency and external-service map.

Also update `GLOSSARY.md` and `GLOSSARY-MAP.md` with discovered domain terms and canonical code paths.

### 4. Handoff to Spec Building & `/grill-with-docs`
Do NOT modify production code during cartography. Once `docs/context/` is saved, reference it during `/grill-with-docs` so every question asked to the Boss is grounded in the real system and zero redundant questions are asked.
