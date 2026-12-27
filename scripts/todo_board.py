#!/usr/bin/env python3
"""Per-Project TODO Board & Manual Per-Task Workflow Trigger for Archon.

Imports Markdown checklists, JSON exports (GitHub/Linear/Jira), or plain-text
lists into `.archon/todo_board.json` (syncing `TODO_BOARD.md`), and lets the
Boss manually trigger one task at a time (`archon todo run T-001`) through the
entire Archon pipeline without auto-advancing to other queued tasks.
"""

import argparse
import datetime as dt
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import archon_paths

CFG_DIR = archon_paths.archon_dir()
BOARD_FILE = CFG_DIR / "todo_board.json"
ACTIVE_FILE = CFG_DIR / "active_task.json"
BOARD_MD = archon_paths.common_repo_root() / "TODO_BOARD.md"


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def load_board() -> dict:
    if BOARD_FILE.exists():
        try:
            return json.loads(BOARD_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"next_id": 1, "tasks": []}


def render_markdown(board: dict) -> None:
    lines = [
        "# Archon Project TODO Board",
        "",
        "Run `archon todo run <ID>` (or `/archon-task <ID>` in chat) to trigger the full Archon workflow for a single task.",
        "",
        "| ID | Status | Priority | Title |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for t in board["tasks"]:
        lines.append(f"| `{t['id']}` | `{t['status']}` | {t.get('priority', 'P1')} | {t['title']} |")
    BOARD_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def save_board(board: dict) -> None:
    CFG_DIR.mkdir(parents=True, exist_ok=True)
    BOARD_FILE.write_text(json.dumps(board, indent=2) + "\n", encoding="utf-8")
    render_markdown(board)


def add_task(board: dict, title: str, priority: str = "P1", notes: str = "", status: str = "queued") -> dict | None:
    clean = title.strip()
    if not clean:
        return None
    existing_titles = {t["title"].strip().lower() for t in board["tasks"]}
    if clean.lower() in existing_titles:
        return None
    tid = f"T-{board['next_id']:03d}"
    board["next_id"] += 1
    task = {
        "id": tid,
        "title": clean,
        "priority": priority,
        "notes": notes.strip(),
        "status": status,
        "created_at": utc_now(),
        "updated_at": utc_now(),
    }
    board["tasks"].append(task)
    return task


def import_file(path: pathlib.Path) -> dict:
    board = load_board()
    raw = path.read_text(encoding="utf-8")
    added = []

    if path.suffix.lower() == ".json":
        payload = json.loads(raw)
        items = payload if isinstance(payload, list) else payload.get("tasks") or payload.get("issues") or payload.get("items") or []
        for item in items:
            if isinstance(item, str):
                t = add_task(board, item)
            else:
                title = item.get("title") or item.get("name") or item.get("summary") or ""
                prio = item.get("priority") or "P1"
                notes = item.get("notes") or item.get("description") or item.get("body") or ""
                st = "done" if str(item.get("status", "")).lower() in ("done", "closed", "completed") else "queued"
                t = add_task(board, title, str(prio), str(notes), st)
            if t:
                added.append(t["id"])
    else:
        for line in raw.splitlines():
            m = re.match(r"^\s*[-*]\s*\[([ xX])\]\s+(.+)$", line)
            if m:
                done = m.group(1).lower() == "x"
                title = m.group(2).strip()
                t = add_task(board, title, status="done" if done else "queued")
                if t:
                    added.append(t["id"])
                continue
            m2 = re.match(r"^\s*(?:\d+\.|[-*])\s+(.+)$", line)
            if m2 and not line.strip().startswith("#"):
                t = add_task(board, m2.group(1).strip())
                if t:
                    added.append(t["id"])

    save_board(board)
    return {"imported_count": len(added), "added_ids": added, "total_tasks": len(board["tasks"])}


def find_task(board: dict, tid: str) -> dict:
    for t in board["tasks"]:
        if t["id"].upper() == tid.upper():
            return t
    raise SystemExit(f"Task '{tid}' not found in {BOARD_FILE}.")


def run_task(tid: str, force: bool = False) -> dict:
    board = load_board()
    if ACTIVE_FILE.exists() and not force:
        cur = json.loads(ACTIVE_FILE.read_text(encoding="utf-8"))
        if cur.get("id", "").upper() != tid.upper():
            raise SystemExit(
                f"REFUSED: Task '{cur['id']}' is already active. Complete it (`archon todo done {cur['id']}`), "
                f"block it, or pass --force to switch."
            )
    task = find_task(board, tid)
    task["status"] = "active"
    task["updated_at"] = utc_now()
    save_board(board)
    ACTIVE_FILE.write_text(json.dumps(task, indent=2) + "\n", encoding="utf-8")
    return {
        "triggered": task["id"],
        "title": task["title"],
        "status": "active",
        "chat_prompt": (
            f"Run the full Archon workflow for ONLY task {task['id']}: {task['title']}. "
            f"Ask the Boss for any unresolved decisions, execute end-to-end with TDD + adversarial review + verify, "
            f"then run `archon todo done {task['id']}` and STOP without starting any other TODO."
        ),
    }


def mark_done(tid: str) -> dict:
    board = load_board()
    task = find_task(board, tid)
    task["status"] = "done"
    task["updated_at"] = utc_now()
    save_board(board)
    if ACTIVE_FILE.exists():
        cur = json.loads(ACTIVE_FILE.read_text(encoding="utf-8"))
        if cur.get("id", "").upper() == task["id"].upper():
            ACTIVE_FILE.unlink()
    return {"completed": task["id"], "title": task["title"], "active_task_cleared": True}


def mark_blocked(tid: str, reason: str) -> dict:
    board = load_board()
    task = find_task(board, tid)
    task["status"] = "blocked"
    task["notes"] = (task.get("notes", "") + f"\nBlocked: {reason}").strip()
    task["updated_at"] = utc_now()
    save_board(board)
    if ACTIVE_FILE.exists():
        cur = json.loads(ACTIVE_FILE.read_text(encoding="utf-8"))
        if cur.get("id", "").upper() == task["id"].upper():
            ACTIVE_FILE.unlink()
    return {"blocked": task["id"], "reason": reason}


def main() -> None:
    parser = argparse.ArgumentParser(description="Archon per-project TODO board & manual task trigger")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_imp = sub.add_parser("import")
    p_imp.add_argument("file", type=pathlib.Path)

    p_add = sub.add_parser("add")
    p_add.add_argument("title")
    p_add.add_argument("--priority", default="P1")
    p_add.add_argument("--notes", default="")

    p_ls = sub.add_parser("list")
    p_ls.add_argument("--status", default=None)

    p_run = sub.add_parser("run")
    p_run.add_argument("task_id")
    p_run.add_argument("--force", action="store_true")

    p_dn = sub.add_parser("done")
    p_dn.add_argument("task_id")

    p_bl = sub.add_parser("block")
    p_bl.add_argument("task_id")
    p_bl.add_argument("--reason", required=True)

    args = parser.parse_args()
    if args.cmd == "import":
        print(json.dumps(import_file(args.file), indent=2))
    elif args.cmd == "add":
        board = load_board()
        t = add_task(board, args.title, args.priority, args.notes)
        save_board(board)
        print(json.dumps(t or {"status": "duplicate_skipped"}, indent=2))
    elif args.cmd == "list":
        board = load_board()
        tasks = [t for t in board["tasks"] if not args.status or t["status"] == args.status]
        print(json.dumps({"tasks": tasks, "active_task": json.loads(ACTIVE_FILE.read_text()) if ACTIVE_FILE.exists() else None}, indent=2))
    elif args.cmd == "run":
        print(json.dumps(run_task(args.task_id, force=args.force), indent=2))
    elif args.cmd == "done":
        print(json.dumps(mark_done(args.task_id), indent=2))
    elif args.cmd == "block":
        print(json.dumps(mark_blocked(args.task_id, args.reason), indent=2))


if __name__ == "__main__":
    main()
