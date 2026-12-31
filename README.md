# Archon (v1.8.0)

**Per-project opt-in (default OFF), zero-UI autonomous SaaS engineering harness** for **Claude Code**, **Codex**, **Antigravity**, and **Orca** multi-worktree/multi-model setups.

You stay the **Boss** (making product, architecture, security, cost, and scope decisions); agents run everything else deterministically inside isolated worktrees.

## Synthesized Credits
- **[Superpowers (`obra/superpowers`)](https://github.com/obra/superpowers)** — Worktree isolation, strict TDD, brainstorming rebuild design, and task-scoped review dispatch.
- **[Matt Pocock Skills (`mattpocock/skills`)](https://github.com/mattpocock/skills)** — `/grill-me`, `GLOSSARY.md` + ADRs, `to-tickets` blocking-edge DAG, `implement-spec` ready-frontier concurrency, `wayfinder` decision maps, `improve-codebase-architecture` deepening scan, and session-end `retro`.
- **[Lauren Tan `pstack` (`cursor/plugins/tree/main/pstack`)](https://github.com/cursor/plugins/tree/main/pstack)** — Inverted trust pyramid, `/no-comments`, `/no-prose`, `/unslop`, `/in-your-own-words`, `/benchmark-checklist`, `/create-verification-skill`, `/maintain-verification-skill`, Pyramid v2 lean 6-skill core, and stale-default model migration preserving user overrides.
- **[Dex Horthy — 12-Factor Agents (`ai.engineer`)](https://ai.engineer/speakers/dex-horthy)** — Tool calls as proposals + deterministic dispatcher, pause/resume owned state, forward vs. back pressure, isolated research contexts (not fictional personas), and concrete plan review (schema/types/signatures) before code multiplies.
- **[Boris Cherny Late-2026 Claude Code Workflow](https://www.claude-cn.org/posts/claude-code-boris-cherny-workflow-late-2026)** — Principle Triad (`PRODUCT.md`, `DESIGN.md`, `SECURITY.md`), `REVIEW.md`, tiered `/code-review`, nested `verify`, Auto Mode + deny rules, MCP standardization, and weekly routines.
- **Frontier 4-Layer Swarm Architecture (`Google XLA` / `HarnessGym` / `Cursor` / `Anthropic` / `OpenAI`)** — 3-role hierarchy (`Planner` -> `Sub-Planner` -> `Implementer` + `Verifier`), refutation loops, 3-layer memory, and tool-less evidence-only `/goal` Judge.
- **SaaS Steward v1.1.0 (Zero-UI Hardening)** — OpenSSH Ed25519 Boss approvals, `--dry-run`/`--hosts`/`doctor`, disjoint-path swarm leases, `.archonignore` + SHA-256 trace invalidation, weighted decision matrix, strict Lean 4 hole/axiom audit, Bubblewrap sandbox, and read-only stdio MCP server.

## One-Time Install / Upgrade (Default OFF Globally)
```bash
unzip archon-github-repo.zip
cd archon-repo
./install.sh
```
Installs only `~/.local/bin/archon` (and cleans stale `skills/`, `commands/`, and `playbooks/` inside `~/.archon/` on upgrade). Zero global `~/.claude`, `~/.codex`, or `~/.agents` configs are touched. Every project stays **OFF** until opted in:

```bash
cd /path/to/your-project
archon on --mode brownfield --task-trigger manual   # or --mode greenfield
# Optional: --hosts claude,codex,antigravity --dry-run
```

## Lean 6-Skill Core (`skills/` — Pyramid v2)
Only 6 ultra-lean skills stay always-loaded; full deep references live on disk under `playbooks/` for on-demand loading.

| Skill (`skills/<name>/SKILL.md`) | Role |
| :--- | :--- |
| **`archon-core`** | Autopilot entry: Stage 0A/0B mapping, Boss-Decides, 40% cache-safe compaction, 3-layer memory, Shift-Left gating. |
| **`principles-and-goals`** | Falsifiable *"When A and B conflict, choose A because..."* tie-breakers, 4-part `docs/GOALS.md`, and Shift-Left acceptance. |
| **`swarm-orchestrator`** | Hierarchical `Planner -> Sub-Planner -> Implementer + Verifier` worktree swarm, DAG ready-frontier dispatch, `wayfinder` maps, isolated contexts, cross-model review, `/goal` Judge. |
| **`verification-loop`** | Feature Map (`docs/verification/FEATURE_MAP.md`), `/create-verification-skill`, `/maintain-verification-skill`, back-pressure gates, `/no-comments`, benchmark checklist, Lean 4 audit, `HarnessGym` tool registry. |
| **`codebase-and-prompt-cleanup`** | One-click swarm workflow (`/archon-cleanup`) for deepening scan, lints first, `/unslop`, dead code, `AGENTS.md`/`CLAUDE.md`/skill dieting, and ranked `retro`. |
| **`maintenance-and-updates`** | `/update-harness` (persisted `templates/UPDATE_SOURCES.json` + dynamic new-source discovery + model migration), `/update-standards`, and 8 weekly routines (including Sleep Consolidation). |

## Self-Updating Source Registry
Running `/update-harness` automatically checks **`templates/UPDATE_SOURCES.json`** (seed repos, Matt Pocock YouTube, Lauren Tan interviews, Dex Horthy, and `https://ai.engineer/#top-talks` / AI Engineer MCP) **and** runs `discover_new_sources` web searches to find newly popular frontier practices so the seed list never goes stale.

## Slash Commands (`commands/`)
- `/archon-task <ID>` — Run the full Archon workflow for **one** TODO task (runs `/in-your-own-words` + Shift-Left check automatically; pass `--quick` to skip on 1-line fixes).
- `/archon-cleanup` — One-click swarm cleanup of codebase (deepening scan, lints first, `/unslop`, dead code) + system prompt/skills (`/no-prose`).
- `/in-your-own-words` — Restate goal, non-goals, edge cases, and Shift-Left verdict before coding.
- `/no-prose` — Convert enforceable prose rules into deterministic lints/types/scripts and delete platitudes.
- `/create-verification-skill` — Interview the repo to scaffold `docs/verification/FEATURE_MAP.md` + reusable CLI driver with break-test proof.
- `/maintain-verification-skill` — Sync verification harness only (never edits product code or weakens assertions).
- `/archon-map`, `/archon-goal`, `/archon-routines`, `/archon-status`, `/archon-stop`, `/update-harness`, `/update-standards`.

## CLI Reference (`archon <command>`)
- `on [--mode brownfield|greenfield] [--hosts claude,codex,antigravity] [--task-trigger manual|auto] [--dry-run]`
- `off` | `status` | `doctor` | `stop` | `resume`
- `map [--detect-only]` — Detect graph/memory systems, skip tests, honor `.archonignore`, track SHA-256 `changed_since_last_map`.
- `score` — Deterministic 0–100 readiness scorecard (prod swarm gated on `>= 90`).
- `prompt-audit` — Pyramid v2 always-loaded token-budget & platitude auditor.
- `todo <import|add|list|run|done|block>` — Per-project TODO board & manual single-task workflow trigger.
- `lease <claim|release|status>` — Disjoint-path swarm lease manager (default cap 3, max 16).
- `route <show|for|check>` — Orca multi-model tier routing & cross-model reviewer independence check.
- `worktree-sync` — Sync host skills/commands/settings in a fresh git/Orca worktree (all `.archon/` state is shared automatically via `git-common-dir`).
- `enroll-key <pubkey>` | `approve <scope> <digest> --sig <sig>` — Optional OpenSSH Ed25519 Boss approvals.
- `decide <options.json>` — Weighted decision matrix (`sum(weight * score) / 5`) with hard vetoes & sensitivity flips.
- `lean-check` | `sandbox -- <cmd>` | `mcp-serve` | `test`.

## Verification
```bash
archon test          # 32 end-to-end tests (zero dependencies)
archon prompt-audit  # verify 6-skill token budget & 0 platitudes
```
