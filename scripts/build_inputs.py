from __future__ import annotations

import hashlib
import subprocess

BUILD_COMMIT_LABEL = "bc250.build-commit"
INPUTS_LABEL = "bc250.build-inputs"
INPUT_PATHS = ("recipes", "files")
SEARCH_DEPTH = 300


def git(*args: str) -> str:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=True).stdout


def inputs_hash(commit: str) -> str:
    lines: list[str] = []
    for entry in git("ls-tree", "-r", commit, "--", *INPUT_PATHS).splitlines():
        details, path = entry.split("\t", 1)
        if path.endswith(".md"):
            continue
        mode, _, blob = details.split()
        lines.append(f"{mode} {blob} 0\t{path}\n")
    return hashlib.sha256("".join(lines).encode()).hexdigest()


def commit_exists(commit: str) -> bool:
    proc = subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True, check=False)
    return proc.returncode == 0


def built_from(labels: dict[str, str]) -> str:
    commit = labels.get(BUILD_COMMIT_LABEL, "")
    if commit and commit_exists(commit):
        return commit
    wanted = labels.get(INPUTS_LABEL, "")
    if not wanted:
        return ""
    for candidate in git("rev-list", f"--max-count={SEARCH_DEPTH}", "HEAD").split():
        if inputs_hash(candidate) == wanted:
            return candidate
    return ""


def newest_commit(commits: set[str]) -> str:
    known = [commit for commit in commits if commit]
    if not known:
        return git("rev-parse", "HEAD").strip()
    return max(known, key=lambda commit: int(git("rev-list", "--count", commit)))
