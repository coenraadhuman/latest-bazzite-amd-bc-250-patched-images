# Bazzite AMD BC-250 Patched Images

[![Build Bazzite BC-250](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml/badge.svg)](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/actions/workflows/build.yml)

Signed Bazzite images for AMD BC-250 boards. They are aimed at working out of the box. This is not a Bazzite fork: each image is the current official Bazzite `stable` image with BC-250-specific setup layered on top.

> [!NOTE]
> Based on [62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images), which in turn continues [vietsman](https://github.com/vietsman)'s BC-250 images. BC-250 fixes are being evaluated one by one against the [AMD BC-250 Bazzite guide](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/).

What every image adds on top of Bazzite `stable`:

- `cyan-skillfish-governor-smu` for GPU frequency scaling.
- The MangoHud/radeontop `655%` GPU usage fix.
- Cosign-signed images for `ostree-image-signed` rebases.

## Table of Contents

- [Which image should I use?](#which-image-should-i-use)
- [Install](#install)
- [After install](#after-install)
- [Experimental 40CU images](#experimental-40cu-images)
- [Common fixes](#common-fixes)
- [Updates and rollback](#updates-and-rollback)
- [Comparisons](#comparisons)
- [References](#references)
- [License](#license)

# Which image should I use?

There is one image for each current AMD/Intel (non-NVIDIA) Bazzite image. Pick the one that matches the Bazzite image you would otherwise install.

| You want | Bazzite base | Image |
| --- | --- | --- |
| Game Mode (Steam Deck UI), KDE desktop | `bazzite-deck` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest` |
| Game Mode (Steam Deck UI), GNOME desktop | `bazzite-deck-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest` |
| KDE desktop | `bazzite` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-kde:latest` |
| GNOME desktop | `bazzite-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-gnome:latest` |
| KDE desktop + developer tools | `bazzite-dx` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx:latest` |
| GNOME desktop + developer tools | `bazzite-dx-gnome` | `ghcr.io/coenraadhuman/bazzite-bc250-patched-dx-gnome:latest` |

Only the Bazzite `stable` channel is built for now.

> [!WARNING]
> Bazzite documents that rebasing between desktop environments (KDE <-> GNOME) can cause issues and is unsupported. Stay on the desktop you already have.

# Install

> [!IMPORTANT]
> This assumes your BC-250 already works on stock Bazzite. Recommended baseline: modified BIOS, 512 MB dynamic VRAM, IOMMU disabled, enough cooling, and a PSU with enough 12 V headroom.

If you used the old vietsman patched kernel COPR before, disable it first:

```bash
sudo mkdir -p /etc/yum.repos.d.disabled
sudo mv /etc/yum.repos.d/*vietsman*patched-kernel-bc250*.repo /etc/yum.repos.d.disabled/ 2>/dev/null || true
```

The first rebase is unverified, because your system does not have this repository's signing key yet. The image installs the key and signing policy. After a reboot, switch to the signed reference:

```bash
# 1. First rebase (replace deck with your variant from the table above)
rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
systemctl reboot

# 2. Then switch to signature-verified updates
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
systemctl reboot
```

You can check a signature yourself with the [`cosign.pub`](cosign.pub) in this repository:

```bash
cosign verify --key cosign.pub ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
```

# After install

Check that you are on the expected image:

```bash
rpm-ostree status
```

Check the governor:

```bash
systemctl status cyan-skillfish-governor-smu --no-pager
```

Check the GPU frequency table:

```bash
for f in /sys/class/drm/card*/device/pp_dpm_sclk; do echo "$f"; cat "$f"; done
```

> [!TIP]
> The BC-250 GPU can appear as `card0` or `card1`. Checking both avoids a lot of confusion.

MangoHud/radeontop should now show normal GPU usage instead of `655%`.

# Experimental 40CU images

This is the short version. The full testing guide is here: [docs/40cu.md](docs/40cu.md).

> [!NOTE]
> The `-40cu` images are **not built automatically** in this fork for now. The recipes are kept, and a maintainer can build them on demand with the `with_40cu` option of the build workflow. If you need them today, use the [upstream 62fixolab images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images).

The recipes produce separate experimental `-40cu` images for Deck, GNOME and KDE:

| Variant | Image |
| --- | --- |
| Deck 40CU | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-40cu:latest` |
| GNOME 40CU | `ghcr.io/coenraadhuman/bazzite-bc250-patched-gnome-40cu:latest` |
| KDE 40CU | `ghcr.io/coenraadhuman/bazzite-bc250-patched-kde-40cu:latest` |

These images include runtime tooling from the original [`duggasco/bc250-40cu-unlock`](https://github.com/duggasco/bc250-40cu-unlock) research and [`WinnieLV/bc250-cu-live-manager`](https://github.com/WinnieLV/bc250-cu-live-manager).

> [!CAUTION]
> 32CU/40CU is silicon lottery. The tooling can work perfectly and your specific board can still be unstable with extra CUs enabled. If games fail at 32CU/40CU but work again at 24CU, use 24CU.

Quick test flow:

```bash
ujust bc250-cu-status
ujust bc250-cu-dry-run-40
ujust bc250-cu-sweet-spot
ujust bc250-cu-enable-40
ujust bc250-cu-status
```

Rollback to factory 24CU:

```bash
ujust bc250-cu-disable-boot
ujust bc250-cu-restore-24
```

> [!WARNING]
> Do not run `ujust bc250-cu-save-boot` until you have tested games or benchmarks and confirmed that your board is stable.

Open [docs/40cu.md](docs/40cu.md) for the full test order, iterative WGP testing, a real 36CU example, status interpretation, boot persistence, and recovery commands.

# Common fixes

## Old COPR causes 404 during rebase

Disable the old patched-kernel repo:

```bash
sudo mkdir -p /etc/yum.repos.d.disabled
sudo mv /etc/yum.repos.d/*vietsman*patched-kernel-bc250*.repo /etc/yum.repos.d.disabled/ 2>/dev/null || true
```

## Deck UI micro-stutter

If the Handheld Daemon restarts repeatedly on Deck UI:

```bash
sudo systemctl disable --now hhd
sudo systemctl mask hhd
```

## Sunshine crashes

First reinstall the Bazzite integration:

```bash
ujust setup-sunshine
```

If Sunshine crashes with `status=139`/SIGSEGV, test software encoding:

```bash
systemctl --user stop homebrew.sunshine.service
mkdir -p ~/.config/sunshine
sed -i '/^encoder *=/d;/^capture *=/d' ~/.config/sunshine/sunshine.conf 2>/dev/null || true
printf '\nencoder = software\ncapture = kms\n' >> ~/.config/sunshine/sunshine.conf
systemctl --user restart homebrew.sunshine.service
journalctl --user -u homebrew.sunshine.service -b -f
```

Then open `https://localhost:47990` or `https://<host-ip>:47990`.

## Temperature sensors

For read-only monitoring:

```bash
echo 'nct6683' | sudo tee /etc/modules-load.d/nct6683.conf
echo 'options nct6683 force=true' | sudo tee /etc/modprobe.d/sensors.conf
systemctl reboot
```

# Updates and rollback

A new Bazzite stable release triggers a build (checked every 10 minutes). A daily check against the official Bazzite `stable` base digests also triggers one. Only images whose Bazzite base changed are rebuilt.

> [!NOTE]
> Commits to this repository do not rebuild packages by themselves when the Bazzite channel digests are unchanged. A manual workflow run can still force a rebuild if needed.

Update normally:

```bash
ujust update
```

Rollback if something breaks:

```bash
rpm-ostree rollback
systemctl reboot
```

# Comparisons

## Compared with vietsman's Bazzite images

This repository continues the idea from:

- [`vietsman/bazzite-deck-patched`](https://github.com/vietsman/bazzite-deck-patched)
- [`vietsman/bazzite-gnome-patched`](https://github.com/vietsman/bazzite-gnome-patched)
- [`vietsman/bazzite-kde-patched`](https://github.com/vietsman/bazzite-kde-patched)

| Area | Original vietsman images | This repo |
| --- | --- | --- |
| Bazzite base | Older Fedora/Bazzite 42 base | Current Bazzite `stable` |
| Repositories | Three separate repos | One repo for every AMD/Intel Bazzite variant |
| Governor | `oberon-governor` | `cyan-skillfish-governor-smu` |
| Old patched kernel COPR | Required | Removed |
| GPU usage `655%` bug | Not fixed | Fixed |
| Rebuilds | Weekly | Only changed Bazzite channel/variant packages rebuild |
| Signing | vietsman signed images | This repo's signed images |
| Experimental 40CU | Not included | Separate `-40cu` images |

## Compared with duggasco's 40CU unlock research

This repository also packages tooling and documentation from [`duggasco/bc250-40cu-unlock`](https://github.com/duggasco/bc250-40cu-unlock). The original research remains the source of the 40CU register work.

| Area | `duggasco/bc250-40cu-unlock` | This repo |
| --- | --- | --- |
| Purpose | Research, whitepaper, patches, and scripts for BC-250 40CU unlock | Ready-to-rebase Bazzite images that include optional runtime 40CU tooling |
| Operating system | General Linux/Fedora-oriented tooling and documentation | Bazzite Deck, GNOME, and KDE images |
| Install flow | User reads docs and runs/builds the unlock tooling manually | User rebases to a `-40cu` image and uses short `ujust` commands |
| Kernel/module approach | Documents patched `amdgpu` and lower-level enable paths | Does not ship an always-on patched `amdgpu`; uses runtime WGP dispatch tooling |
| Runtime manager | External/community tooling | `bc250-cu-live-manager` included in the image |
| Governor profile | Documents the 1500 MHz / 900 mV 40CU sweet spot | Adds `ujust bc250-cu-sweet-spot` helper |
| Persistence | Documented as part of the unlock workflow | `ujust bc250-cu-save-boot` saves and replays the selected WGP table |
| Recovery | User follows upstream recovery steps | README and [docs/40cu.md](docs/40cu.md) include 24CU rollback commands |
| Stability guarantee | Warns that some boards can have faulty CUs | Same warning; 32CU/40CU is treated as silicon lottery |
| Credit | Original 40CU research source | Credits and vendors upstream research/tooling; does not claim it as original |

# References

- [Bazzite updates, rollbacks, and rebasing](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/)
- [Bazzite rebase guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/rebase_guide/)
- [Bazzite ujust commands](https://docs.bazzite.gg/Installing_and_Managing_Software/ujust/)
- [Bazzite Sunshine documentation](https://docs.bazzite.gg/Advanced/sunshine/)
- [`filippor/cyan-skillfish-governor`](https://github.com/filippor/cyan-skillfish-governor)
- [`duggasco/bc250-40cu-unlock`](https://github.com/duggasco/bc250-40cu-unlock)
- [`WinnieLV/bc250-cu-live-manager`](https://github.com/WinnieLV/bc250-cu-live-manager)
- [`elektricM/amd-bc250-docs`](https://github.com/elektricM/amd-bc250-docs)

# License

This repository's original files are licensed under the MIT License. See [LICENSE](LICENSE).

Third-party projects and vendored 40CU tooling keep their upstream licensing and attribution. See [NOTICE](NOTICE).
