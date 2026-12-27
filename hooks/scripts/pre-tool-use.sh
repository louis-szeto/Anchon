#!/usr/bin/env bash
set -euo pipefail

GIT_COMMON="$(git rev-parse --git-common-dir 2>/dev/null || true)"
if [ -n "$GIT_COMMON" ]; then
  COMMON_ROOT="$(cd "$GIT_COMMON/.." && pwd)"
  ARCHON_DIR="${COMMON_ROOT}/.archon"
else
  ARCHON_DIR=".archon"
fi
CFG="${ARCHON_DIR}/config.json"
if [ ! -f "$CFG" ]; then
  exit 0
fi

ENABLED=$(python3 -c "import json; print(str(json.load(open('$CFG')).get('enabled', False)).lower())" 2>/dev/null || echo "false")
if [ "$ENABLED" != "true" ]; then
  exit 0
fi

if [ -f "${ARCHON_DIR}/STOP_ALL_WRITES" ]; then
  echo "BLOCKED: Archon kill switch (.archon/STOP_ALL_WRITES) is active. Halt all write/mutating actions immediately." >&2
  exit 2
fi

PAYLOAD="$(cat)"

ARCHON_DIR="$ARCHON_DIR" python3 - "$PAYLOAD" << 'PY'
import json, os, re, sys

raw = sys.argv[1] if len(sys.argv) > 1 else ""
if not raw.strip():
    sys.exit(0)

try:
    data = json.loads(raw)
except Exception:
    sys.exit(0)

tool = data.get("tool_name", "")
inp = data.get("tool_input", {}) or {}

if tool == "Bash":
    cmd = str(inp.get("command", ""))
    dangerous = [
        (r"git\s+push\s+.*(--force|-f)\b", "Force-pushing is blocked by Archon."),
        (r"git\s+reset\s+--hard\b", "git reset --hard is blocked by Archon."),
        (r"git\s+clean\s+-[a-zA-Z]*f", "git clean -f is blocked by Archon."),
        (r"git\s+branch\s+-D\s+(main|master)\b", "Deleting main/master is blocked."),
        (r"git\s+checkout\s+(main|master)\s*&&\s*git\s+merge", "Direct merges to main/master are blocked; open a verified PR."),
        (r"rm\s+-rf\s+(/|\.\.)", "Destructive rm -rf outside workspace is blocked."),
    ]
    for pat, msg in dangerous:
        if re.search(pat, cmd):
            print(f"BLOCKED by Archon PreToolUse: {msg} Ask the Boss before running destructive operations.", file=sys.stderr)
            sys.exit(2)

if tool in ("Edit", "Write", "MultiEdit"):
    path = str(inp.get("file_path") or inp.get("path") or "")
    protected = [
        ".github/workflows/",
        ".archon/config.json",
        ".archon/SCORE_RUBRIC.json",
        ".archon/verifiers/",
        "scripts/score_repo.py",
        "evals/heldout/",
        "benchmarks/",
        "hooks/",
        "AGENTS.md",
        "infra/iam/",
        "terraform/iam/",
    ]
    is_protected = any(pref in path for pref in protected)
    if is_protected:
        _adir = os.environ.get("ARCHON_DIR", ".archon")
        key_enrolled = os.path.exists(os.path.join(_adir, "boss_owner.pub"))
        approved = False
        if key_enrolled:
            import subprocess as _sp
            _auth = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts", "boss_auth.py")
            # Fallback to plugin_root from config if __file__ is <stdin>
            try:
                _pr = json.load(open(os.path.join(_adir, "config.json"))).get("plugin_root", "")
                if _pr:
                    _auth = os.path.join(_pr, "scripts", "boss_auth.py")
            except Exception:
                pass
            if os.path.exists(_auth):
                _r = _sp.run(["python3", _auth, "verify", "protected-edit", path], capture_output=True)
                approved = (_r.returncode == 0)
        else:
            approved = (os.environ.get("ARCHON_BOSS_APPROVED") == "1")
        if not approved:
            hint = (
                f"Boss key is enrolled; run `archon approve protected-edit {path} --sig <sig>`."
                if key_enrolled
                else "Propose the exact diff and ask the Boss for explicit approval (ARCHON_BOSS_APPROVED=1)."
            )
            print(
                f"BLOCKED by Archon PreToolUse: '{path}' is a protected governance/verifier/security file. {hint}",
                file=sys.stderr,
            )
            sys.exit(2)

    if "docs/memory/" in path:
        content = str(inp.get("content") or inp.get("new_string") or "")
        secret_patterns = [
            r"AKIA[0-9A-Z]{16}",
            r"sk-[A-Za-z0-9]{20,}",
            r"ghp_[A-Za-z0-9]{20,}",
            r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
            r"(?i)(api_key|secret_key|password)\s*[:=]\s*\S{8,}",
        ]
        for spat in secret_patterns:
            if re.search(spat, content):
                print(
                    f"BLOCKED by Archon PreToolUse: Potential secret/credential detected in memory write '{path}'. "
                    "Never store secrets in docs/memory/.",
                    file=sys.stderr,
                )
                sys.exit(2)

sys.exit(0)
PY
