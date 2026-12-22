# Install, update and roll back

## Install from scratch

Examples use the Deck GNOME image: replace `deck-gnome` with your variant from the [image table](../README.md#which-image).

> [!WARNING]
> Use the same desktop as stock Bazzite. Bazzite says rebasing between KDE and GNOME can cause issues and is unsupported.

> [!TIP]
> New to Bazzite? Install GNOME (Bazzite GNOME, or Bazzite Deck GNOME for Game Mode). The [BC-250 guide recommends it](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/#gnome-recommended) as the most tested, fully working with no known issues. KDE works too; its crashes from the BC-250's faulty RDRAND instruction are fixed in recent Qt.

> [!WARNING]
> Turn Secure Boot off in the BIOS. The BC-250 doesn't support it, and the [guide](https://elektricm.github.io/amd-bc250-docs/troubleshooting/boot/#secure-boot) recommends keeping it off. With it on, the `bc250_vrm` driver (built by this repository, unsigned) won't load, and the image can't set the VRAM split. `mokutil --sb-state` should print `SecureBoot disabled`.

1. **Prepare the board.** Flash the modified BIOS, turn IOMMU and Secure Boot off. Leave the VRAM split: the image sets 6 GB on first boot (or, if your modded BIOS has a VRAM setting you'd rather use, [use that instead](fixes.md#setting-the-split-in-the-bios-menu-instead)). Give it enough cooling and a PSU with 12 V headroom. See the [BC-250 Bazzite guide](https://elektricm.github.io/amd-bc250-docs/linux/bazzite/).
2. **Install stock Bazzite.** Download the ISO for the matching base (GNOME recommended) from [bazzite.gg](https://bazzite.gg/) and install it with the same desktop ([installation guide](https://docs.bazzite.gg/General/Installation_Guide/)).
3. **Finish the first boot:** complete setup and open a terminal (Ptyxis on GNOME, Konsole on KDE). On a Deck image, first go to Steam menu → Power → Switch to Desktop.
4. **Rebase.** The first rebase is unverified because the system doesn't have the signing key yet; the image installs it:

   ```bash
   rpm-ostree rebase ostree-unverified-registry:ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
   systemctl reboot
   ```

   The first boot shows "Preparing BC-250" on the boot screen, sets the [6 GB VRAM split](fixes.md#vram-split-set-on-first-boot) and [kernel arguments](fixes.md#kernel-arguments-applied-on-first-boot), and reboots once by itself.

5. **Switch to signed updates:**

   ```bash
   rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
   systemctl reboot
   ```

6. **Check:** `ujust bc250-check` should show `OK` on every line. Otherwise see [included fixes](fixes.md).

Rebase fails with a 404? See [old COPR causes 404 during rebase](troubleshooting.md#old-copr-causes-404-during-rebase).

## Verify a signature yourself

With this repository's [`cosign.pub`](../cosign.pub):

```bash
cosign verify --key cosign.pub ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest
```

## Coming from manual fixes

Remove fixes you applied by hand on stock Bazzite. The image does the same, and duplicates conflict.

| Old fix | Why remove it | Remove with |
| --- | --- | --- |
| Sensor setup | `nct6683` and `nct6687` together conflict | `sudo rm -f /etc/modules-load.d/nct6683.conf /etc/modules-load.d/99-sensors.conf /etc/modprobe.d/sensors.conf` |
| ACPI fix | The same tables twice fail to load | See below |
| Layered governor | The image includes it | `rpm-ostree uninstall` any `cyan-skillfish-governor-smu` or `oberon-governor` under `LayeredPackages` in `rpm-ostree status` |

ACPI fix:

```bash
sudo sed -i '/GRUB_EARLY_INITRD_LINUX_CUSTOM/d' /etc/default/grub
sudo rm -f /boot/acpi_override.cpio /boot/SSDT_ACPI.cpio
ujust regenerate-grub
```

> [!IMPORTANT]
> If your modded BIOS can inject its own ACPI fixes, turn that off so only the image's tables load.

Then run `ujust bc250-check`. A `ttm.pages_limit` or `mitigations` you set by hand is kept instead of the image's value ([details](fixes.md#kernel-arguments-applied-on-first-boot)).

## After installing

Nothing else is needed to start gaming. On my [test machine](test-machine.md) I only added:

| What | Why |
| --- | --- |
| [Gear Lever](https://github.com/mijorus/gearlever), from the Bazaar app store | Installs and updates the AppImage of [SavageWindRecomp](https://github.com/Revivedx/SavageWindRecomp) |
| CoolerControl: `ujust install-coolercontrol` | My own fan curve; the image's [fan curve](fixes.md#fan-curve) stands aside for it |
| [Syncthing](https://syncthing.net/), with Homebrew: `brew install syncthing`, then `brew services start syncthing` | Syncs files between devices, started at login |

My fan curve keeps the GPU below 85 °C, where the [BC-250 docs](https://elektricm.github.io/amd-bc250-docs/hardware/cooling/#temperature-targets) say it may throttle, aiming never to pass 80 °C. The stock heatsink is made for rack airflow and [needs active cooling](https://elektricm.github.io/amd-bc250-docs/hardware/cooling/#stock-configuration) on a desk.

## Updates

- New images are published shortly after each Bazzite stable release. Changes to the BC-250 fixes are published once they've run on my [test machine](test-machine.md). Like any Bazzite system, they download in the background and apply on the next reboot, checked against this repository's signing key.
- Each [release](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/releases) has the version of the Bazzite it's built on, e.g. `45.20261215`. Its notes list the BC-250 changes since the previous release and link Bazzite's own release notes. A BC-250 change on the same Bazzite updates that release.
- Pin a version by rebasing to its tag instead of `latest`, e.g. `bazzite-bc250-patched-deck-gnome:45.20261215`. It stays on that Bazzite and only gets BC-250 changes released for it, until you rebase back to `latest`.
- Update now: Settings → System → Check for updates in Game Mode, or `ujust update`.
- Steam's OS update channel stays on Stable, because these images only follow stable. Picking another channel there won't move you off the BC-250 image.
- An update that adds a BC-250 kernel argument applies it on the next boot and reboots once. Arguments you removed stay removed.

## Roll back

An update that stops the GPU driver from starting is [rolled back automatically](fixes.md#rollback-after-a-bad-update). For anything else, boot the previous deployment:

```bash
rpm-ostree rollback
systemctl reboot
```

## References

- [Bazzite updates, rollbacks, and rebasing](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/)
- [Bazzite rebase guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/rebase_guide/)
- [Bazzite ujust commands](https://docs.bazzite.gg/Installing_and_Managing_Software/ujust/)
