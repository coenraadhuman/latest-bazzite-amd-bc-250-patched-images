from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from bc250_packages import CHANNELS, FAMILY_ORDER, Repository
from ghcr_images import unique_package_commit_tag

README = Path(__file__).resolve().parent.parent / "README.md"
FIXES_HEADING = "What every image adds:"
RELATIVE_LINK = re.compile(r"\]\((?!https?://)([^)]+)\)")
RELEASE_ONLY_ITEMS = [
    "| Steam's OS update channel stays on Stable | It can't switch you off the BC-250 image | — |",
    "| Signed images | For `ostree-image-signed` rebases | — |",
]


@dataclass(frozen=True)
class Build:
    date_display: str
    commit: str | None
    run_url: str | None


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


def family_label(families: set[str]) -> str:
    return "/".join(family for family in FAMILY_ORDER if family in families)


def family_rank(families: set[str]) -> int:
    ranks = [FAMILY_ORDER.index(family) for family in families if family in FAMILY_ORDER]
    return min(ranks) if ranks else len(FAMILY_ORDER)


def base_version_summary(entries: list[dict]) -> str:
    parts: list[str] = []
    for channel in CHANNELS:
        families_by_base: dict[str, set[str]] = {}
        for entry in entries:
            if entry["channel"] == channel["channel"]:
                families_by_base.setdefault(entry["base_version"], set()).add(entry["family"])
        if not families_by_base:
            continue
        ordered = sorted(families_by_base.items(), key=lambda item: (family_rank(item[1]), item[0]))
        bases = ", ".join(f"{family_label(families)} `{base}`" for base, families in ordered)
        parts.append(f"{channel['label']}: {bases}")
    return "; ".join(parts)


def channel_entries(entries: list[dict], channel: str) -> list[dict]:
    return [entry for entry in entries if entry["channel"] == channel and entry["kind"] == "normal"]


def install_block(repository: Repository, entry: dict) -> list[str]:
    return [
        f"{entry['variant']}:",
        "",
        "```bash",
        f"rpm-ostree rebase ostree-image-signed:docker://{repository.image_ref(entry['name'], 'latest')}",
        "systemctl reboot",
        "```",
        "",
    ]


def markdown_table(repository: Repository, entries: list[dict]) -> str:
    lines = [
        "| Variant | Bazzite base | Image | Exact tag | Digest |",
        "| --- | --- | --- | --- | --- |",
    ]
    for entry in entries:
        image = repository.image(entry["name"])
        lines.append(
            f"| {entry['variant']} | `{entry['base_version']}` | [`{image}`]({repository.package_url(entry['name'])}) | "
            f"`{entry['exact_tag']}` | `{entry['digest']}` |"
        )
    return "\n".join(lines)


def header_section(repository: Repository, build: Build, entries: list[dict]) -> list[str]:
    lines = [
        f"# Bazzite BC-250 Patched Images {build.date_display}",
        "",
        "New Bazzite AMD BC-250 patched image batch published to GHCR.",
        "",
        "> [!IMPORTANT]",
        "> These are OCI images, not ISOs. Install stock Bazzite first, then rebase to one of these images.",
        f"> Coming from stock Bazzite, follow the install steps: {repository.doc_url('docs/install.md')}",
        "",
        "## What changed",
        "",
        f"- Built on Bazzite base versions: {base_version_summary(entries)}.",
    ]
    published = {entry["family"] for entry in entries if entry["kind"] == "normal"}
    if published:
        lines.append(f"- Published images: {', '.join(family for family in FAMILY_ORDER if family in published)}.")
    return lines


def fixes_section(repository: Repository) -> list[str]:
    return [
        "",
        "## Included in every image",
        "",
        "Every fix is on by default. Fixes with a `ujust` command can be turned off with it. Check them all with `ujust bc250-check`.",
        "",
        *image_fixes(repository),
        *RELEASE_ONLY_ITEMS,
        "",
    ]


def channel_section(repository: Repository, channel: dict, entries: list[dict]) -> list[str]:
    title = "Recommended stable images" if channel["channel"] == "stable" else f"{channel['label']} images"
    lines = [
        f"## {title}",
        "",
        "Pick the image that matches the Bazzite image you would otherwise install.",
        "",
        markdown_table(repository, entries),
        "",
        f"### Switch to signed {channel['label'].lower()} images",
        "",
        "Run these after the first, unverified rebase from the install steps, or to move between variants of the same desktop.",
        "",
    ]
    for entry in entries:
        lines.extend(install_block(repository, entry))
    lines.extend(["Pin this exact build by replacing `latest` with the exact tag from the table above.", ""])
    return lines


def links_section(repository: Repository, entries: list[dict]) -> list[str]:
    return [
        "## Documentation",
        "",
        f"- Main README: {repository.url}",
        f"- Install, first unverified rebase, rollback: {repository.doc_url('docs/install.md')}",
        f"- Included fixes and how to check them: {repository.doc_url('docs/fixes.md')}",
        "",
        "## Package pages",
        "",
        *(f"- {repository.package_url(entry['name'])}" for entry in entries),
    ]


def source_section(build: Build, entries: list[dict]) -> list[str]:
    lines = ["", "## Source build", ""]
    if build.run_url:
        lines.append(f"- Workflow run: {build.run_url}")
    if build.commit:
        lines.append(f"- Commit: `{build.commit}`")
    elif commit_tag := unique_package_commit_tag(entries):
        lines.append(f"- Package commit tag: `{commit_tag}`")
    lines.append(f"- Build date: `{build.date_display}`")
    return lines


def render_notes(repository: Repository, build: Build, entries: list[dict]) -> str:
    lines = header_section(repository, build, entries) + fixes_section(repository)
    for channel in CHANNELS:
        normal = channel_entries(entries, channel["channel"])
        if normal:
            lines.extend(channel_section(repository, channel, normal))
    lines.extend(links_section(repository, entries))
    lines.extend(source_section(build, entries))
    return "\n".join(lines).rstrip() + "\n"
