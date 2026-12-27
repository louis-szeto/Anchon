#!/usr/bin/env python3
"""Shared `.archon/` path resolver across git/Orca worktrees.

Uses `git rev-parse --git-common-dir` so every linked git worktree shares the
same `.archon/` runtime directory (kill switch, swarm leases, Boss approvals,
active TODO lock, and model routing config) with the main repository.
"""

import pathlib
import subprocess


def common_repo_root(cwd: pathlib.Path | None = None) -> pathlib.Path:
    base = (cwd or pathlib.Path.cwd()).resolve()
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--git-common-dir"],
            cwd=base,
            capture_output=True,
            text=True,
        )
        if res.returncode == 0 and res.stdout.strip():
            git_common = pathlib.Path(res.stdout.strip())
            if not git_common.is_absolute():
                git_common = (base / git_common).resolve()
            else:
                git_common = git_common.resolve()
            return git_common.parent
    except Exception:
        pass
    return base


def archon_dir(cwd: pathlib.Path | None = None) -> pathlib.Path:
    return common_repo_root(cwd) / ".archon"
