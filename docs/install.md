# Install, update and roll back

## Before you start

This assumes your BC-250 already works on stock Bazzite. Recommended baseline:

- Modified BIOS, with VRAM set to 512 MB dynamic.
- IOMMU disabled.
- Enough cooling, and a PSU with enough 12 V headroom.

See the [AMD BC-250 Bazzite guide](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/) for the BIOS and hardware side.

> [!WARNING]
> Bazzite documents that rebasing between desktop environments (KDE <-> GNOME) can cause issues and is unsupported. Pick the image that matches the desktop you already have. The image table is in the [README](../README.md#which-image-should-i-use).

## Rebase to an image

The examples use the Deck image. Replace `deck` with your variant.

The first rebase is unverified, because your system does not have this repository's signing key yet. The image installs the key and the signing policy:

```bash
rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
systemctl reboot
```

After the reboot, switch to signature-verified updates:

```bash
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
systemctl reboot
```

If the rebase fails with a 404, see [Old COPR causes 404 during rebase](troubleshooting.md#old-copr-causes-404-during-rebase).

## Verify a signature yourself

Use the [`cosign.pub`](../cosign.pub) in this repository:

```bash
cosign verify --key cosign.pub ghcr.io/coenraadhuman/bazzite-bc250-patched-deck:latest
```

## Coming from manual fixes

If you applied BC-250 fixes by hand on stock Bazzite, remove them. The image now does the same work, and duplicates conflict.

Old sensor setup. Loading `nct6683` and `nct6687` together conflicts:

```bash
sudo rm -f /etc/modules-load.d/nct6683.conf /etc/modules-load.d/99-sensors.conf /etc/modprobe.d/sensors.conf
```

Old ACPI fix. The same tables loaded twice fail to load:

```bash
sudo sed -i '/GRUB_EARLY_INITRD_LINUX_CUSTOM/d' /etc/default/grub
sudo rm -f /boot/acpi_override.cpio /boot/SSDT_ACPI.cpio
ujust regenerate-grub
```

> [!IMPORTANT]
> Some modded BIOSes inject their own ACPI fixes. If yours has an option for that, turn it off so the image's tables are the only ones loaded.

Layered governor. The image already includes the governor. If `rpm-ostree status` lists `cyan-skillfish-governor-smu` or `oberon-governor` under `LayeredPackages`, remove it with `rpm-ostree uninstall`.

After cleaning up, run the checks in [Included fixes](fixes.md). In particular, check that the `amd_iommu=off` kernel argument is active: a first install with `rpm-ostree rebase` doesn't apply it. See [IOMMU turned off](fixes.md#iommu-turned-off-backup).

## Updates

A new Bazzite stable release triggers a build of the images. A daily check against the Bazzite `stable` base images also triggers one. Only images whose Bazzite base changed are rebuilt.

Update as on any Bazzite system:

```bash
ujust update
```

## Roll back

If an update breaks something, boot the previous deployment:

```bash
rpm-ostree rollback
systemctl reboot
```

## References

- [Bazzite updates, rollbacks, and rebasing](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/)
- [Bazzite rebase guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/rebase_guide/)
- [Bazzite ujust commands](https://docs.bazzite.gg/Installing_and_Managing_Software/ujust/)
