from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass

from bc250_packages import Repository
from ghcr_images import BAZZITE_VERSION, version_key

SECTIONS = {
    "feat": "Features",
    "fix": "Bug Fixes",
    "perf": "Performance Improvements",
    "revert": "Reverts",
    "docs": "Documentation",
    "style": "Styles",
    "refactor": "Code Refactoring",
    "test": "Tests",
    "build": "Build System",
    "ci": "Continuous Integration",
    "chore": "Miscellaneous Chores",
}
BREAKING = "⚠ Breaking Changes"
OTHER = "Other Changes"
HEADER = re.compile(r"^(?P<type>\w+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?: (?P<subject>.+)$")
FIELD = "\x1f"


@dataclass(frozen=True)
class Commit:
    sha: str
    section: str
    scope: str
    subject: str
    hidden: bool = False


def parse_commit(sha: str, header: str) -> Commit:
    match = HEADER.match(header)
    if not match:
        return Commit(sha, OTHER, "", header)
    kind, scope = match["type"], match["scope"] or ""
    section = BREAKING if match["breaking"] else SECTIONS.get(kind, OTHER)
    return Commit(sha, section, scope, match["subject"], hidden=kind == "chore" and scope == "release")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=True).stdout


def previous_release(version: str) -> str | None:
    older = [tag for tag in git("tag", "--list").split() if BAZZITE_VERSION.fullmatch(tag)]
    older = [tag for tag in older if version_key(tag) < version_key(version)]
    return max(older, key=version_key, default=None)


def commits_since(previous: str | None, target: str) -> list[Commit]:
    revisions = f"{previous}..{target}" if previous else target
    output = git("log", "--no-merges", f"--format=%H{FIELD}%s", revisions)
    commits = [parse_commit(*line.split(FIELD, 1)) for line in output.splitlines() if line]
    return [commit for commit in commits if not commit.hidden]


def commit_line(repository: Repository, commit: Commit) -> str:
    scope = f"**{commit.scope}:** " if commit.scope else ""
    return f"- {scope}{commit.subject} ([{commit.sha[:7]}]({repository.url}/commit/{commit.sha}))"


def render_changes(repository: Repository, commits: list[Commit]) -> list[str]:
    lines: list[str] = []
    for section in [BREAKING, *SECTIONS.values(), OTHER]:
        in_section = [commit for commit in commits if commit.section == section]
        if in_section:
            lines.extend([f"#### {section}", *(commit_line(repository, commit) for commit in in_section), ""])
    return lines
