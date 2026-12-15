from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from bc250_packages import FAMILY_ORDER, Repository
from release_changes import Commit, render_changes
from release_components import render_components

README = Path(__file__).resolve().parent.parent / "README.md"
FIXES_HEADING = "What every image adds:"
RELATIVE_LINK = re.compile(r"\]\((?!https?://)([^)]+)\)")
BAZZITE_RELEASES = "https://github.com/ublue-os/bazzite/releases/tag"
PACKAGE_PREFIX = "bazzite-bc250-patched-"
RELEASE_ONLY_ITEMS = [
    "| Steam's OS update channel stays on Stable | It can't switch you off the BC-250 image | — |",
    "| Signed images | For `ostree-image-signed` rebases | — |",
]


@dataclass(frozen=True)
class Release:
    version: str
    previous: str | None
    target: str
    run_url: str | None

    @property
    def title(self) -> str:
        return f"{self.version}: BC-250 Stable (F{self.version})"


def image_fixes(repository: Repository, readme: Path = README) -> list[str]:
    lines = readme.read_text(encoding="utf-8").splitlines()
    start = lines.index(FIXES_HEADING) + 1
    fixes: list[str] = []
    for line in lines[start:]:
        if line.startswith("|"):
            fixes.append(RELATIVE_LINK.sub(lambda match: f"]({repository.doc_url(match.group(1))})", line))
        elif fixes:
            break
    if not fixes:
        raise SystemExit(f"No fixes found under '{FIXES_HEADING}' in {readme}")
    return fixes


def bases_by_version(entries: list[dict]) -> dict[str, list[str]]:
    bases: dict[str, list[str]] = {}
    for entry in sorted(entries, key=lambda entry: FAMILY_ORDER.index(entry["family"])):
        bases.setdefault(entry["base_version"], []).append(entry["family"])
    return bases


def bazzite_links(entries: list[dict]) -> str:
    bases = bases_by_version(entries)
    links = [f"[`{base}`]({BAZZITE_RELEASES}/{base})" for base in sorted(bases)]
    if len(bases) == 1:
        return links[0]
    return ", ".join(f"{link} ({', '.join(bases[base])})" for link, base in zip(links, sorted(bases)))


def intro_section(release: Release, entries: list[dict]) -> list[str]:
    since = (
        f"From previous version `{release.previous}` there have been the following changes."
        if release.previous
        else "This is the first release."
    )
    return [
        f"This is an automatically generated changelog for release `{release.version}`.",
        "",
        f"Built on Bazzite {bazzite_links(entries)}. {since}",
        "",
    ]


def changes_section(repository: Repository, release: Release, entries: list[dict], commits: list[Commit]) -> list[str]:
    changes = render_changes(repository, commits) or [f"No BC-250 changes since `{release.previous}`.", ""]
    bazzite = [
        "### Bazzite changes",
        f"Kernel, Mesa, packages and Bazzite's own commits: the Bazzite release notes for {bazzite_links(entries)}.",
        "",
    ]
    return ["### BC-250 changes", *changes, *bazzite]


def images_section(repository: Repository, entries: list[dict]) -> list[str]:
    lines = ["### Images", "| Variant | Image | Version tag | Digest |", "| --- | --- | --- | --- |"]
    for entry in entries:
        image = repository.image(entry["name"])
        lines.append(
            f"| {entry['variant']} | [`{image}`]({repository.package_url(entry['name'])}) | "
            f"`{entry['base_version']}` | `{entry['digest']}` |"
        )
    return [*lines, ""]


def fixes_section(repository: Repository) -> list[str]:
    return [
        "### What every image adds",
        "Every fix is on by default. Fixes with a `ujust` command can be turned off with it. Check them all with `ujust bc250-check`.",
        "",
        *image_fixes(repository),
        *RELEASE_ONLY_ITEMS,
        "",
    ]


def rebase_section(repository: Repository, release: Release, entries: list[dict]) -> list[str]:
    variants = ", ".join(f"`{entry['name'].removeprefix(PACKAGE_PREFIX)}`" for entry in entries)
    image = repository.image(f"{PACKAGE_PREFIX}<variant>")
    return [
        "### How to rebase",
        f"Coming from stock Bazzite, follow the [install steps]({repository.doc_url('docs/install.md')}) first. "
        f"Then, with `<variant>` one of {variants}:",
        "```bash",
        f"rpm-ostree rebase ostree-image-signed:docker://{image}:latest",
        "```",
        f"To pin this version, replace `latest` with `{release.version}`.",
        "",
    ]


def source_section(release: Release) -> list[str]:
    lines = ["### Source build", f"- Commit: `{release.target}`"]
    if release.run_url:
        lines.append(f"- Workflow run: {release.run_url}")
    return lines


def render_notes(repository: Repository, release: Release, entries: list[dict], commits: list[Commit]) -> str:
    lines = [
        *intro_section(release, entries),
        *changes_section(repository, release, entries, commits),
        "### BC-250 components",
        *render_components(repository, release.target),
        "",
        *images_section(repository, entries),
        *fixes_section(repository),
        *rebase_section(repository, release, entries),
        *source_section(release),
    ]
    return "\n".join(lines).rstrip() + "\n"
