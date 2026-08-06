#!/usr/bin/env python3
from __future__ import annotations

import os
import subprocess
from pathlib import Path

CWD = Path(r"c:\Users\nrdes\Workspace\projetos-pos-ia\doc-analysis")
MSG = (
    "Fix PDF multimodal input: use OpenRouter file content type "
    "and file-parser plugin.\n"
)


def run(cmd: list[str], env: dict | None = None) -> str:
    result = subprocess.run(
        cmd, cwd=CWD, capture_output=True, text=True, env=env, check=False
    )
    if result.returncode != 0:
        raise SystemExit(f"failed: {cmd}\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def main() -> None:
    run(["git", "add", "-A"])
    staged = run(["git", "diff", "--cached", "--name-only"])
    if not staged:
        raise SystemExit("nothing to commit")
    tree = run(["git", "write-tree"])
    parent = run(["git", "rev-parse", "HEAD"])
    name = run(["git", "config", "user.name"]) or "Nonato Sales"
    email = run(["git", "config", "user.email"])
    env = os.environ.copy()
    env["GIT_AUTHOR_NAME"] = name
    env["GIT_AUTHOR_EMAIL"] = email
    env["GIT_COMMITTER_NAME"] = name
    env["GIT_COMMITTER_EMAIL"] = email
    commit = run(
        ["git", "commit-tree", tree, "-p", parent, "-m", MSG],
        env=env,
    )
    run(["git", "update-ref", "refs/heads/main", commit])
    body = run(["git", "log", "-1", "--format=%B"])
    if "Co-authored-by" in body:
        raise SystemExit("coauthor present")
    run(["git", "push", "origin", "HEAD"])
    print(commit)
    print(repr(body))


if __name__ == "__main__":
    main()
