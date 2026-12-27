#!/usr/bin/env python3
"""Zero-Dependency Read-Only Stdio MCP Server for Archon.

Exposes live project state (`archon_status`, `archon_score`, `archon_leases`,
`archon_map_summary`) to Claude Code, Codex, and Antigravity over JSON-RPC stdio.
"""

import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import archon_paths

PLUGIN_DIR = pathlib.Path(__file__).resolve().parent.parent

TOOLS = [
    {
        "name": "archon_status",
        "description": "Return current Archon per-project config and kill-switch state.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "archon_score",
        "description": "Run deterministic 0-100 readiness scorecard and return JSON breakdown.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "archon_leases",
        "description": "Return active disjoint-path swarm worker leases.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "archon_map_summary",
        "description": "Return cached codebase cartography summary from docs/context/DEPENDENCY_GRAPH.json.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def call_tool(name: str, root: pathlib.Path) -> dict:
    if name == "archon_status":
        adir = archon_paths.archon_dir(root)
        cfg = adir / "config.json"
        return {
            "configured": cfg.exists(),
            "archon_dir": str(adir),
            "config": json.loads(cfg.read_text(encoding="utf-8")) if cfg.exists() else None,
            "kill_switch_active": (adir / "STOP_ALL_WRITES").exists(),
        }
    if name == "archon_score":
        res = subprocess.run(
            ["python3", str(PLUGIN_DIR / "scripts/score_repo.py")],
            cwd=root,
            capture_output=True,
            text=True,
        )
        return json.loads(res.stdout) if res.returncode == 0 else {"error": res.stderr}
    if name == "archon_leases":
        lf = archon_paths.archon_dir(root) / "swarm_leases.json"
        return json.loads(lf.read_text(encoding="utf-8")) if lf.exists() else {"leases": []}
    if name == "archon_map_summary":
        mf = root / "docs/context/DEPENDENCY_GRAPH.json"
        if not mf.exists():
            return {"mapped": False}
        data = json.loads(mf.read_text(encoding="utf-8"))
        return {
            "mapped": True,
            "summary": data.get("summary"),
            "changed_since_last_map": data.get("changed_since_last_map", []),
        }
    raise ValueError(f"Unknown tool: {name}")


def handle_request(req: dict, root: pathlib.Path) -> dict:
    rid = req.get("id")
    method = req.get("method")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "archon-readonly-mcp", "version": "1.4.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            out = call_tool(params.get("name", ""), root)
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]},
            }
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": str(exc)}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    root = pathlib.Path.cwd()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        if "id" not in req:
            continue
        resp = handle_request(req, root)
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
