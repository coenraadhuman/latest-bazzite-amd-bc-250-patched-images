# Bazzite AMD BC-250 Patched Images

[![Build Bazzite BC-250](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml/badge.svg)](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml)

Signed Bazzite images for AMD BC-250 boards, aimed at working out of the box. This is not a Bazzite fork: each image is the official Bazzite `stable` image with BC-250 fixes layered on top.

What every image adds:

- **GPU frequency scaling** with `cyan-skillfish-governor-smu`, including the MangoHud/radeontop `655%` GPU usage fix.
- **Temperature sensors and fan control** through the `nct6687` driver, plus CPU and GPU power, current and VRM temperatures through the `bc250_vrm` driver.
- **CPU power management** from the `e-tho/bc250-acpi-fix` ACPI tables: CPU idle states and frequency scaling.
- **Sleep turned off**, because the BC-250 often doesn't wake up from it.
- **IOMMU off** with `amd_iommu=off` as a backup for the BIOS setting.
- **CPU mitigations off** with `mitigations=off`, for more CPU performance.
- **Smaller ZRAM**, a quarter of the RAM, so swap doesn't compete with the GPU for shared memory. Optional zswap with a swap file through `ujust bc250-zswap`.

Details, checks and how to change each fix: [Included fixes](docs/fixes.md).

> [!NOTE]
> None of this would be possible without the work of others. This repository simply bundles it together to make the BC-250 potato friendly 🥔 See [References and credits](docs/references.md).

# Which image should I use?

There is one image for each current AMD/Intel (non-NVIDIA) Bazzite image. Pick the one that matches the Bazzite image you would otherwise install. Only the Bazzite `stable` channel is built.

| You want | Bazzite base | Image |
| --- | --- | --- |
| Game Mode (Steam Deck UI), KDE desktop | `bazzite-deck` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest` |
| Game Mode (Steam Deck UI), GNOME desktop | `bazzite-deck-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest` |
| KDE desktop | `bazzite` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-kde:latest` |
| GNOME desktop | `bazzite-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-gnome:latest` |
| KDE desktop + developer tools | `bazzite-dx` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx:latest` |
| GNOME desktop + developer tools | `bazzite-dx-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx-gnome:latest` |

# Install

Install stock Bazzite with the same desktop as your image, then rebase. Replace `deck` with your variant:

```bash
rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
systemctl reboot
```

After the reboot, switch to signature-verified updates:

```bash
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
systemctl reboot
```

> [!NOTE]
> Full install notes, including preparing the board, the kernel arguments, coming from manual fixes and rolling back, are in [Install, update and roll back](docs/install.md).

# Documentation

| Need | Read |
| --- | --- |
| Install, coming from manual fixes, updates, rollback | [docs/install.md](docs/install.md) |
| What each fix does, how to check it, how to change it | [docs/fixes.md](docs/fixes.md) |
| Rebase 404s, Sunshine crashes | [docs/troubleshooting.md](docs/troubleshooting.md) |
| The projects this builds on | [docs/references.md](docs/references.md) |
| Projects and ideas still being evaluated | [docs/to-look-into.md](docs/to-look-into.md) |

# Compared with the 62fixolab images

This repository is forked from [62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images), which continues [vietsman](https://github.com/vietsman)'s BC-250 images.

| Area | 62fixolab images | This repo |
| --- | --- | --- |
| Bazzite channels | `stable`, `testing`, `unstable` | `stable` only |
| Variants | Deck, GNOME, KDE | Deck, Deck GNOME, KDE, GNOME, DX, DX GNOME |
| GPU governor | `cyan-skillfish-governor-smu` | `cyan-skillfish-governor-smu` |
| Experimental 40CU images | Yes | No |
| Sensors and fan control | Manual setup, read-only `nct6683` | `nct6687` loaded by the image |
| VRM power sensors | Not included | `bc250_vrm` driver, can be turned off with `ujust bc250-vrm disable` |
| CPU ACPI fix | Not included | Built into the initramfs |
| Sleep | Bazzite default (enabled) | Turned off |
| IOMMU kernel argument | Not set | `amd_iommu=off` as a backup |
| CPU mitigations | On | Off (`mitigations=off`) |
| ZRAM | Bazzite default (half the RAM) | A quarter of the RAM, optional zswap with `ujust bc250-zswap` |
| Governor COPR repo in the image | Left enabled | Removed after install |
| Signing key | 62fixolab | This repo's [`cosign.pub`](cosign.pub) |

# License

This repository's original files are licensed under the MIT License. See [LICENSE](LICENSE).

Third-party projects keep their upstream licensing and attribution. See [NOTICE](NOTICE).
