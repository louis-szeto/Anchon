#!/usr/bin/env python3
"""Deterministic System-Prompt & Skill Token-Budget Auditor (Pyramid v2).

Measures always-loaded prose bytes and estimated tokens across `AGENTS.md`,
`CLAUDE.md`, `docs/{PRODUCT,DESIGN,SECURITY,GOALS}.md`, and all `SKILL.md`
frontmatter descriptions—flagging bloat and unactionable platitudes so rules
stay in deterministic checks instead of burning context tokens on every turn.
"""

import argparse
import json
import pathlib
import re
import sys

PLATITUDE_PATTERNS = [
    (r"\bwrite clean code\b", "platitude: replace with concrete lint/type rule"),
    (r"\bfollow best practices\b", "platitude: specify the exact rule or check"),
    (r"\bbe thorough\b", "platitude: define measurable acceptance check"),
    (r"\bpay attention to detail\b", "platitude: convert into automated gate"),
    (r"\bwrite good tests\b", "platitude: define coverage/mutation/property target"),
    (r"\bvalue quality\b", "platitude: use 'When A conflicts with B, choose A because...'"),
    (r"\bmake it secure\b", "platitude: point to docs/SECURITY.md threat model & SAST gate"),
]

DEFAULT_MAX_SKILL_COUNT = 8
DEFAULT_MAX_ALWAYS_LOADED_TOKENS = 4000


def est_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4) if text else 0


def parse_frontmatter_desc(md_text: str) -> str:
    if not md_text.startswith("---"):
        return ""
    parts = md_text.split("---", 2)
    if len(parts) < 3:
        return ""
    fm = parts[1]
    m = re.search(r"^description:\s*(.+)$", fm, re.M)
    return m.group(1).strip().strip('"').strip("'") if m else ""


def audit_repo(
    root: pathlib.Path,
    max_skills: int = DEFAULT_MAX_SKILL_COUNT,
    max_tokens: int = DEFAULT_MAX_ALWAYS_LOADED_TOKENS,
) -> dict:
    files_report = []
    total_chars = 0

    for rel in ("AGENTS.md", "docs/PRODUCT.md", "docs/DESIGN.md", "docs/SECURITY.md", "docs/GOALS.md", "REVIEW.md"):
        p = root / rel
        if p.exists() and p.is_file():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            c = len(txt)
            total_chars += c
            platitudes = []
            for pat, reason in PLATITUDE_PATTERNS:
                if re.search(pat, txt, re.I):
                    platitudes.append(reason)
            files_report.append({
                "file": rel,
                "chars": c,
                "est_tokens": est_tokens(txt),
                "platitudes": platitudes,
            })

    skill_dirs = [
        root / "skills",
        root / ".claude" / "skills",
    ]
    seen_skills: dict[str, str] = {}
    for sdir in skill_dirs:
        if not sdir.exists():
            continue
        for sp in sorted(sdir.glob("*/SKILL.md")):
            sname = sp.parent.name
            if sname in seen_skills:
                continue
            txt = sp.read_text(encoding="utf-8", errors="ignore")
            seen_skills[sname] = parse_frontmatter_desc(txt)

    skill_desc_chars = sum(len(d) for d in seen_skills.values())
    total_chars += skill_desc_chars
    total_est_tokens = est_tokens("x" * total_chars) if total_chars else 0

    platitude_hits = sum(len(f["platitudes"]) for f in files_report)
    warnings = []
    if len(seen_skills) > max_skills:
        warnings.append(f"Skill count {len(seen_skills)} exceeds lean budget {max_skills}; consolidate into core skills + on-demand /commands.")
    if total_est_tokens > max_tokens:
        warnings.append(f"Always-loaded prompt budget (~{total_est_tokens} tokens) exceeds {max_tokens}; move enforceable rules into lints/CLIs.")
    if platitude_hits:
        warnings.append(f"Found {platitude_hits} unactionable platitude(s); rewrite as falsifiable tie-breakers or deterministic checks.")

    return {
        "pass": len(warnings) == 0,
        "skill_count": len(seen_skills),
        "max_skills": max_skills,
        "skill_descriptions_est_tokens": est_tokens("x" * skill_desc_chars) if skill_desc_chars else 0,
        "always_loaded_est_tokens": total_est_tokens,
        "max_always_loaded_tokens": max_tokens,
        "platitude_hits": platitude_hits,
        "files": files_report,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit always-loaded system prompt & skill description token budget.")
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path.cwd())
    parser.add_argument("--max-skills", type=int, default=DEFAULT_MAX_SKILL_COUNT)
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_ALWAYS_LOADED_TOKENS)
    args = parser.parse_args()

    res = audit_repo(args.root, max_skills=args.max_skills, max_tokens=args.max_tokens)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
