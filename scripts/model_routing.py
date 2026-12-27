#!/usr/bin/env python3
"""Orca Multi-Model Tier Routing inspector & cross-model independence checker."""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import archon_paths


def routing_file() -> pathlib.Path:
    return archon_paths.archon_dir() / "MODEL_ROUTING.json"


def load_routing() -> dict:
    rf = routing_file()
    if not rf.exists():
        raise SystemExit(f"Routing config not found at {rf}. Run `archon on` first.")
    return json.loads(rf.read_text(encoding="utf-8"))


def check_independence(data: dict) -> dict:
    roles = data.get("roles", {})
    violations = []
    for role_name, cfg in roles.items():
        for other in cfg.get("must_differ_from", []):
            if other not in roles:
                continue
            fam_a = str(cfg.get("model_family", "")).lower()
            fam_b = str(roles[other].get("model_family", "")).lower()
            mod_a = str(cfg.get("model", "")).lower()
            mod_b = str(roles[other].get("model", "")).lower()
            if (fam_a and fam_a == fam_b) or (mod_a and mod_a == mod_b):
                violations.append({
                    "role": role_name,
                    "conflicts_with": other,
                    "reason": f"'{role_name}' ({fam_a}/{mod_a}) must use a different model family than '{other}' ({fam_b}/{mod_b}).",
                })
    return {"pass": len(violations) == 0, "violations": violations}


def main() -> None:
    parser = argparse.ArgumentParser(description="Archon Orca multi-model tier routing")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("show")
    p_for = sub.add_parser("for")
    p_for.add_argument("role")
    sub.add_parser("check")

    args = parser.parse_args()
    data = load_routing()
    if args.cmd == "show":
        print(json.dumps(data, indent=2))
    elif args.cmd == "for":
        roles = data.get("roles", {})
        if args.role not in roles:
            raise SystemExit(f"Unknown role '{args.role}'. Valid roles: {', '.join(sorted(roles))}")
        print(json.dumps({"role": args.role, **roles[args.role]}, indent=2))
    elif args.cmd == "check":
        res = check_independence(data)
        print(json.dumps(res, indent=2))
        sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
