from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass

from bc250_packages import PACKAGES

COMMIT_TAG = re.compile(r"(?!\d{8}-\d+$)[0-9a-f]{7,40}-\d+")
DATE_TAG = re.compile(r"^(\d{4})(\d{2})(\d{2})(?:-\d+)?$")
BAZZITE_VERSION = re.compile(r"\d+\.\d{8}(\.\d+)?")
VERSION_LABEL = '{{ index .Image.Config.Labels "org.opencontainers.image.version" }}'


def is_not_found(message: str) -> bool:
    return "HTTP 404" in message or "Not Found" in message


def version_tags(version: dict) -> list[str]:
    metadata = version.get("metadata") or {}
    container = metadata.get("container") or {}
    return [str(tag) for tag in container.get("tags") or []]


def version_digest(version: dict) -> str:
    digest = str(version.get("name", ""))
    return digest if digest.startswith("sha256:") else f"sha256:{digest}"


def unique_package_commit_tag(entries: list[dict]) -> str:
    commit_tags = sorted({entry["commit_tag"].split("-", 1)[0] for entry in entries if entry.get("commit_tag")})
    return commit_tags[0] if len(commit_tags) == 1 else ""


@dataclass(frozen=True)
class Registry:
    owner: str
    retries: int
    retry_delay: int

    def run_json(self, command: list[str]) -> object:
        last_error = ""
        for attempt in range(1, self.retries + 1):
            proc = subprocess.run(command, text=True, capture_output=True, check=False)
            if proc.returncode == 0:
                return json.loads(proc.stdout)
            last_error = proc.stderr.strip() or proc.stdout.strip()
            if is_not_found(last_error):
                raise FileNotFoundError(last_error)
            if attempt < self.retries:
                time.sleep(self.retry_delay)
        raise RuntimeError(f"Command failed after {self.retries} attempts: {' '.join(command)}\n{last_error}")

    def package_versions(self, package: str) -> list[dict]:
        errors: list[str] = []
        for scope in ("users", "orgs"):
            path = f"/{scope}/{self.owner}/packages/container/{package}/versions?per_page=100"
            try:
                data = self.run_json(["gh", "api", path])
            except (FileNotFoundError, RuntimeError) as exc:
                errors.append(str(exc))
                continue
            if isinstance(data, list):
                return data
        if any(is_not_found(error) for error in errors):
            return []
        raise RuntimeError("\n".join(errors))

    def bazzite_version(self, package: str, digest: str, os_version: str) -> str:
        image = f"ghcr.io/{self.owner}/{package}@{digest}"
        proc = subprocess.run(
            ["docker", "buildx", "imagetools", "inspect", image, "--format", VERSION_LABEL],
            text=True,
            capture_output=True,
            check=False,
        )
        version = proc.stdout.strip()
        if proc.returncode == 0 and BAZZITE_VERSION.fullmatch(version):
            return version
        print(f"Could not read the Bazzite version of {image}: {proc.stderr.strip() or version}", file=sys.stderr)
        return f"Fedora {os_version}"

    def entry_for(self, package: dict, version: dict, exact_tag: str) -> dict:
        tags = version_tags(version)
        os_version = exact_tag.rsplit("-", 1)[-1]
        commit_tags = sorted(tag for tag in tags if COMMIT_TAG.fullmatch(tag))
        digest = version_digest(version)
        return {
            **package,
            "exact_tag": exact_tag,
            "os_version": os_version,
            "base_version": self.bazzite_version(package["name"], digest, os_version),
            "digest": digest,
            "created_at": version.get("created_at", ""),
            "commit_tag": commit_tags[-1] if commit_tags else "",
        }

    def collect_entries(self, date_ymd: str) -> list[dict]:
        entries: list[dict] = []
        exact_tag_re = re.compile(rf"^{re.escape(date_ymd)}-(\d+)$")
        for package in PACKAGES:
            for version in self.package_versions(package["name"]):
                exact_tags = sorted(tag for tag in version_tags(version) if exact_tag_re.fullmatch(tag))
                if exact_tags:
                    entries.append(self.entry_for(package, version, exact_tags[-1]))
                    break
        return entries

    def list_dates(self) -> list[str]:
        dates: set[str] = set()
        for package in PACKAGES:
            for version in self.package_versions(package["name"]):
                for tag in version_tags(version):
                    match = DATE_TAG.fullmatch(tag)
                    if match:
                        dates.add(".".join(match.groups()))
        return sorted(dates)
