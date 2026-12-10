from __future__ import annotations

from dataclasses import dataclass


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


@dataclass(frozen=True)
class Repository:
    owner: str
    name: str

    @property
    def url(self) -> str:
        return f"https://github.com/{self.owner}/{self.name}"

    def image(self, package: str) -> str:
        return f"ghcr.io/{self.owner}/{package}"

    def image_ref(self, package: str, tag: str) -> str:
        return f"{self.image(package)}:{tag}"

    def package_url(self, package: str) -> str:
        return f"{self.url}/pkgs/container/{package}"

    def doc_url(self, path: str) -> str:
        return f"{self.url}/blob/main/{path}"
