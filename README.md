# Bazzite AMD BC-250 Patched Images

[![Build Bazzite BC-250](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml/badge.svg)](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml)

Signed Bazzite images for AMD BC-250 boards, aimed at working out of the box. This is not a Bazzite fork: each image is the official Bazzite `stable` image with BC-250 fixes layered on top.

What every image adds:

- **GPU frequency scaling** with `cyan-skillfish-governor-smu`, including the MangoHud/radeontop `655%` GPU usage fix. Turn it off with `ujust bc250-governor disable`.
- **Temperature sensors and fan control** through the `nct6687` driver, plus CPU and GPU power, current and VRM temperatures through the `bc250_vrm` driver. Turn the VRM driver off with `ujust bc250-vrm disable`.
- **CPU power management** from the `e-tho/bc250-acpi-fix` ACPI tables: CPU idle states and frequency scaling.
- **Sleep turned off**, because the BC-250 often doesn't wake up from it. Allow it again with `ujust bc250-no-sleep disable`.
- **IOMMU off** with `amd_iommu=off` as a backup for the BIOS setting.
- **CPU mitigations off** with `mitigations=off`, for more CPU performance.
- **VRAM split set to 6 GB** on the first boot, without flashing the BIOS, and set again after a CMOS clear. Change it with `ujust bc250-vram`.
- **Higher VRAM ceiling** with `ttm.pages_limit`, so games no longer crash at about 8 GB of VRAM on a small VRAM split.
- **Hardware watchdog** that reboots the board after 60 seconds if it locks up. Turn it off with `ujust bc250-watchdog disable`.
- **HDMI-CEC** turned on when your DisplayPort adapter passes CEC through, so the TV switches to the BC-250 and its remote controls Steam. Turn it off with `ujust bc250-cec disable`.
- **Game Mode waits for a display** at boot, so turning the TV on after the board no longer leaves a black screen. Turn it off with `ujust bc250-display disable` to stream from a board without a display.
- **Rollback after a bad update**: a GPU health check that makes Bazzite's greenboot go back to the previous image when an update breaks the GPU driver. Turn it off with `ujust bc250-health-check disable`.
- **Kernel arguments applied for you** on the first boot, which reboots once by itself. Turn them off with `ujust bc250-kargs disable`.
- **zswap with a swap file sized to your drive** instead of ZRAM, so swap doesn't compete with the GPU for shared memory and memory pressure doesn't hang the board. Turn it off with `ujust bc250-zswap disable`.

Check them all with `ujust bc250-check`. Details and how to change each fix: [Included fixes](docs/fixes.md).

> [!NOTE]
> None of this would be possible without the work of others. This repository simply bundles it together to make the BC-250 potato friendly 🥔 See [References and credits](docs/references.md).

# Which image should I use?

There is one image for each current AMD/Intel (non-NVIDIA) Bazzite image. Pick the one that matches the Bazzite image you would otherwise install. Only the Bazzite `stable` channel is built.

> [!TIP]
> Haven't installed Bazzite yet? Pick a GNOME image. The [BC-250 guide recommends GNOME](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/#gnome-recommended) as the most tested desktop, fully working with no known issues. KDE works too: its old crashes from the BC-250's faulty RDRAND instruction were fixed in recent Qt releases.

| You want | Bazzite base | Image |
| --- | --- | --- |
| Game Mode (Steam Deck UI), KDE desktop | `bazzite-deck` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest` |
| Game Mode (Steam Deck UI), GNOME desktop | `bazzite-deck-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest` |
| KDE desktop | `bazzite` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-kde:latest` |
| GNOME desktop | `bazzite-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-gnome:latest` |
| KDE desktop + developer tools | `bazzite-dx` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx:latest` |
| GNOME desktop + developer tools | `bazzite-dx-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx-gnome:latest` |

# Install

Install stock Bazzite with the same desktop as your image, then rebase. Replace `deck-gnome` with your variant:

```bash
rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
systemctl reboot
```

The first boot sets the VRAM split, adds the image's kernel arguments and reboots once by itself. After that, switch to signature-verified updates:

```bash
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
systemctl reboot
```

> [!NOTE]
> Full install notes, including preparing the board, coming from manual fixes and rolling back, are in [Install, update and roll back](docs/install.md).

# How is it tested?

Every image is built and checked in CI: the build fails if the CPU ACPI tables are missing from the initramfs, and each published image must pass `bootc container lint`.

On hardware, I currently test the images on one BC-250, my own, which I use for couch gaming. When something goes wrong during a session, I note it and fix it in the next image. Until others share their results, treat every fix as tested on my board only. I hope the community will join in. My aim is for the BC-250 to work out of the box with Bazzite for anyone.

My board's parts, BIOS and software are listed in [My test machine](docs/test-machine.md), along with how to share results from yours.

# Documentation

| Need | Read |
| --- | --- |
| Install, coming from manual fixes, updates, rollback | [docs/install.md](docs/install.md) |
| What each fix does, how to check it, how to change it | [docs/fixes.md](docs/fixes.md) |
| Rebase 404s, Sunshine crashes | [docs/troubleshooting.md](docs/troubleshooting.md) |
| The projects this builds on | [docs/references.md](docs/references.md) |
| Projects and ideas still being evaluated | [docs/to-look-into.md](docs/to-look-into.md) |
| How these images differ from the 62fixolab images | [docs/compared-with-upstream.md](docs/compared-with-upstream.md) |
| The board I test the images on, and how to share results from yours | [docs/test-machine.md](docs/test-machine.md) |
| Share results, report a problem or add a fix | [CONTRIBUTING.md](CONTRIBUTING.md) |

# License

This repository's original files are licensed under the MIT License. See [LICENSE](LICENSE).

Third-party projects keep their upstream licensing and attribution. See [NOTICE](NOTICE).
