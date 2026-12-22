#!/usr/bin/env python3
"""Move :latest to the images on :testing, once they have been tested on a BC-250."""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from ghcr_images import RELEASED_TAG, TESTING_TAG, Registry
from release_changes import git


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True, help="GHCR owner, for example coenraadhuman.")
    parser.add_argument("--publish", action="store_true", help="Move the tags. Omit for a dry run.")
    return parser.parse_args()


def released_digest(registry: Registry, package: str) -> str:
    try:
        return registry.digest(f"{registry.image(package)}:{RELEASED_TAG}")
    except RuntimeError:
        return ""


def newest_commit(commits: set[str]) -> str:
    known = [commit for commit in commits if commit]
    if not known:
        return git("rev-parse", "HEAD").strip()
    return max(known, key=lambda commit: int(git("rev-list", "--count", commit)))


def github_output(key: str, value: str) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with Path(output_path).open("a", encoding="utf-8") as handle:
            handle.write(f"{key}={value}\n")
    print(f"{key}={value}")


def main() -> int:
    args = parse_args()
    registry = Registry(owner=args.owner.lower())
    entries = registry.entries(TESTING_TAG)

    promoted = 0
    for entry in entries:
        if released_digest(registry, entry["name"]) == entry["digest"]:
            print(f"{entry['name']}: :{RELEASED_TAG} is already the tested image")
            continue
        promoted += 1
        if args.publish:
            registry.tag(entry, RELEASED_TAG)
        else:
            print(f"{entry['name']}: would move :{RELEASED_TAG} to {entry['digest']} (Bazzite {entry['base_version']})")

    github_output("promoted", str(promoted))
    github_output("build-commit", newest_commit({entry["build_commit"] for entry in entries}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
