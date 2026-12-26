#!/usr/bin/env python3
"""Deterministic /no-comments checker (Lauren Tan pstack principle).
Supports --diff (brownfield ratchet: changed lines only) and --all (greenfield strict).
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

EXT_PATTERNS = {
    ".ts": r"^\s*(//|/\*)",
    ".tsx": r"^\s*(//|/\*)",
    ".js": r"^\s*(//|/\*)",
    ".jsx": r"^\s*(//|/\*)",
    ".rs": r"^\s*(//|/\*)",
    ".go": r"^\s*(//|/\*)",
    ".py": r"^\s*#",
    ".tf": r"^\s*(#|//|/\*)",
}

ALLOWLIST = (
    "#!",
    "# -*- coding:",
    "SPDX-License-Identifier",
)


def is_violation(line: str, ext: str) -> bool:
    pat = EXT_PATTERNS.get(ext)
    if not pat:
        return False
    stripped = line.strip()
    if any(stripped.startswith(a) for a in ALLOWLIST):
        return False
    return re.match(pat, line) is not None


def check_diff() -> list[tuple[str, int, str]]:
    res = subprocess.run(
        ["git", "diff", "-U0", "--no-color"],
        capture_output=True,
        text=True,
    )
    violations = []
    cur_file = None
    cur_line = 0
    for raw in res.stdout.splitlines():
        if raw.startswith("+++ b/"):
            cur_file = raw[6:].strip()
        elif raw.startswith("@@ "):
            m = re.search(r"\+(\d+)", raw)
            if m:
                cur_line = int(m.group(1))
        elif raw.startswith("+") and not raw.startswith("+++"):
            if cur_file:
                ext = Path(cur_file).suffix
                content = raw[1:]
                if is_violation(content, ext):
                    violations.append((cur_file, cur_line, content.strip()))
            cur_line += 1
    return violations


def check_all(root: Path) -> list[tuple[str, int, str]]:
    violations = []
    skip_dirs = {".git", "node_modules", ".venv", "dist", "build", ".next", "target", ".lake"}
    for p in root.rglob("*"):
        if any(part in skip_dirs for part in p.parts):
            continue
        if not p.is_file() or p.suffix not in EXT_PATTERNS:
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            continue
        for idx, line in enumerate(lines, 1):
            if is_violation(line, p.suffix):
                violations.append((str(p.relative_to(root)), idx, line.strip()))
    return violations


def main() -> None:
    parser = argparse.ArgumentParser(description="Enforce zero code comments (/no-comments).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--diff", action="store_true", help="Check only added lines in git diff (brownfield ratchet).")
    group.add_argument("--all", action="store_true", help="Check entire repository (greenfield strict).")
    args = parser.parse_args()

    violations = check_diff() if args.diff else check_all(Path.cwd())
    if violations:
        print(f"[NO-COMMENTS] Found {len(violations)} comment violation(s). Remove comments and encode intent via clear naming, types, or lints:", file=sys.stderr)
        for f, ln, txt in violations[:20]:
            print(f"  {f}:{ln}: {txt}", file=sys.stderr)
        sys.exit(1)
    print("[NO-COMMENTS] PASS (0 violations)")


if __name__ == "__main__":
    main()
