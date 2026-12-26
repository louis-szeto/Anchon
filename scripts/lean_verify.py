#!/usr/bin/env python3
"""Strict Lean 4 Kernel Hole & Axiom Auditor for Archon.

Rejects common proof holes (`sorry`, `admit`, `axiom`, `unsafe`,
`implemented_by`, `extern`) across `kernel-lean/`.
"""

import json
import pathlib
import re
import sys

FORBIDDEN = [
    (r"\bsorry\b", "sorry"),
    (r"\badmit\b", "admit"),
    (r"^\s*axiom\b", "axiom"),
    (r"^\s*unsafe\b", "unsafe"),
    (r"@\[.*implemented_by.*\]", "implemented_by"),
    (r"@\[.*extern.*\]", "extern"),
]


def audit_lean(root: pathlib.Path) -> dict:
    lean_dir = root / "kernel-lean"
    if not lean_dir.exists():
        return {"enabled": False, "pass": True, "files_checked": 0, "violations": []}

    files = sorted(lean_dir.rglob("*.lean"))
    violations = []
    for lf in files:
        text = lf.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(text.splitlines(), 1):
            stripped = line.split("--", 1)[0]
            for pat, label in FORBIDDEN:
                if re.search(pat, stripped):
                    violations.append({
                        "file": str(lf.relative_to(root)),
                        "line": idx,
                        "kind": label,
                        "snippet": stripped.strip(),
                    })
    return {
        "enabled": True,
        "pass": len(violations) == 0 and len(files) > 0,
        "files_checked": len(files),
        "violations": violations,
    }


def main() -> None:
    res = audit_lean(pathlib.Path.cwd())
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
