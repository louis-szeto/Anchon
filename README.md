# Archon

**A toggleable, per-project autonomous SaaS engineering harness for Claude Code, Codex, and Antigravity.**

Switch Archon **ON** inside any repository—whether you are rescuing and refactoring a half-finished giant SaaS (`--mode brownfield`) or launching a brand-new product from scratch (`--mode greenfield`)—and agents automatically stick to the full engineering lifecycle while **always escalating architecture, product, security, and cost decisions to you (the Boss)**. Switch it **OFF** anytime without affecting any other project on your machine.

---

## Lineage & Synthesis

Archon synthesizes the strongest, non-overlapping engineering primitives from three pioneering open-source agentic methodologies and extends them with cyber-first CI, verified external API prefetching, optional Lean 4 formal kernel verification, AWS DevOps automation, and self-updating skills:

| Upstream Methodology | Core Principle Inherited by Archon | How Archon Resolves Overlaps |
| --- | --- | --- |
| **[Superpowers (`obra/superpowers`)](https://github.com/obra/superpowers)** by Jesse Vincent | Isolated `using-git-worktrees`, bite-sized 2–5 minute task plans, `subagent-driven-development` (fresh subagent per task + per-task review), aggressive Red–Green–Refactor TDD, `systematic-debugging`, and the fresh "builder check" subagent before coding. | Replaces Superpowers' always-on `SessionStart` brainstorming hook (which can feel heavy on small fixes) with a per-project toggle and explicit alignment gates. |
| **[Matt Pocock Skills (`mattpocock/skills`)](https://github.com/mattpocock/skills)** | Canonical domain vocabulary (`GLOSSARY.md` + `GLOSSARY-MAP.md`), one-question-at-a-time `/grill-with-docs` interviewing, thin vertical slices tagged `AFK`/`HITL`, lossless `/handoff` across harnesses (e.g., Claude Code → Codex worktrees), `/zoom-out` + `/improve-codebase-architecture`, `PreToolUse` safety hooks, never running `/init`, and `/retro`. | Keeps `AGENTS.md` lean via progressive disclosure and feeds every `retro` lesson upward into deterministic checks. |
| **[Boris Cherny's Late-2026 Claude Code Workflow](https://www.claude-cn.org/posts/claude-code-boris-cherny-workflow-late-2026)** | In-repo Principle Triad (`docs/PRODUCT.md`, `docs/DESIGN.md`, `docs/SECURITY.md` threat model), nested `.claude/skills/verify` end-to-end self-checks, **Auto Mode** classifier permissions, standardized workplace **MCPs** (GitHub, Datadog, Slack, BigQuery, Docs), risk-tiered **`/code-review` (`low`/`medium`/`high`/`xhigh`)** + `REVIEW.md` + `/simplify`, **7 weekly Routines**, goal-oriented delegation, and periodic `CLAUDE.md` subtraction. | Pairs Auto Mode (~89% catch rate) with Archon's deterministic `PreToolUse` hard-deny hooks for zero leakage on prod DBs, secrets, IAM, and governance files, and codifies subtraction directly inside `/update-harness`. |
| **[Lauren Tan's `pstack`](https://paulfun.net/articles/388)** (*"All Code Is Slop (Except Mine)"*) | The **Inverted Trust Pyramid** (safe APIs & formal invariants → deterministic lints & hooks → ~70% verification token budget & real-surface proof → thin text rules → human sampling), `/no-comments` slop removal to prevent "183-timer" copy-paste cascades, independent cross-model verifiers, 3-round stop rule, and gating the outer-loop Production DevOps Swarm on a clean codebase first. | Encodes the trust pyramid directly into executable scripts (`no_comments_check.py`, `score_repo.py`) and hard numeric gates (`SCORE_RUBRIC.json`) rather than relying on prose heuristics. |

---

## One-Line Install & Direct Use

### Option A: From GitHub (after pushing this repo to your account)
```bash
ARCHON_REPO=https://github.com/<YOUR_USERNAME>/archon.git bash -c "$(curl -fsSL https://raw.githubusercontent.com/<YOUR_USERNAME>/archon/main/install.sh)" && ~/.local/bin/archon on --mode brownfield
```

### Option B: From this downloaded `.zip` (run inside your target project directory)
```bash
unzip -qo ~/Downloads/archon-github-repo.zip -d /tmp/archon-pkg && bash /tmp/archon-pkg/archon/install.sh && ~/.local/bin/archon on --mode brownfield
```
*(Swap `--mode brownfield` for `--mode greenfield` when starting a new SaaS from scratch. Once installed, `archon` is on your `PATH` for every future project.)*

### Multi-Harness Compatibility (Zero Extra Flags)
- **Claude Code**: `archon on` writes project-local `.claude/settings.local.json` with all 4 lifecycle hooks and `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=40`, links skills into `.claude/skills/`, links slash commands into `.claude/commands/`, and links `CLAUDE.md -> AGENTS.md`. Also ships `.claude-plugin/plugin.json` and `hooks/hooks.json` for native `/plugin` installation.
- **Codex**: `archon on` symlinks all skills into `.codex/skills/` and shares `AGENTS.md`, `GLOSSARY.md`, `DONE.md`, and `.archon/handoff-latest.md` for seamless Claude Code ↔ Codex worktree handoffs.
- **Antigravity**: `archon on` symlinks all skills into `.agents/skills/` and exposes every deterministic gate as plain CLI commands (`archon score`, `make verify`, `lake build`).

---

## Complete CLI & Function Reference

### 1. `archon` CLI Commands
| Command | Function Description |
| --- | --- |
| `archon on [--mode brownfield\|greenfield]` | Enables Archon **for the current project only**. Creates `.archon/config.json` (`enabled: true`, `autocompact_pct: 40`), seeds `AGENTS.md`, `GLOSSARY.md`, `DONE.md`, `SCORE_RUBRIC.json`, and `.github/workflows/cyber-first-ci.yml` (without overwriting existing files), symlinks all skills across `.claude/skills/`, `.codex/skills/`, and `.agents/skills/`, and wires project-local hooks. |
| `archon off` | Sets `"enabled": false` in `.archon/config.json`. All hooks immediately turn into silent no-ops (`exit 0`) for this project without affecting other repositories. |
| `archon status` | Prints the project's active `.archon/config.json` (toggle state, mode, 40% compaction threshold, swarm lock status) and alerts if the global write kill switch is engaged. |
| `archon map [--detect-only]` | Runs `scripts/map_codebase.py` to auto-detect existing graphical/code memory systems (`code-graph`, `graphify`, `code-nexus`, `Obsidian`, `cognee`, custom RAG) and exhaustively map every non-test module/service into `docs/context/SYSTEM_MAP.md` and `docs/context/DEPENDENCY_GRAPH.json`. |
| `archon score` | Runs `scripts/score_repo.py` to compute a deterministic **0–100 readiness score** against `.archon/SCORE_RUBRIC.json`, showing exact pass/fail points and whether the Production DevOps Swarm is unlocked (`>= 90`). |
| `archon stop` | Engages the global kill switch (`.archon/STOP_ALL_WRITES`). Immediately blocks all agent write/mutating tool calls via `PreToolUse` until resumed. |
| `archon resume` | Removes `.archon/STOP_ALL_WRITES` to resume normal operation. |

### 2. Automated Lifecycle Hooks (`hooks/scripts/`)
Every hook checks `.archon/config.json` first and exits silently if Archon is switched OFF for the project.

| Hook Event | Script | Function Description |
| --- | --- | --- |
| `SessionStart` | `hooks/scripts/session-start.sh` | Automatically injects the compact Archon operating contract (current mode, 40% compaction rule, "Boss-Decides" escalation rule, and 7-stage autopilot pointer) whenever a session starts or resumes. |
| `PreToolUse` | `hooks/scripts/pre-tool-use.sh` | Deterministically blocks (`exit 2` + stderr) destructive git commands (`push --force`, `reset --hard`, `clean -f`, deleting/direct-merging `main`), `rm -rf /`, and unapproved agent edits to protected governance/security paths (`.github/workflows/`, `.archon/`, `hooks/`, `AGENTS.md`, `infra/iam/`, `terraform/iam/`) unless `ARCHON_BOSS_APPROVED=1`. Also enforces the global kill switch. |
| `PostToolUse` | `hooks/scripts/post-tool-use-no-comments.sh` | Automatically runs `scripts/no_comments_check.py --diff` after every file edit so newly added code comments are caught and scrubbed immediately. |
| `PreCompact` | `hooks/scripts/pre-compact-handoff.sh` | Fires automatically at the **40% context window** threshold (`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=40`), writing a lossless snapshot of branch, recent commits, working tree, `DONE.md`, and ruled-out dead ends to `.archon/handoff-latest.md`. |

### 3. Deterministic Verification Scripts (`scripts/`)
| Script | Function Description |
| --- | --- |
| `scripts/map_codebase.py` | Detects configured graph/memory systems (`code-graph`, `graphify`, `code-nexus`, `Obsidian`, custom RAG) and scans all non-test source files (skipping tests, lockfiles, and build outputs) to generate `docs/context/SYSTEM_MAP.md` and `docs/context/DEPENDENCY_GRAPH.json`. |
| `scripts/no_comments_check.py` | Enforces Lauren Tan's `/no-comments` discipline across `.ts`, `.tsx`, `.js`, `.jsx`, `.py`, `.rs`, `.go`, and `.tf` (allowing only essential directives like shebangs and `SPDX-License-Identifier`). Supports `--diff` (brownfield ratchet on changed lines only) and `--all` (greenfield strict). |
| `scripts/score_repo.py` | Deterministic 0–100 numeric scorecard evaluating: lean `AGENTS.md` (10), `GLOSSARY.md` (10), `DONE.md` (10), verified external service docs in `docs/standards/services/` (15), `/no-comments` gate (15), 8+2 cyber-first CI workflow (15), optional Lean 4 kernel zero-`sorry` check (15), and recorded ADRs (10). Blocks merge below `70` and gates Production DevOps Swarm at `>= 90`. |

---

## Complete Skills & Triggered Workflows (`skills/`)

All 11 skills follow the open Agent Skills standard and are automatically linked into Claude Code, Codex, and Antigravity on `archon on`.

| Skill (`skills/<name>/SKILL.md`) | Trigger | Detailed Description |
| --- | --- | --- |
| **`archon-autopilot`** | Automatic whenever `enabled: true` | Master 7-stage project orchestrator. Automatically sequences Stage 0 (API standards prefetch) → Stage 1 (Boss grill, `GLOSSARY.md`, `DONE.md`, vertical slices, builder check) → Stage 2 (worktree swarm TDD) → Stage 3 (adversarial peer review + `/no-comments` + numeric score + optional Lean 4) → Stage 4 (AWS IaC delivery) → Stage 5 (Prod DevOps Swarm) → Stage 6 (`retro` ratchet), while strictly stopping to **ask the Boss** (1 question at a time + recommended option) on any architecture, UX, scope, security, or cost decision. |
| **`codebase-cartography`** | Automatic Stage 0A on existing repos or via `/archon-map` | Exhaustively understands every corner of an existing codebase or giant SaaS (skipping test noise). First checks for existing graphical/code memory systems (`code-graph`, `graphify`, `code-nexus`, `Obsidian`, `cognee`, custom RAG) or asks the Boss; then runs `archon map` + piecewise read-only subagents to save `docs/context/SYSTEM_MAP.md`, `docs/context/SERVICE_CATALOG.md`, and `DEPENDENCY_GRAPH.json` directly for `/grill-with-docs` and spec building. |
| **`api-standards-prefetch`** | Automatic Stage 0 before coding external services | Inventories every external service/SDK touched by a task (AWS Bedrock, DynamoDB, Cognito, ECS, Stripe, Auth, etc.), fetches current official docs via Context7 MCP or live search, runs a read-only smoke/type test, and writes `docs/standards/services/<service>.md` with verified versions, safe wrappers, IAM rules, and banned anti-patterns before any feature code is written. |
| **`context-40-handoff`** | Automatic at 40% context window or harness switch | Prevents "dumb zone" degradation by enforcing 40% auto-compaction, saving `.archon/handoff-latest.md` with links (not copies) to active specs/commits, recording ruled-out dead ends in `.archon/dead-ends.md`, and enabling lossless Claude Code → Codex → Antigravity handoffs with zero leaked secrets. |
| **`swarm-execute-review`** | Automatic Stage 2–3 on multi-ticket or feature work | Spins up isolated git worktrees with clean test baselines, dispatches piecewise 2–5 minute tasks to fresh subagents running strict Red–Green–Refactor TDD, then hands diffs to independent verifier agents (ideally a second model family) for dual-axis adversarial review (Standards/Security + Spec/Real-Surface Proof). Enforces evidence-only blocking and a hard **3-round stop rule**. |
| **`verify`** | Automatic before completion (supports nested per-subsystem overrides) | Boris Cherny's end-to-end verification skill: boots the real web app (Chrome/Playwright), backend (Docker), or mobile app (simulator), actively tries to break edge cases, and persists working steps into `VERIFY.md` / nested `.claude/skills/verify/SKILL.md`. |
| **`weekly-routines`** | Scheduled weekly cloud tasks via `/schedule` or `/archon-routines` | Automates Boris Cherny's 7 weekly maintenance routines using goal-oriented prompts: dead-code deletion, app fuzzing, inlining shipped feature flags, fixing flaky CI tests, quantified CI speed optimization, bundle/latency optimization, and doc sync. |
| **`verify-and-score`** | Automatic before every PR merge | Implements Lauren Tan's Inverted Trust Pyramid (~70% verification budget). Runs optional **Lean 4** kernel proofs (`kernel-lean/`, `lake build`, zero `sorry`) for catastrophic invariants (multi-tenant isolation, RBAC/Cedar, billing ledgers, crypto), enforces `/no-comments` and 8+2 cyber-first CI (Biome/Ruff, typecheck, Semgrep, CodeQL, OSV-Scanner, Gitleaks, Checkov, Trivy, nightly DAST/Promptfoo), and gates merges via `archon score`. |
| **`prod-devops-swarm`** | Outer loop (locked until `score >= 90` & revert rate `< 1%`) | Autonomous production DevOps swarm inspired by Lauren Tan's Grok Bot. Connects read-only AWS DevOps Agent (isolated Linux sandbox, zero mutating IAM), CloudWatch/Sentry triage, and post-release synthetic QA/fuzz agents to discover live issues, file reproducible tickets, dispatch parallel fix-PR swarms with cross-verification, auto-merge reversible two-way-door fixes with canary rollback, enforce hourly liveness watchdogs + daily Boss QA sampling, and keep permanent Boss approval on one-way doors. |
| **`update-harness`** *(Self-Updating Button #1)* | Manual trigger via `/update-harness` | Searches the last 90 days of frontier developer practices (Matt Pocock, Lauren Tan/`pstack`, Superpowers, Boris Cherny, Addy Osmani, Claude Code/Codex/Antigravity release notes) **and** evaluates newer AI model capabilities to identify and prune **outdated micro-constraints** that limit stronger models. Opens a branch `chore/update-archon-YYYY-MM-DD` with a diffed report (`docs/audits/YYYY-MM-DD-harness-update.md`) for Boss approval—never self-merges governance changes. |
| **`update-standards`** *(Standards & Re-Scan Button #2)* | Manual trigger via `/update-standards` | Searches latest UI/WCAG, protocol, cybersecurity (OWASP Top 10 Web/API/LLM, CIS AWS Foundations, CVEs), and external service standards; updates `docs/standards/` and Semgrep/Checkov/lint rules in `checks/`; **retroactively re-scans all previously written code** in the repository; writes a severity-ranked audit report (`docs/audits/YYYY-MM-DD-standards-audit.md`); and generates prioritized `AFK`/`HITL` follow-up remediation issues for the Boss. |

---

---

## Tiered `/code-review` & `REVIEW.md` Policy (Boris Cherny Pattern)

Archon separates general session rules (`AGENTS.md` / `CLAUDE.md`) from high-priority review rules (`REVIEW.md`) and routes every PR to the right `/code-review` effort level (keeping `/simplify` separate for pure code-smell cleanup):

| Effort Tier | Depth & Cost | When Archon Requires It |
| --- | --- | --- |
| `/code-review low` | 1 agent linear scan (~30s, ~5–10K tokens) | Trivial 1-line fixes or documentation edits |
| `/code-review medium` | 2–3 parallel agents + basic cross-file trace (~2–3m, ~30–50K tokens) | Routine everyday PRs (default) |
| `/code-review high` | 5 parallel angles + verification pass (~5–8m, ~100–200K tokens) | Standard feature PRs before push |
| `/code-review xhigh` | 5 angles × 8 candidates + vote + sweep (~10–15m, ~300–500K tokens) | **Mandatory** for auth, billing, multi-tenancy, IAM/IaC, `docs/SECURITY.md` trust boundaries, and `kernel-lean/` |

## Slash Commands (`commands/`)
- **`/update-harness`** — Triggers Update Button #1 (`update-harness` skill).
- **`/update-standards`** — Triggers Update Button #2 (`update-standards` skill).
- **`/archon-map`** — Triggers `codebase-cartography` (detect graph/memory system + map non-test codebase into `docs/context/`).
- **`/archon-routines`** — Configures or runs Boris Cherny's 7 weekly maintenance Routines.
- **`/archon-status`** — Runs `archon status` and `archon score` and summarizes readiness.
- **`/archon-stop`** — Engages the global write kill switch immediately.

---

## Repository Structure

```text
archon/
├── .claude-plugin/plugin.json         # Native Claude Code plugin manifest
├── .mcp.json                          # Context7 MCP server for live verified API docs
├── .github/
│   ├── ISSUE_TEMPLATE/                # Bug report & pyramid-layer feature proposal templates
│   ├── PULL_REQUEST_TEMPLATE.md       # Evidence-backed PR template
│   └── workflows/validate-repo.yml    # Automated CI self-check for Archon repo
├── archon                             # Per-project ON/OFF toggle & readiness CLI
├── install.sh                         # One-line installer (local or GitHub curl | bash)
├── commands/                          # Slash commands (/archon-map, /archon-routines, /update-harness, /update-standards, /archon-status, /archon-stop)
├── hooks/
│   ├── hooks.json                     # Native hook definitions
│   └── scripts/                       # session-start, pre-tool-use, post-tool-use-no-comments, pre-compact-handoff
├── scripts/
│   ├── map_codebase.py                # Graph/memory detector & non-test codebase cartographer
│   ├── no_comments_check.py           # Deterministic /no-comments ratchet (--diff / --all)
│   └── score_repo.py                  # Deterministic 0-100 readiness & swarm-unlock scorer
├── skills/                            # 11 modular Agent Skills (Claude Code, Codex, Antigravity)
├── templates/                         # AGENTS.md, GLOSSARY.md, DONE.md, REVIEW.md, VERIFY.md, docs/{PRODUCT,DESIGN,SECURITY}.md, SCORE_RUBRIC.json, cyber-first-ci.yml
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE                            # MIT
└── README.md
```

---

## License
MIT License — see [LICENSE](LICENSE).

## Frontier 4-Layer Swarm Architecture (v1.4.0)

Synthesizing official engineering patterns from **Google XLA Swarm & Patrick Toulme (`OpenCodeMAX`, `HarnessGym`)**, **Cursor (`Scaling Agents`, `Self-Driving Codebases`)**, **Anthropic (`C Compiler`, `Multi-Agent Research`, `Context Engineering`)**, **OpenAI (`Harness Engineering`)**, and **gdymind's December 2026 synthesis** (`https://www.youtube.com/watch?v=fHh0y240SMw`), Archon organizes long-running autonomous engineering into four layers:

1. **Minimal Loop + Guardrails**: Append-only prompt-cache discipline, 40% auto-compaction, and deterministic `PreToolUse` immutability guards protecting governance, IAM, and verifier/benchmark harnesses.
2. **Scale-Adaptive Hierarchical Swarm (`swarm-execute-review`)**: Stays single-agent for tiny tasks, uses worktree subagents for 2-8 slices, and escalates to Cursor's 3-role hierarchy (`Planner` / recursive `Sub-Planner` -> `Worker` -> `Judge`) with periodic restarts, OpenCode refutation patterns, Carlini oracle anti-collision slicing, resumable checkpoints, and zero-token wait loops.
3. **Three-Layer Memory (`context-40-handoff`, `harness-gym`, `weekly-routines`)**:
   - *In-session*: Keep last 2 turns verbatim + lean 7-field compaction + Ralph-loop fresh reset after 8-10 compactions.
   - *Cross-session*: Atomic one-fact-per-file `docs/memory/MEMORY.md` index (with secret-write blocking) + Routine #8 Sleep Consolidation.
   - *Cross-run*: `HarnessGym` 5-phase tool registry (*Attempt -> Reflect -> Build -> Qualify -> Replay*) in `.archon/tools/REGISTRY.md`.
4. **Outer-Loop `/goal` Hillclimbing & Evidence-Only Judge (`goal-hillclimb`, `/archon-goal`)**: Independent tool-less Judge (*"The assistant claiming the goal is met is not evidence"*), 3-stall auto-pause, 50-round cap, immutable verifiers, held-out evals, and cross-model review.

### New Triggered Skills & Commands in v1.3.0
- **`harness-gym`** (`skills/harness-gym/SKILL.md`): Retains and qualifies reusable debugging, profiling, and verification tools across fresh sessions in `.archon/tools/`.
- **`goal-hillclimb`** (`skills/goal-hillclimb/SKILL.md`) & **`/archon-goal`** (`commands/archon-goal.md`): Converts natural-language objectives into cheat-resistant `/goal` specs and runs evidence-judged outer loops.

## Deterministic Controller & Safety Modules (v1.4.0)
- `archon on --hosts claude,codex,antigravity --dry-run` & `archon doctor`: Safe dry-run previews, per-host activation, and environment diagnostics.
- `archon enroll-key <pubkey>` & `archon approve <scope> <digest> --sig <sig>`: Optional OpenSSH Ed25519 signed, expiring, single-use Boss approvals enforced by `PreToolUse`.
- `archon lease claim|release|status`: Deterministic disjoint-path lease coordinator with TTL and writer caps.
- `archon decide <options.json>`: Weighted scoring (`sum(weight * score) / 5`), hard-veto disqualification, and weight-sensitivity flip detection.
- `archon lean-check`, `archon sandbox -- <cmd>`, `archon mcp-serve`, and `archon test`: Comprehensive Lean 4 hole/axiom auditing, Linux Bubblewrap isolation, read-only stdio MCP server, and zero-dependency self-tests.

