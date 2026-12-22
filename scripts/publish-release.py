#!/usr/bin/env python3
"""Publish the GitHub release for the images on :latest, versioned like Bazzite, or update it if it exists."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from bc250_packages import FAMILY_ORDER, Repository
from ghcr_images import RELEASED_TAG, Registry, version_key
from build_inputs import git, newest_commit
from release_changes import commits_since, previous_release
from release_notes import Release, render_notes

ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True, help="GitHub and GHCR owner, for example coenraadhuman.")
    parser.add_argument("--repo", default="latest-bazzite-amd-bc-250-patched-images")
    parser.add_argument("--target", help="Commit the release tag points at. Defaults to the newest commit the released images were built from.")
    parser.add_argument("--run-url", help="Workflow run URL to show in the release notes.")
    parser.add_argument("--output", type=Path, help="Where to write the notes. Defaults to release-preview/<version>.md.")
    parser.add_argument("--publish", action="store_true", help="Tag the images and publish the release. Omit for a dry run.")
    return parser.parse_args()


def gh(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", *args], text=True, capture_output=True, check=check)


def release_exists(version: str) -> bool:
    return gh("release", "view", version, check=False).returncode == 0


def publish(repository: Repository, release: Release, notes: Path) -> None:
    common = ["--title", release.title, "--notes-file", str(notes), "--latest"]
    if release_exists(release.version):
        ref = f"repos/{repository.owner}/{repository.name}/git/refs/tags/{release.version}"
        gh("api", "--method", "PATCH", ref, "-f", f"sha={release.target}", "-F", "force=true")
        gh("release", "edit", release.version, *common)
        print(f"Updated GitHub release {release.version}, its tag now at {release.target}")
    else:
        gh("release", "create", release.version, "--target", release.target, *common)
        print(f"Published GitHub release {release.version}")


def main() -> int:
    args = parse_args()
    repository = Repository(owner=args.owner, name=args.repo)
    registry = Registry(owner=args.owner.lower())

    entries = sorted(registry.entries(RELEASED_TAG), key=lambda entry: FAMILY_ORDER.index(entry["family"]))
    version = max((entry["base_version"] for entry in entries), key=version_key)
    previous = previous_release(version)
    target = args.target or newest_commit({entry["build_commit"] for entry in entries})
    release = Release(version, previous, git("rev-parse", target).strip(), args.run_url)

    output = args.output or ROOT / "release-preview" / f"{version}.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_notes(repository, release, entries, commits_since(previous, release.target)), encoding="utf-8")
    print(f"Release notes for {release.title} written to {output}")

    if args.publish:
        for entry in entries:
            registry.tag(entry, entry["base_version"])
        publish(repository, release, output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
