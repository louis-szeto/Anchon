#!/usr/bin/env python3
"""Codebase Cartographer & Memory-System Detector for Archon.

1. Detects existing graphical/code memory systems (code-graph, graphify, code-nexus,
   Obsidian vaults, cognee, or custom MCP/RAG configs) before scanning raw files.
2. Scans the entire codebase while skipping tests, lockfiles, and build noise to produce
   docs/context/DEPENDENCY_GRAPH.json and a starter docs/context/SYSTEM_MAP.md for
   spec-building and /grill-with-docs.
"""

import argparse
import fnmatch
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "dist", "build", ".next", ".nuxt",
    "target", ".lake", "__pycache__", ".pytest_cache", "coverage", ".turbo",
    "tests", "test", "__tests__", "spec", "specs", "e2e", "cypress", "playwright-report",
    ".archon", ".claude", ".codex", ".agents",
}

TEST_FILE_RE = re.compile(r"(\.test\.|\.spec\.|_test\.|^test_|_spec\.|Test\.java$)", re.I)

CODE_EXTS = {
    ".ts", ".tsx", ".js", ".jsx", ".py", ".rs", ".go", ".java", ".kt", ".rb",
    ".php", ".cs", ".sql", ".prisma", ".graphql", ".proto", ".tf", ".hcl", ".lean",
}

EXTERNAL_SERVICE_HINTS = {
    "aws": re.compile(r"(@aws-sdk/|boto3|aws-cdk|aws_cdk|terraform.*aws)", re.I),
    "stripe": re.compile(r"\bstripe\b", re.I),
    "postgres_prisma": re.compile(r"(prisma|typeorm|drizzle-orm|sqlalchemy|psycopg|pg\b)", re.I),
    "redis_queue": re.compile(r"(ioredis|bullmq|celery|sqs|kafka|rabbitmq)", re.I),
    "auth": re.compile(r"(cognito|auth0|clerk|next-auth|lucia|supabase/auth|firebase-admin)", re.I),
    "llm_ai": re.compile(r"(anthropic|openai|@google/genai|bedrock|langchain|langgraph|strands)", re.I),
}

MEMORY_SIGNATURES = {
    "code-graph": ["code-graph", "codegraph", ".code-graph"],
    "graphify": ["graphify", ".graphify"],
    "code-nexus": ["code-nexus", "codenexus", ".codenexus"],
    "obsidian": [".obsidian", "obsidian"],
    "cognee": ["cognee", ".cognee"],
    "custom-rag": ["qdrant", "chroma", "pinecone", "weaviate", "milvus", "rag-index", ".rag"],
}


def detect_memory_systems(root: Path) -> dict:
    detected = {}
    config_blobs = []

    candidate_configs = [
        root / ".mcp.json",
        root / ".claude/settings.json",
        root / ".claude/settings.local.json",
        Path.home() / ".claude.json",
        Path.home() / ".codex/config.toml",
    ]
    for cfg in candidate_configs:
        if cfg.exists() and cfg.is_file():
            try:
                config_blobs.append((str(cfg), cfg.read_text(encoding="utf-8", errors="ignore").lower()))
            except Exception:
                pass

    top_entries = {p.name.lower() for p in root.iterdir()} if root.exists() else set()

    for name, markers in MEMORY_SIGNATURES.items():
        hits = []
        for m in markers:
            if m in top_entries or (root / m).exists():
                hits.append(f"path:{m}")
            for cfg_path, blob in config_blobs:
                if m in blob:
                    hits.append(f"config:{cfg_path}")
        if hits:
            detected[name] = sorted(set(hits))

    return {
        "detected": detected,
        "has_existing_memory": len(detected) > 0,
        "recommended_action": (
            "Confirm with the Boss which detected memory system to query as primary before scanning raw files."
            if detected
            else "Ask the Boss if they use an external graph/RAG/Obsidian vault; otherwise run Archon's built-in cartography scan."
        ),
    }


def extract_imports(text: str, ext: str) -> list[str]:
    imports = set()
    if ext in {".ts", ".tsx", ".js", ".jsx"}:
        for m in re.findall(r"(?:from|require\()\s*[\x27\x22]([^\x27\x22]+)[\x27\x22]", text):
            imports.add(m)
    elif ext == ".py":
        for m in re.findall(r"^\s*(?:from|import)\s+([a-zA-Z0-9_\.]+)", text, re.M):
            imports.add(m)
    elif ext == ".go":
        for m in re.findall(r'"([^"]+)"', text):
            if "/" in m:
                imports.add(m)
    elif ext == ".rs":
        for m in re.findall(r"^\s*use\s+([a-zA-Z0-9_:]+)", text, re.M):
            imports.add(m)
    return sorted(imports)[:40]



def load_archonignore(root: Path) -> list[str]:
    ig = root / ".archonignore"
    if not ig.exists():
        return []
    pats = []
    for raw in ig.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            pats.append(line.rstrip("/"))
    return pats


def is_archonignored(rel_posix: str, patterns: list[str]) -> bool:
    for pat in patterns:
        if rel_posix == pat or rel_posix.startswith(pat + "/") or fnmatch.fnmatch(rel_posix, pat):
            return True
    return False


