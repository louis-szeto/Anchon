#!/usr/bin/env python3
"""Deterministic numeric readiness & quality scorer (0-100) for Archon v1.2.0."""

import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lean_verify
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd: list[str]) -> bool:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        return r.returncode == 0
    except Exception:
        return False


def main() -> None:
    cwd = Path.cwd()
    rubric_path = cwd / ".archon/SCORE_RUBRIC.json"
    cfg_path = cwd / ".archon/config.json"

    cfg = json.loads(cfg_path.read_text()) if cfg_path.exists() else {"mode": "brownfield"}
    mode = cfg.get("mode", "brownfield")
    score = 0
    breakdown = []

    def add(name: str, pts: int, max_pts: int, ok: bool, note: str) -> None:
        nonlocal score
        earned = pts if ok else 0
        score += earned
        breakdown.append({"check": name, "earned": earned, "max": max_pts, "pass": ok, "note": note})

    add("constitution_and_glossary", 10, 10, (cwd / "AGENTS.md").exists() and (cwd / "GLOSSARY.md").exists(), "AGENTS.md + GLOSSARY.md present")
    triad_ok = all((cwd / f).exists() for f in ("docs/PRODUCT.md", "docs/DESIGN.md", "docs/SECURITY.md"))
    add("principle_triad_docs", 10, 10, triad_ok, "docs/PRODUCT.md + DESIGN.md + SECURITY.md (threat model)")
    add("done_and_review_contracts", 10, 10, (cwd / "DONE.md").exists() and (cwd / "REVIEW.md").exists(), "DONE.md + REVIEW.md present")
    add("codebase_map_present", 10, 10, (cwd / "docs/context/SYSTEM_MAP.md").exists(), "Architecture map in docs/context/SYSTEM_MAP.md")

    svc_dir = cwd / "docs/standards/services"
    svc_docs = list(svc_dir.glob("*.md")) if svc_dir.exists() else []
    add("verified_api_standards", 10, 10, len(svc_docs) > 0, f"{len(svc_docs)} verified service doc(s) in docs/standards/services/")

    script = Path(__file__).parent / "no_comments_check.py"
    flag = "--diff" if mode == "brownfield" else "--all"
    nc_ok = run_cmd([sys.executable, str(script), flag])
    add("no_comments_gate", 15, 15, nc_ok, f"no_comments_check.py {flag}")

    ci_ok = (cwd / ".github/workflows/cyber-first-ci.yml").exists()
    add("cyber_first_ci_wired", 15, 15, ci_ok, "8+2 cyber-first CI workflow present")

    lean_res = lean_verify.audit_lean(cwd)
    if not lean_res["enabled"]:
        add("lean_kernel_optional", 10, 10, True, "Optional Lean 4 kernel not enabled (full credit)")
    else:
        add(
            "lean_kernel_verified",
            10,
            10,
            lean_res["pass"],
            f"Verified {lean_res['files_checked']} Lean file(s), 0 holes/axioms"
            if lean_res["pass"]
            else f"Found {len(lean_res['violations'])} Lean hole/axiom violation(s)",
        )

    adrs = list((cwd / "docs/adrs").glob("*.md")) if (cwd / "docs/adrs").exists() else []
    add("adrs_recorded", 10, 10, len(adrs) > 0, f"{len(adrs)} ADR(s) in docs/adrs/")

    swarm_threshold = 90
    if rubric_path.exists():
        try:
            swarm_threshold = int(json.loads(rubric_path.read_text()).get("prod_swarm_min_score", 90))
        except Exception:
            pass

    result = {
        "mode": mode,
        "total_score": score,
        "max_score": 100,
        "prod_swarm_unlocked": score >= swarm_threshold,
        "prod_swarm_threshold": swarm_threshold,
        "breakdown": breakdown,
    }
    print(json.dumps(result, indent=2))
    sys.exit(0 if score >= 70 else 1)


if __name__ == "__main__":
    main()
