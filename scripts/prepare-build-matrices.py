#!/usr/bin/env python3
"""Plan which images to build: Bazzite updates go to :latest, changes from this repository wait on :testing."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from build_inputs import INPUTS_LABEL, built_from, git, inputs_hash
from ghcr_images import RELEASED_TAG, TESTING_TAG, labels_from_image_json

NORMAL_RECIPES = {
    "deck": ("bazzite-deck-patched.yml", "bazzite-bc250-patched-deck"),
    "deck-gnome": ("bazzite-deck-gnome-patched.yml", "bazzite-bc250-patched-deck-gnome"),
    "gnome": ("bazzite-gnome-patched.yml", "bazzite-bc250-patched-gnome"),
    "kde": ("bazzite-kde-patched.yml", "bazzite-bc250-patched-kde"),
    "dx": ("bazzite-dx-patched.yml", "bazzite-bc250-patched-dx"),
    "dx-gnome": ("bazzite-dx-gnome-patched.yml", "bazzite-bc250-patched-dx-gnome"),
}

BASE_DIGEST_LABEL = "org.opencontainers.image.base.digest"


def read_current_entries(path: Path) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue

        parts = line.split("\t")
        if len(parts) != 4:
            raise SystemExit(f"Invalid current digest line: {raw_line}")

        channel, variant, base_image, digest = parts
        entries.append(
            {
                "channel": channel,
                "variant": variant,
                "base_image": base_image,
                "base_digest": digest,
            }
        )

    return entries


def channel_package_name(base_name: str, channel: str) -> str:
    if channel == "stable":
        return base_name
    return f"{base_name}-{channel}"


def published_labels(owner: str, package: str, tag: str) -> dict[str, str]:
    proc = subprocess.run(
        [
            "docker",
            "buildx",
            "imagetools",
            "inspect",
            f"ghcr.io/{owner}/{package}:{tag}",
            "--format",
            "{{ json .Image }}",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        print(f"{package}:{tag}: no published image to compare with ({proc.stderr.strip()})")
        return {}
    return labels_from_image_json(proc.stdout)


def rebuild_reason(entry: dict[str, str], labels: dict[str, str], inputs: str) -> str:
    if not labels:
        return "no published image"
    if labels.get(BASE_DIGEST_LABEL) != entry["base_digest"]:
        return f"Bazzite base changed from {labels.get(BASE_DIGEST_LABEL)} to {entry['base_digest']}"
    if labels.get(INPUTS_LABEL) != inputs:
        return f"build inputs changed from {labels.get(INPUTS_LABEL)} to {inputs}"
    return ""


@dataclass(frozen=True)
class Head:
    commit: str
    inputs: str
    force: bool


@dataclass(frozen=True)
class Published:
    released: dict[str, str]
    testing: dict[str, str]


def build(commit: str, inputs: str, tag: str, also_tag: str = "") -> dict[str, str]:
    return {"ref": commit, "inputs_hash": inputs, "tag": tag, "also_tag": also_tag}


def release_everything(entry: dict[str, str], released: dict[str, str], head: Head) -> list[dict[str, str]]:
    reason = "forced" if head.force else rebuild_reason(entry, released, head.inputs)
    if not reason:
        return []
    print(f"  :{RELEASED_TAG} and :{TESTING_TAG}: build, {reason}")
    return [build(head.commit, head.inputs, RELEASED_TAG, TESTING_TAG)]


def test_the_change(entry: dict[str, str], testing: dict[str, str], head: Head) -> list[dict[str, str]]:
    reason = "forced" if head.force else rebuild_reason(entry, testing, head.inputs)
    if not reason:
        return []
    print(f"  :{TESTING_TAG}: build, {reason}")
    return [build(head.commit, head.inputs, TESTING_TAG)]


def release_the_bazzite_update(entry: dict[str, str], released: dict[str, str], head: Head) -> list[dict[str, str]]:
    released_inputs = released.get(INPUTS_LABEL, "")
    reason = "forced" if head.force else rebuild_reason(entry, released, released_inputs)
    if not reason:
        return []
    commit = built_from(released)
    if not commit:
        print(f"::warning::Can't find the commit :{RELEASED_TAG} was built from, so it keeps its Bazzite base until the next promotion.")
        return []
    print(f"  :{RELEASED_TAG}: build from {commit[:7]}, {reason}")
    return [build(commit, released_inputs, RELEASED_TAG)]


def plan(entry: dict[str, str], published: Published, head: Head) -> list[dict[str, str]]:
    change_waits_for_a_test = bool(published.released) and published.released.get(INPUTS_LABEL) != head.inputs
    if not change_waits_for_a_test:
        return release_everything(entry, published.released, head)
    return test_the_change(entry, published.testing, head) + release_the_bazzite_update(entry, published.released, head)


def github_output(values: dict[str, str]) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with Path(output_path).open("a", encoding="utf-8") as handle:
            handle.writelines(f"{key}={value}\n" for key, value in values.items())
    else:
        for key, value in values.items():
            print(f"{key}={value}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", required=True, type=Path)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    commit = git("rev-parse", "HEAD").strip()
    head = Head(commit, inputs_hash(commit), args.force)
    print(f"Build inputs at {commit[:7]}: {head.inputs}")

    normal: list[dict[str, str]] = []
    for entry in read_current_entries(args.current):
        recipe, base_package = NORMAL_RECIPES[entry["variant"]]
        package = channel_package_name(base_package, entry["channel"])
        print(f"{package}:")
        published = Published(published_labels(args.owner, package, RELEASED_TAG), published_labels(args.owner, package, TESTING_TAG))
        builds = plan(entry, published, head)
        if not builds:
            print("  up to date")
        normal.extend({**entry, "recipe": recipe, "image_name": package, **one} for one in builds)

    releases = sum(1 for one in normal if one["tag"] == RELEASED_TAG)
    github_output(
        {
            "normal-matrix": json.dumps({"include": normal}, separators=(",", ":")),
            "normal-count": str(len(normal)),
            "release-count": str(releases),
        }
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
