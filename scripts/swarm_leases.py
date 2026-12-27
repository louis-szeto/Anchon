#!/usr/bin/env python3
"""Deterministic Disjoint-Path Swarm Lease Manager for Archon.

Prevents parallel swarm workers from colliding on overlapping file/directory
paths, enforces expiring TTL leases, and caps concurrent active writers.
"""

import argparse
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import archon_paths

LEASES_FILE = archon_paths.archon_dir() / "swarm_leases.json"
DEFAULT_MAX_WRITERS = 3
HARD_MAX_WRITERS = 16


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def norm_path(p: str) -> str:
    cleaned = pathlib.PurePosixPath(p.replace("\\", "/").lstrip("./")).as_posix()
    return "" if cleaned == "." else cleaned


def paths_overlap(a: str, b: str) -> bool:
    na, nb = norm_path(a), norm_path(b)
    if na == "" or nb == "":
        return True
    if na == nb:
        return True
    return na.startswith(nb + "/") or nb.startswith(na + "/")


def load_state() -> dict:
    if LEASES_FILE.exists():
        try:
            return json.loads(LEASES_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"max_writers": DEFAULT_MAX_WRITERS, "leases": []}


def save_state(state: dict) -> None:
    LEASES_FILE.parent.mkdir(parents=True, exist_ok=True)
    LEASES_FILE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def prune_expired(state: dict) -> int:
    now = utc_now()
    before = len(state["leases"])
    state["leases"] = [
        l for l in state["leases"] if dt.datetime.fromisoformat(l["expires_at"]) > now
    ]
    return before - len(state["leases"])


def claim(worker: str, paths: list[str], ttl_minutes: int, max_writers: int | None) -> None:
    state = load_state()
    prune_expired(state)
    cap = state.get("max_writers", DEFAULT_MAX_WRITERS)
    if max_writers is not None:
        if not (1 <= max_writers <= HARD_MAX_WRITERS):
            raise SystemExit(f"max_writers must be between 1 and {HARD_MAX_WRITERS}")
        cap = max_writers
        state["max_writers"] = cap

    active_workers = {l["worker"] for l in state["leases"]}
    if worker not in active_workers and len(active_workers) >= cap:
        raise SystemExit(
            f"REFUSED: Concurrent writer cap ({cap}) reached by {sorted(active_workers)}. "
            "Release a lease or raise cap with Boss approval."
        )

    normed = [norm_path(p) for p in paths]
    for existing in state["leases"]:
        if existing["worker"] == worker:
            continue
        for ep in existing["paths"]:
            for np in normed:
                if paths_overlap(ep, np):
                    raise SystemExit(
                        f"REFUSED: Path overlap between requested '{np}' and active lease "
                        f"'{ep}' held by worker '{existing['worker']}'."
                    )

    now = utc_now()
    lease = {
        "worker": worker,
        "paths": normed,
        "claimed_at": now.isoformat(),
        "expires_at": (now + dt.timedelta(minutes=ttl_minutes)).isoformat(),
    }
    state["leases"] = [l for l in state["leases"] if l["worker"] != worker] + [lease]
    save_state(state)
    print(json.dumps({"status": "claimed", "lease": lease, "active_workers": len(state["leases"])}, indent=2))


def release(worker: str) -> None:
    state = load_state()
    before = len(state["leases"])
    state["leases"] = [l for l in state["leases"] if l["worker"] != worker]
    save_state(state)
    print(json.dumps({"status": "released", "worker": worker, "removed": before - len(state["leases"])}))


def status() -> None:
    state = load_state()
    pruned = prune_expired(state)
    if pruned:
        save_state(state)
    print(json.dumps({"max_writers": state["max_writers"], "pruned_expired": pruned, "leases": state["leases"]}, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Archon disjoint-path swarm lease manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_c = sub.add_parser("claim")
    p_c.add_argument("--worker", required=True)
    p_c.add_argument("--paths", nargs="+", required=True)
    p_c.add_argument("--ttl-minutes", type=int, default=45)
    p_c.add_argument("--max-writers", type=int, default=None)

    p_r = sub.add_parser("release")
    p_r.add_argument("--worker", required=True)

    sub.add_parser("status")

    args = parser.parse_args()
    if args.cmd == "claim":
        claim(args.worker, args.paths, args.ttl_minutes, args.max_writers)
    elif args.cmd == "release":
        release(args.worker)
    elif args.cmd == "status":
        status()


if __name__ == "__main__":
    main()
