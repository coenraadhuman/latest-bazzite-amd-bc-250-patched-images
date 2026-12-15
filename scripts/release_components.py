from __future__ import annotations

import re
from pathlib import Path

from bc250_packages import Repository

ROOT = Path(__file__).resolve().parent.parent
BUILD_SCRIPTS = "files/scripts/build-*.sh"
MANGOHUD_PATCH = "files/scripts/patches/mangohud-bc250.patch"
COMMIT = re.compile(r'^commit="([0-9a-f]{40})"$', re.MULTILINE)
SOURCE = re.compile(r'^url="https://github\.com/([^/]+/[^/]+)/archive/', re.MULTILINE)


def pinned_sources(root: Path = ROOT) -> list[tuple[str, str]]:
    sources: list[tuple[str, str]] = []
    for script in sorted(root.glob(BUILD_SCRIPTS)):
        text = script.read_text(encoding="utf-8")
        commit, source = COMMIT.search(text), SOURCE.search(text)
        if commit and source:
            sources.append((source.group(1), commit.group(1)))
    return sources


def render_components(repository: Repository, target: str, root: Path = ROOT) -> list[str]:
    lines = ["| Name | Version |", "| --- | --- |"]
    for source, commit in pinned_sources(root):
        lines.append(f"| **[{source}](https://github.com/{source})** | [`{commit[:7]}`](https://github.com/{source}/commit/{commit}) |")
    patch = f"{repository.url}/blob/{target}/{MANGOHUD_PATCH}"
    lines.append(f"| **MangoHud** | Bazzite's, with the [BC-250 patch]({patch}) |")
    return lines
