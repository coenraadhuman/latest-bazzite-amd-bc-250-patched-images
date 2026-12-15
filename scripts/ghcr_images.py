from __future__ import annotations

import json
import re
import subprocess
import time
from dataclasses import dataclass

from bc250_packages import PACKAGES

PLATFORM = "linux/amd64"
VERSION_LABEL = "org.opencontainers.image.version"
BAZZITE_VERSION = re.compile(r"\d+\.\d{8}(\.\d+)?")


def labels_from_image_json(text: str) -> dict[str, str]:
    image = json.loads(text) if text.strip() else {}
    if not isinstance(image, dict):
        return {}
    if "config" not in image:
        image = image.get(PLATFORM) or {}
    return (image.get("config") or {}).get("Labels") or {}


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def digest_from_inspect(output: str) -> str:
    for line in output.splitlines():
        if line.startswith("Digest:"):
            return line.split()[1]
    raise RuntimeError(f"No digest in:\n{output}")


@dataclass(frozen=True)
class Registry:
    owner: str
    retries: int = 8
    retry_delay: int = 10

    def image(self, package: str) -> str:
        return f"ghcr.io/{self.owner}/{package}"

    def imagetools(self, *args: str) -> str:
        command = ["docker", "buildx", "imagetools", *args]
        last_error = ""
        for attempt in range(1, self.retries + 1):
            proc = subprocess.run(command, text=True, capture_output=True, check=False)
            if proc.returncode == 0:
                return proc.stdout
            last_error = proc.stderr.strip() or proc.stdout.strip()
            if attempt < self.retries:
                time.sleep(self.retry_delay)
        raise RuntimeError(f"Command failed after {self.retries} attempts: {' '.join(command)}\n{last_error}")

    def digest(self, ref: str) -> str:
        return digest_from_inspect(self.imagetools("inspect", ref))

    def bazzite_version(self, ref: str) -> str:
        labels = labels_from_image_json(self.imagetools("inspect", ref, "--format", "{{ json .Image }}"))
        version = labels.get(VERSION_LABEL, "")
        if not BAZZITE_VERSION.fullmatch(version):
            raise RuntimeError(f"{ref} has no Bazzite version label: {version!r}")
        return version

    def latest_entries(self) -> list[dict]:
        entries: list[dict] = []
        for package in PACKAGES:
            image = self.image(package["name"])
            digest = self.digest(f"{image}:latest")
            entries.append({**package, "digest": digest, "base_version": self.bazzite_version(f"{image}@{digest}")})
        return entries

    def tag_version(self, entry: dict) -> None:
        image = self.image(entry["name"])
        target = f"{image}:{entry['base_version']}"
        self.imagetools("create", "--tag", target, f"{image}@{entry['digest']}")
        if self.digest(target) != entry["digest"]:
            raise RuntimeError(f"{target} doesn't point at {entry['digest']}, so its signature wouldn't match")
        print(f"Tagged {target}")
