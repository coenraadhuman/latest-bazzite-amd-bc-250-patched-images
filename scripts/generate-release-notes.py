#!/usr/bin/env python3
"""Generate grouped GitHub release notes for published BC-250 images."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path


CHANNELS = [
    {
        "channel": "stable",
        "label": "Stable",
        "suffix": "",
    },
]

BASE_PACKAGES = [
    {
        "kind": "normal",
        "family": "Deck",
        "variant": "Deck / Game Mode (KDE desktop)",
        "name": "bazzite-bc250-patched-deck",
    },
    {
        "kind": "normal",
        "family": "GNOME",
        "variant": "GNOME",
        "name": "bazzite-bc250-patched-gnome",
    },
    {
        "kind": "normal",
        "family": "KDE",
        "variant": "KDE",
        "name": "bazzite-bc250-patched-kde",
    },
    {
        "kind": "normal",
        "family": "Deck GNOME",
        "variant": "Deck / Game Mode (GNOME desktop)",
        "name": "bazzite-bc250-patched-deck-gnome",
    },
    {
        "kind": "normal",
        "family": "DX",
        "variant": "DX (KDE, developer tools)",
        "name": "bazzite-bc250-patched-dx",
    },
    {
        "kind": "normal",
        "family": "DX GNOME",
        "variant": "DX GNOME (developer tools)",
        "name": "bazzite-bc250-patched-dx-gnome",
    },
]

FAMILY_ORDER = ["Deck", "Deck GNOME", "GNOME", "KDE", "DX", "DX GNOME"]

PACKAGES = [
    {
        **base_package,
        "channel": channel["channel"],
        "channel_label": channel["label"],
        "name": f"{base_package['name']}{channel['suffix']}",
    }
    for channel in CHANNELS
    for base_package in BASE_PACKAGES
]

def normalize_date(value: str | None) -> tuple[str, str]:
    if value is None:
        today = dt.datetime.now(dt.timezone.utc).date()
        return today.strftime("%Y%m%d"), today.strftime("%Y.%m.%d")

    raw = value.strip()
    match = re.fullmatch(r"(\d{4})[.-]?(\d{2})[.-]?(\d{2})", raw)
    if not match:
        raise SystemExit(f"Invalid date '{value}'. Use YYYY.MM.DD, YYYY-MM-DD, or YYYYMMDD.")

    y, m, d = match.groups()
    dt.date(int(y), int(m), int(d))
    return f"{y}{m}{d}", f"{y}.{m}.{d}"


def run_json(command: list[str], retries: int, retry_delay: int) -> object:
    last_error = ""

    for attempt in range(1, retries + 1):
        proc = subprocess.run(command, text=True, capture_output=True, check=False)
        if proc.returncode == 0:
            return json.loads(proc.stdout)

        last_error = proc.stderr.strip() or proc.stdout.strip()
        if "HTTP 404" in last_error or "Not Found" in last_error:
            raise FileNotFoundError(last_error)

        if attempt < retries:
            time.sleep(retry_delay)

    raise RuntimeError(f"Command failed after {retries} attempts: {' '.join(command)}\n{last_error}")


def fetch_package_versions(owner: str, package: str, retries: int, retry_delay: int) -> list[dict]:
    errors: list[str] = []

    for scope in ("users", "orgs"):
        path = f"/{scope}/{owner}/packages/container/{package}/versions?per_page=100"
        try:
            data = run_json(["gh", "api", path], retries, retry_delay)
        except FileNotFoundError as exc:
            errors.append(str(exc))
            continue
        except RuntimeError as exc:
            errors.append(str(exc))
            continue

        if isinstance(data, list):
            return data

    if any("HTTP 404" in error or "Not Found" in error for error in errors):
        return []

    raise RuntimeError("\n".join(errors))


def bazzite_version(owner: str, package: str, digest: str, os_version: str) -> str:
    image = f"ghcr.io/{owner}/{package}@{digest}"
    template = '{{ index .Image.Config.Labels "org.opencontainers.image.version" }}'
    proc = subprocess.run(
        ["docker", "buildx", "imagetools", "inspect", image, "--format", template],
        text=True,
        capture_output=True,
        check=False,
    )
    version = proc.stdout.strip()
    if proc.returncode == 0 and re.fullmatch(r"\d+\.\d{8}(\.\d+)?", version):
        return version
    print(f"Could not read the Bazzite version of {image}: {proc.stderr.strip() or version}", file=sys.stderr)
    return f"Fedora {os_version}"


def version_tags(version: dict) -> list[str]:
    metadata = version.get("metadata") or {}
    container = metadata.get("container") or {}
    tags = container.get("tags") or []
    return [str(tag) for tag in tags]


def collect_entries(owner: str, date_ymd: str, retries: int, retry_delay: int) -> list[dict]:
    entries: list[dict] = []
    exact_tag_re = re.compile(rf"^{re.escape(date_ymd)}-(\d+)$")

    for package in PACKAGES:
        versions = fetch_package_versions(owner, package["name"], retries, retry_delay)

        for version in versions:
            tags = version_tags(version)
            exact_tags = sorted(tag for tag in tags if exact_tag_re.fullmatch(tag))
            if not exact_tags:
                continue

            exact_tag = exact_tags[-1]
            os_version = exact_tag.rsplit("-", 1)[-1]
            commit_tags = sorted(
                tag
                for tag in tags
                if re.fullmatch(r"(?!\d{8}-\d+$)[0-9a-f]{7,40}-\d+", tag)
            )
            digest = str(version.get("name", ""))
            if not digest.startswith("sha256:"):
                digest = f"sha256:{digest}"

            entries.append(
                {
                    **package,
                    "exact_tag": exact_tag,
                    "os_version": os_version,
                    "base_version": bazzite_version(owner, package["name"], digest, os_version),
                    "digest": digest,
                    "created_at": version.get("created_at", ""),
                    "commit_tag": commit_tags[-1] if commit_tags else "",
                }
            )
            break

    return entries


def list_dates(owner: str, retries: int, retry_delay: int) -> list[str]:
    dates: set[str] = set()
    date_tag_re = re.compile(r"^(\d{4})(\d{2})(\d{2})(?:-\d+)?$")

    for package in PACKAGES:
        versions = fetch_package_versions(owner, package["name"], retries, retry_delay)
        for version in versions:
            for tag in version_tags(version):
                match = date_tag_re.fullmatch(tag)
                if match:
                    dates.add(".".join(match.groups()))

    return sorted(dates)


def unique_package_commit_tag(entries: list[dict]) -> str:
    commit_tags = sorted(
        {
            entry["commit_tag"].split("-", 1)[0]
            for entry in entries
            if entry.get("commit_tag")
        }
    )
    return commit_tags[0] if len(commit_tags) == 1 else ""


def package_url(repo_url: str, package: str) -> str:
    return f"{repo_url}/pkgs/container/{package}"


def image_ref(owner: str, package: str, tag: str) -> str:
    return f"ghcr.io/{owner}/{package}:{tag}"


def install_block(owner: str, entry: dict, tag: str) -> str:
    return "\n".join(
        [
            f"{entry['variant']}:",
            "",
            "```bash",
            f"rpm-ostree rebase ostree-image-signed:docker://{image_ref(owner, entry['name'], tag)}",
            "systemctl reboot",
            "```",
        ]
    )


def markdown_table(entries: list[dict], owner: str, repo_url: str) -> str:
    lines = [
        "| Variant | Bazzite base | Image | Exact tag | Digest |",
        "| --- | --- | --- | --- | --- |",
    ]

    for entry in entries:
        image = f"ghcr.io/{owner}/{entry['name']}"
        package_link = package_url(repo_url, entry["name"])
        lines.append(
            f"| {entry['variant']} | `{entry['base_version']}` | [`{image}`]({package_link}) | "
            f"`{entry['exact_tag']}` | `{entry['digest']}` |"
        )

    return "\n".join(lines)


def base_version_summary(entries: list[dict]) -> str:
    channel_order = [channel["channel"] for channel in CHANNELS]
    channel_labels = {channel["channel"]: channel["label"] for channel in CHANNELS}
    family_order = FAMILY_ORDER
    grouped: dict[str, dict[str, set[str]]] = {}

    for entry in entries:
        channel_group = grouped.setdefault(entry["channel"], {})
        channel_group.setdefault(entry["base_version"], set()).add(entry["family"])

    def base_sort_key(item: tuple[str, set[str]]) -> tuple[int, str]:
        base_version, families = item
        ordered_families = [family_order.index(family) for family in families if family in family_order]
        return (min(ordered_families) if ordered_families else 99, base_version)

    parts: list[str] = []
    for channel in channel_order:
        if channel not in grouped:
            continue

        channel_parts: list[str] = []
        for base_version, families in sorted(grouped[channel].items(), key=base_sort_key):
            label = "/".join(family for family in family_order if family in families)
            channel_parts.append(f"{label} `{base_version}`")

        parts.append(f"{channel_labels[channel]}: {', '.join(channel_parts)}")

    return "; ".join(parts)


def channel_entries(entries: list[dict], channel: str, kind: str) -> list[dict]:
    return [entry for entry in entries if entry["channel"] == channel and entry["kind"] == kind]


def family_summary(entries: list[dict]) -> str:
    family_order = FAMILY_ORDER
    present = {entry["family"] for entry in entries}
    return ", ".join(family for family in family_order if family in present)


def render_notes(
    *,
    owner: str,
    repo: str,
    date_display: str,
    entries: list[dict],
    commit: str | None,
    run_url: str | None,
) -> str:
    repo_url = f"https://github.com/{owner}/{repo}"
    normal_entries = [entry for entry in entries if entry["kind"] == "normal"]

    lines: list[str] = [
        f"# Bazzite BC-250 Patched Images {date_display}",
        "",
        "New Bazzite AMD BC-250 patched image batch published to GHCR.",
        "",
        "> [!IMPORTANT]",
        "> These are OCI images, not ISOs. Install stock Bazzite first, then rebase to one of these images.",
        f"> Coming from stock Bazzite, follow the install steps: {repo_url}/blob/main/docs/install.md",
        "",
        "## What changed",
        "",
        f"- Built on Bazzite base versions: {base_version_summary(entries)}.",
    ]

    if normal_entries:
        lines.append(f"- Published images: {family_summary(normal_entries)}.")


    lines.extend(
        [
            "",
            "## Included in every image",
            "",
            "Every fix is on by default. Fixes with a `ujust` command can be turned off with it. Check them all with `ujust bc250-check`.",
            "",
            "- GPU frequency scaling with `cyan-skillfish-governor-smu`, including the MangoHud/radeontop `655%` GPU usage fix (`ujust bc250-governor`).",
            "- Temperature sensors and fan control through the `nct6687` driver.",
            "- CPU and GPU power, current and VRM temperature sensors through the `bc250_vrm` driver (`ujust bc250-vrm`).",
            "- CPU idle states and frequency scaling from the `e-tho/bc250-acpi-fix` ACPI tables.",
            "- Sleep and suspend turned off, because the BC-250 often doesn't wake up from it (`ujust bc250-no-sleep`).",
            "- VRAM split set to 6 GB on first boot without a BIOS flash, and set again after a CMOS clear (`ujust bc250-vram`).",
            "- Kernel arguments, applied automatically on first boot (`ujust bc250-kargs`):",
            "  - `amd_iommu=off` as a backup for the BIOS IOMMU setting;",
            "  - `mitigations=off` for more CPU performance;",
            "  - `ttm.pages_limit=3014656`, letting the GPU borrow up to 11.5 GB of RAM on top of the VRAM split.",
            "- zswap with a swap file sized to the drive (4 to 32 GB) instead of ZRAM, set up on first boot (`ujust bc250-zswap`). Without it, ZRAM is capped at a quarter of the RAM.",
            "- Hardware watchdog that reboots the board after a 60-second lockup (`ujust bc250-watchdog`).",
            "- HDMI-CEC turned on when the DisplayPort adapter passes CEC through, with the TV switched to the board after boot (`ujust bc250-cec`).",
            "- GPU health check, so Bazzite rolls back an update that breaks the GPU driver (`ujust bc250-health-check`).",
            "- Steam's OS update channel stays on Stable, so it can't switch you off the BC-250 image.",
            "- Signed images for `ostree-image-signed` rebases.",
            "",
        ]
    )

    for channel in CHANNELS:
        normal = channel_entries(entries, channel["channel"], "normal")

        if normal:
            section_name = "Recommended stable images" if channel["channel"] == "stable" else f"{channel['label']} images"
            lines.extend(
                [
                    f"## {section_name}",
                    "",
                    "Pick the image that matches the Bazzite image you would otherwise install.",
                    "",
                    markdown_table(normal, owner, repo_url),
                    "",
                    f"### Switch to signed {channel['label'].lower()} images",
                    "",
                    "Run these after the first, unverified rebase from the install steps, or to move between variants of the same desktop.",
                    "",
                ]
            )

            for entry in normal:
                lines.append(install_block(owner, entry, "latest"))
                lines.append("")

            lines.extend(
                [
                    "Pin this exact build by replacing `latest` with the exact tag from the table above.",
                    "",
                ]
            )


    lines.extend(
        [
            "## Documentation",
            "",
            f"- Main README: {repo_url}",
            f"- Install, first unverified rebase, rollback: {repo_url}/blob/main/docs/install.md",
            f"- Included fixes and how to check them: {repo_url}/blob/main/docs/fixes.md",
            "",
        ]
    )

    lines.extend(
        [
            "## Package pages",
            "",
        ]
    )

    for entry in entries:
        lines.append(f"- {package_url(repo_url, entry['name'])}")

    lines.extend(
        [
            "",
            "## Source build",
            "",
        ]
    )

    if run_url:
        lines.append(f"- Workflow run: {run_url}")
    if commit:
        lines.append(f"- Commit: `{commit}`")
    else:
        commit_tag = unique_package_commit_tag(entries)
        if commit_tag:
            lines.append(f"- Package commit tag: `{commit_tag}`")
    lines.append(f"- Build date: `{date_display}`")

    return "\n".join(lines).rstrip() + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True, help="GitHub/GHCR owner, for example coenraadhuman.")
    parser.add_argument("--repo", default="latest-bazzite-amd-bc-250-patched-images")
    parser.add_argument("--date", help="Release date as YYYY.MM.DD, YYYY-MM-DD, or YYYYMMDD. Defaults to UTC today.")
    parser.add_argument("--commit", help="Commit SHA to show in release notes.")
    parser.add_argument("--run-url", help="Workflow run URL to show in release notes.")
    parser.add_argument("--output", help="Write release notes to this file. Defaults to stdout.")
    parser.add_argument("--list-dates", action="store_true", help="List known publish dates, oldest first, and exit.")
    parser.add_argument("--print-package-commit-tag", action="store_true", help="Print the unique package commit tag for a date and exit.")
    parser.add_argument("--retries", type=int, default=8)
    parser.add_argument("--retry-delay", type=int, default=10)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.list_dates:
        for date_value in list_dates(args.owner, args.retries, args.retry_delay):
            print(date_value)
        return 0

    date_ymd, date_display = normalize_date(args.date)
    entries = collect_entries(args.owner, date_ymd, args.retries, args.retry_delay)
    if not entries:
        raise SystemExit(f"No package tags found for {date_display}.")

    if args.print_package_commit_tag:
        commit_tag = unique_package_commit_tag(entries)
        if commit_tag:
            print(commit_tag)
        return 0

    notes = render_notes(
        owner=args.owner,
        repo=args.repo,
        date_display=date_display,
        entries=entries,
        commit=args.commit,
        run_url=args.run_url,
    )

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(notes, encoding="utf-8")
    else:
        sys.stdout.write(notes)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