def scan_codebase(root: Path) -> dict:
    modules = defaultdict(lambda: {"files": [], "imports": set(), "services": set(), "entrypoints": []})
    total_files = 0
    skipped_tests = 0
    ignore_patterns = load_archonignore(root)
    file_hashes: dict[str, str] = {}

    for dirpath, dirnames, filenames in os.walk(root):
        rel_cur = Path(dirpath).relative_to(root)
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS and not d.startswith(".")
            and not is_archonignored((rel_cur / d).as_posix().lstrip("./"), ignore_patterns)
        ]
        rel_dir = Path(dirpath).relative_to(root)
        top_module = rel_dir.parts[0] if rel_dir.parts else "(root)"

        for fname in filenames:
            if TEST_FILE_RE.search(fname):
                skipped_tests += 1
                continue
            fpath = Path(dirpath) / fname
            if fpath.suffix not in CODE_EXTS:
                continue

            rel_file = fpath.relative_to(root).as_posix()
            if is_archonignored(rel_file, ignore_patterns):
                continue
            total_files += 1
            file_hashes[rel_file] = hashlib.sha256(fpath.read_bytes()).hexdigest()[:16]
            mod = modules[top_module]
            mod["files"].append(rel_file)

            if fname in {"index.ts", "index.js", "main.ts", "main.py", "app.py", "server.ts", "main.go", "main.rs", "schema.prisma"}:
                mod["entrypoints"].append(rel_file)

            try:
                text = fpath.read_text(encoding="utf-8", errors="ignore")[:20000]
            except Exception:
                continue

            for imp in extract_imports(text, fpath.suffix):
                mod["imports"].add(imp)
            for svc_name, pat in EXTERNAL_SERVICE_HINTS.items():
                if pat.search(text):
                    mod["services"].add(svc_name)

    graph = {
        "summary": {
            "non_test_code_files_scanned": total_files,
            "test_files_skipped": skipped_tests,
            "top_level_modules": len(modules),
        },
        "modules": {
            k: {
                "file_count": len(v["files"]),
                "entrypoints": sorted(v["entrypoints"])[:15],
                "external_services": sorted(v["services"]),
                "sample_imports": sorted(v["imports"])[:25],
                "sample_files": sorted(v["files"])[:20],
            }
            for k, v in sorted(modules.items())
        },
    }
    prev_hashes = {}
    prev_graph = root / "docs/context/DEPENDENCY_GRAPH.json"
    if prev_graph.exists():
        try:
            prev_data = json.loads(prev_graph.read_text(encoding="utf-8"))
            prev_hashes = prev_data.get("file_hashes") or prev_data.get("graph", {}).get("file_hashes", {})
        except Exception:
            prev_hashes = {}
    changed = sorted(
        f for f in set(prev_hashes) | set(file_hashes)
        if prev_hashes.get(f) != file_hashes.get(f)
    ) if prev_hashes else []
    graph["file_hashes"] = file_hashes
    graph["changed_since_last_map"] = changed
    return graph


def write_context_docs(root: Path, mem_info: dict, graph: dict) -> None:
    ctx_dir = root / "docs/context"
    ctx_dir.mkdir(parents=True, exist_ok=True)

    (ctx_dir / "DEPENDENCY_GRAPH.json").write_text(
        json.dumps({"memory_systems": mem_info, "graph": graph, "file_hashes": graph["file_hashes"], "changed_since_last_map": graph["changed_since_last_map"]}, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# System Map (Auto-Scaffolded by Archon Codebase Cartography)",
        "",
        "Reference this map during `/grill-with-docs` and spec building so agents understand every corner of the project without rereading tests or noise.",
        "",
        "## Detected Memory / Graph Systems",
    ]
    if mem_info["detected"]:
        for k, hits in mem_info["detected"].items():
            lines.append(f"- **{k}**: `{', '.join(hits)}`")
    else:
        lines.append("- None auto-detected (using Archon structural graph in `docs/context/DEPENDENCY_GRAPH.json`).")

    lines.extend([
        "",
        "## Top-Level Modules & Services (Tests Excluded)",
        "",
        "| Module | Non-Test Files | Entrypoints | Detected External Services |",
        "| --- | ---: | --- | --- |",
    ])
    for mod, info in graph["modules"].items():
        eps = ", ".join(f"`{e}`" for e in info["entrypoints"][:3]) or "—"
        svcs = ", ".join(info["external_services"]) or "—"
        lines.append(f"| `{mod}` | {info['file_count']} | {eps} | {svcs} |")

    lines.extend([
        "",
        "## Deep Functional Notes (Enriched by Subagents)",
        "- Run `/archon-map` to have piecewise subagents populate `docs/context/SERVICE_CATALOG.md` with exact request flows, DB schemas, auth/tenant boundaries, and coupling hotspots.",
    ])

    sys_map = ctx_dir / "SYSTEM_MAP.md"
    sys_map.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Archon Codebase Cartographer & Memory Detector")
    parser.add_argument("--detect-only", action="store_true", help="Only detect existing graph/memory systems (code-graph, graphify, code-nexus, obsidian, custom RAG).")
    args = parser.parse_args()

    root = Path.cwd()
    mem_info = detect_memory_systems(root)

    if args.detect_only:
        print(json.dumps(mem_info, indent=2))
        sys.exit(0)

    graph = scan_codebase(root)
    write_context_docs(root, mem_info, graph)
    print(json.dumps({"memory_systems": mem_info, "summary": graph["summary"], "written": ["docs/context/SYSTEM_MAP.md", "docs/context/DEPENDENCY_GRAPH.json"]}, indent=2))


if __name__ == "__main__":
    main()
