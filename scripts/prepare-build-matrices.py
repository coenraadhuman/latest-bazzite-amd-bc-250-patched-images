#!/usr/bin/env python3
"""Plan which images to build by comparing Bazzite's digests and our inputs with the published images."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

NORMAL_RECIPES = {
    "deck": ("bazzite-deck-patched.yml", "bazzite-bc250-patched-deck"),
    "deck-gnome": ("bazzite-deck-gnome-patched.yml", "bazzite-bc250-patched-deck-gnome"),
    "gnome": ("bazzite-gnome-patched.yml", "bazzite-bc250-patched-gnome"),
    "kde": ("bazzite-kde-patched.yml", "bazzite-bc250-patched-kde"),
    "dx": ("bazzite-dx-patched.yml", "bazzite-bc250-patched-dx"),
    "dx-gnome": ("bazzite-dx-gnome-patched.yml", "bazzite-bc250-patched-dx-gnome"),
}

BASE_DIGEST_LABEL = "org.opencontainers.image.base.digest"
INPUTS_LABEL = "bc250.build-inputs"
PLATFORM = "linux/amd64"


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


def labels_from_image_json(text: str) -> dict[str, str]:
    image = json.loads(text) if text.strip() else {}
    if not isinstance(image, dict):
        return {}
    if "config" not in image:
        image = image.get(PLATFORM) or {}
    return (image.get("config") or {}).get("Labels") or {}


def published_labels(owner: str, package: str) -> dict[str, str]:
    proc = subprocess.run(
        [
            "docker",
            "buildx",
            "imagetools",
            "inspect",
            f"ghcr.io/{owner}/{package}:latest",
            "--format",
            "{{ json .Image }}",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        print(f"{package}: no published image to compare with ({proc.stderr.strip()})")
        return {}
    return labels_from_image_json(proc.stdout)


def rebuild_reason(entry: dict[str, str], labels: dict[str, str], inputs_hash: str) -> str:
    if not labels:
        return "no published image"
    if labels.get(BASE_DIGEST_LABEL) != entry["base_digest"]:
        return f"Bazzite base changed from {labels.get(BASE_DIGEST_LABEL)} to {entry['base_digest']}"
    if labels.get(INPUTS_LABEL) != inputs_hash:
        return f"build inputs changed from {labels.get(INPUTS_LABEL)} to {inputs_hash}"
    return ""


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
    parser.add_argument("--inputs-hash", required=True)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    normal: list[dict[str, str]] = []

    for entry in read_current_entries(args.current):
        recipe, base_package = NORMAL_RECIPES[entry["variant"]]
        package = channel_package_name(base_package, entry["channel"])
        reason = "forced" if args.force else rebuild_reason(entry, published_labels(args.owner, package), args.inputs_hash)
        if not reason:
            print(f"{package}: up to date")
            continue

        print(f"{package}: build, {reason}")
        normal.append({**entry, "recipe": recipe, "image_name": package, "inputs_hash": args.inputs_hash})

    github_output(
        {
            "normal-matrix": json.dumps({"include": normal}, separators=(",", ":")),
            "normal-count": str(len(normal)),
            "should-build": "true" if normal else "false",
        }
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
