#!/usr/bin/env python3
"""Linux Bubblewrap (`bwrap`) Isolated Verification Runner for Archon.

Executes untrusted build/test/verification commands in an unprivileged namespace
sandbox with read-only system toolchains, dropped capabilities, and a fresh
isolated copy of the workspace.
"""

import pathlib
import shutil
import subprocess
import sys
import tempfile

SYSTEM_DIRS = ("/usr", "/bin", "/sbin", "/lib", "/lib32", "/lib64")


def build_bwrap_cmd(workspace: pathlib.Path, scratch_work: pathlib.Path, argv: list[str]) -> list[str]:
    bwrap = shutil.which("bwrap") if sys.platform.startswith("linux") else None
    if not bwrap:
        raise RuntimeError("Linux Bubblewrap (`bwrap`) is not installed on this host.")

    mounts = [d for d in SYSTEM_DIRS if pathlib.Path(d).is_dir()]
    if any(workspace.resolve().is_relative_to(pathlib.Path(m).resolve()) for m in mounts):
        raise RuntimeError("Workspace must live outside system toolchain directories.")

    shutil.copytree(workspace, scratch_work, symlinks=False, dirs_exist_ok=True)

    cmd = [
        bwrap,
        "--unshare-all",
        "--unshare-user",
        "--disable-userns",
        "--die-with-parent",
        "--new-session",
        "--cap-drop",
        "ALL",
    ]
    for m in mounts:
        cmd.extend(["--ro-bind", m, m])
    cmd.extend([
        "--proc", "/proc",
        "--dev", "/dev",
        "--tmpfs", "/tmp",
        "--bind", str(scratch_work), "/work",
        "--chdir", "/work",
        "--",
        *argv,
    ])
    return cmd


def main() -> None:
    argv = sys.argv[1:]
    if argv and argv[0] == "--":
        argv = argv[1:]
    if not argv:
        raise SystemExit("Usage: archon sandbox -- <command> [args...]")

    with tempfile.TemporaryDirectory() as td:
        scratch_work = pathlib.Path(td) / "work"
        try:
            cmd = build_bwrap_cmd(pathlib.Path.cwd(), scratch_work, argv)
        except RuntimeError as exc:
            print(f"[archon sandbox] {exc}", file=sys.stderr)
            sys.exit(2)
        res = subprocess.run(cmd)
        sys.exit(res.returncode)


if __name__ == "__main__":
    main()
