# Install, update and roll back

## Install from scratch

These steps start from a clean install. The examples use the Deck GNOME image: replace `deck-gnome` with your variant from the [image table](../README.md#which-image-should-i-use).

> [!WARNING]
> Bazzite documents that rebasing between desktop environments (KDE <-> GNOME) can cause issues and is unsupported. Pick the image that matches the desktop you install.

> [!TIP]
> Haven't installed Bazzite yet? Install a GNOME image (Bazzite GNOME, or Bazzite Deck GNOME for Game Mode). The [BC-250 guide recommends GNOME](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/#gnome-recommended) as the most tested desktop, fully working with no known issues. KDE works too: its old crashes from the BC-250's faulty RDRAND instruction were fixed in recent Qt releases.

> [!WARNING]
> Turn Secure Boot off in the BIOS. The BC-250 doesn't support it, and the [AMD BC-250 guide](https://elektricm.github.io/amd-bc250-docs/troubleshooting/boot/#secure-boot) recommends keeping it disabled. The image's `bc250_vrm` sensor driver is built by this repository and isn't signed, so it won't load with Secure Boot on, and the image can't set the VRAM split. Check it with `mokutil --sb-state`, which should print `SecureBoot disabled`.

1. **Prepare the board.** Flash the modified BIOS, and turn IOMMU and Secure Boot off. You don't need to change the VRAM split: the image sets 6 GB on its first boot. If your modded BIOS already has a VRAM setting you'd rather use, see [Setting the split in the BIOS menu instead](fixes.md#setting-the-split-in-the-bios-menu-instead). Make sure the board has enough cooling and a PSU with enough 12 V headroom. See the [AMD BC-250 Bazzite guide](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/).
2. **Install stock Bazzite.** Download the ISO for the matching Bazzite base (GNOME recommended) from [bazzite.gg](https://bazzite.gg/) and install it as usual ([Bazzite installation guide](https://docs.bazzite.gg/General/Installation_Guide/)). Use the same desktop as the image you picked.
3. **Finish the first boot.** Complete the setup, then open a terminal. On a Deck image, switch to the desktop first (Steam menu → Power → Switch to Desktop) and open a terminal (Ptyxis on GNOME, Konsole on KDE).
4. **Rebase to the patched image.** The first rebase is unverified, because the system doesn't have this repository's signing key yet. The image installs the key:

   ```bash
   rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
   systemctl reboot
   ```

   On its first boot, the image sets the VRAM split to 6 GB, adds its kernel arguments and reboots once by itself, showing "Preparing BC-250" on the boot screen. See [VRAM split set on first boot](fixes.md#vram-split-set-on-first-boot) and [Kernel arguments applied on first boot](fixes.md#kernel-arguments-applied-on-first-boot).

5. **Switch to signature-verified updates:**

   ```bash
   rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
   systemctl reboot
   ```

6. **Check the fixes.** Run `ujust bc250-check`. Every line should say `OK`. If one doesn't, its fix is explained in [Included fixes](fixes.md).

If the rebase fails with a 404, see [Old COPR causes 404 during rebase](troubleshooting.md#old-copr-causes-404-during-rebase).

## Verify a signature yourself

Use the [`cosign.pub`](../cosign.pub) in this repository:

```bash
cosign verify --key cosign.pub ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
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

After cleaning up, run `ujust bc250-check`. If you set `ttm.pages_limit` or `mitigations` by hand before, the image keeps your value instead of adding its own. See [Kernel arguments applied on first boot](fixes.md#kernel-arguments-applied-on-first-boot).

## After installing

The image covers the BC-250 fixes, so you don't need anything else to start gaming. On my own [test machine](test-machine.md), I've only installed two things on top of it:

- [Gear Lever](https://github.com/mijorus/gearlever), from the Bazaar app store, to install and update the AppImage of [SavageWindRecomp](https://github.com/Revivedx/SavageWindRecomp). It's a work-in-progress recompilation of The Legend of Zelda: Breath of the Wild and needs your own dump of the game.
- CoolerControl, for better fan control than the board's default curve:

  ```bash
  ujust install-coolercontrol
  ```

  I set the fan curve to keep the GPU below 85 °C, where the [BC-250 docs](https://elektricm.github.io/amd-bc250-docs/hardware/cooling/#temperature-targets) say it may start to throttle, and aim to never go above 80 °C. The stock heatsink is made for rack airflow, so it [needs active cooling](https://elektricm.github.io/amd-bc250-docs/hardware/cooling/#stock-configuration) on a desk.

## Updates

New images are published shortly after each Bazzite stable release. Your system downloads them in the background and switches to them on the next reboot, like any Bazzite system. Every update is checked against this repository's signing key.

To update straight away, use Settings → System → Check for updates in Game Mode, or:

```bash
ujust update
```

The OS update channel in Steam stays on Stable, because these images only follow Bazzite stable. Picking another channel there won't move you off the BC-250 image.

If an update adds a new BC-250 kernel argument, the first boot after it applies the argument and reboots once by itself. Kernel arguments you removed stay removed.

## Roll back

An update that stops the GPU driver from starting is rolled back automatically. See [Rollback after a bad update](fixes.md#rollback-after-a-bad-update).

If an update breaks something else, boot the previous deployment:

```bash
rpm-ostree rollback
systemctl reboot
```

## References

- [Bazzite updates, rollbacks, and rebasing](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/)
- [Bazzite rebase guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/rebase_guide/)
- [Bazzite ujust commands](https://docs.bazzite.gg/Installing_and_Managing_Software/ujust/)
