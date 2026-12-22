# Bazzite AMD BC-250 Patched Images

[![Build Bazzite BC-250](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml/badge.svg)](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml)

Signed Bazzite images for AMD BC-250 boards, aimed at working out of the box. Not a fork: each image is official Bazzite `stable` with BC-250 fixes on top.

> [!IMPORTANT]
> The end goal: a BC-250 that works out of the box on Bazzite, the way a Steam Deck works on SteamOS. Every fix here is still being tested. Once a fix is mature and stable, it goes back upstream to the project it belongs to, such as Bazzite, the GPU governor or the kernel. Until a fix is released there, the images build from this project's own forks.

What every image adds:

| Fix | What it does | Turn off |
| --- | --- | --- |
| GPU frequency scaling | `cyan-skillfish-governor-smu`, built from this project's fork, incl. the MangoHud/radeontop `655%` GPU usage fix | `ujust bc250-governor disable` |
| Game Mode GPU clock controls | Deck images: Manual GPU Clock in the Quick Access Menu works, from 1000 to 2000 MHz, run by the GPU governor | `ujust bc250-game-mode-gpu disable` |
| Sensors and fan control | `nct6687` for temperatures and fans, `bc250_vrm` for CPU/GPU power, current and VRM temperatures | `ujust bc250-vrm disable` (VRM driver) |
| Fan curve | Curve on the board's fan header, following the hotter of the CPU and GPU, full speed at 85 °C. Stands aside for CoolerControl. Deck images: Game Mode's fan control toggle works | `ujust bc250-fan disable` |
| CPU power management | `e-tho/bc250-acpi-fix` tables: CPU idle states and frequency scaling | No switch |
| No sleep | Only the power button wakes the BC-250 from it | `ujust bc250-no-sleep disable` |
| IOMMU off | `amd_iommu=off`, backup for the BIOS setting | Kernel argument, see below |
| CPU mitigations off | `mitigations=off`, more CPU performance | Kernel argument, see below |
| 6 GB VRAM split | Set on first boot without flashing the BIOS, and again after a CMOS clear | `ujust bc250-vram` to change |
| Higher VRAM ceiling | `ttm.pages_limit`, so games don't crash at about 8 GB VRAM on a small split | Kernel argument, see below |
| Hardware watchdog | Reboots after 60 s if the board locks up | `ujust bc250-watchdog disable` |
| HDMI-CEC | If your DisplayPort adapter passes CEC, the TV switches to the BC-250 and its remote controls Steam | `ujust bc250-cec disable` |
| Real readings in the performance overlay | Patched MangoHud shows the BC-250's real watts and temperatures, hides the readings it can't get right, and adds the fan speed | No switch |
| Game Mode waits for a display | No black screen when the TV is turned on after the board | `ujust bc250-display disable` (to stream without a display) |
| Rollback after a bad update | GPU health check: greenboot goes back to the previous image if an update breaks the GPU driver | `ujust bc250-health-check disable` |
| Kernel arguments | `amd_iommu=off`, `mitigations=off` and `ttm.pages_limit`, applied on first boot, which reboots once by itself | `ujust bc250-kargs disable` (all), or [remove one](docs/fixes.md#kernel-arguments-applied-on-first-boot) |
| zswap with a swap file | Sized to your drive, replaces ZRAM, so swap doesn't compete with the GPU for shared memory and memory pressure doesn't hang the board | `ujust bc250-zswap disable` |

Check them all with `ujust bc250-check`. Details and how to change each: [included fixes](docs/fixes.md).

> [!NOTE]
> This bundles the work of others to make the BC-250 potato friendly 🥔. See [references and credits](docs/references.md).

# Which image?

One image per current AMD/Intel (non-NVIDIA) Bazzite image, `stable` channel only. Pick the one matching the Bazzite you'd otherwise install.

> [!TIP]
> New to Bazzite? Pick GNOME: the [BC-250 guide recommends it](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/#gnome-recommended) as the most tested, fully working with no known issues. KDE works too; its crashes from the BC-250's faulty RDRAND instruction are fixed in recent Qt.

| You want | Bazzite base | Image |
| --- | --- | --- |
| Game Mode, KDE desktop | `bazzite-deck` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest` |
| Game Mode, GNOME desktop | `bazzite-deck-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest` |
| KDE desktop | `bazzite` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-kde:latest` |
| GNOME desktop | `bazzite-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-gnome:latest` |
| KDE + developer tools | `bazzite-dx` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx:latest` |
| GNOME + developer tools | `bazzite-dx-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx-gnome:latest` |

Game Mode is the Steam Deck UI.

# Install

Install stock Bazzite with the same desktop, then rebase (replace `deck-gnome` with your variant):

```bash
rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
systemctl reboot
```

The first boot sets the VRAM split and kernel arguments, then reboots once by itself. Then switch to signed updates:

```bash
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
systemctl reboot
```

Preparing the board, coming from manual fixes and rolling back: [install, update and roll back](docs/install.md).

# Testing

- **CI:** every image is built and checked. The build fails if the CPU ACPI tables are missing from the initramfs, and each image must pass `bootc container lint`.
- **Hardware:** tested on one board, mine, used for couch gaming. Problems I hit get fixed in the next image. Until others share results, treat every fix as tested on my board only.

The aim is a BC-250 that works out of the box with Bazzite for anyone, so please join in. My board's parts, BIOS and software, and how to share yours: [my test machine](docs/test-machine.md).

# Documentation

| Need | Read |
| --- | --- |
| Install, coming from manual fixes, updates, rollback | [docs/install.md](docs/install.md) |
| What each fix does, how to check and change it | [docs/fixes.md](docs/fixes.md) |
| Rebase 404s, Sunshine crashes | [docs/troubleshooting.md](docs/troubleshooting.md) |
| BIOS versions, P3.00 or P5.00, why no custom BIOS | [docs/bios.md](docs/bios.md) |
| Projects this builds on | [docs/references.md](docs/references.md) |
| Projects and ideas being evaluated | [docs/to-look-into.md](docs/to-look-into.md) |
| What I'm working on now | [docs/current-work.md](docs/current-work.md) |
| Differences from the 62fixolab images | [docs/compared-with-upstream.md](docs/compared-with-upstream.md) |
| My test board, and sharing results from yours | [docs/test-machine.md](docs/test-machine.md) |
| Share results, report a problem or add a fix | [CONTRIBUTING.md](CONTRIBUTING.md) |

# License

Original files: MIT, see [LICENSE](LICENSE). Third-party projects keep their own licensing and attribution, see [NOTICE](NOTICE).
