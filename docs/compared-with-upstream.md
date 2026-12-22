# Compared with the 62fixolab images

This repository is forked from [62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images), which continues [vietsman](https://github.com/vietsman)'s BC-250 images.

| Area | 62fixolab images | This repo |
| --- | --- | --- |
| Bazzite channels | `stable`, `testing`, `unstable` | `stable` only |
| Variants | Deck, GNOME, KDE | Deck, Deck GNOME, KDE, GNOME, DX, DX GNOME |
| GPU governor | `cyan-skillfish-governor-smu` | `cyan-skillfish-governor-smu` built from [this project's fork](https://github.com/coenraadhuman/cyan-skillfish-governor/tree/smu), with no runtime clock below the config minimum |
| Game Mode GPU clock controls | Shown, but every change fails | Work through the GPU governor, 1000 to 2000 MHz (`ujust bc250-game-mode-gpu`) |
| Experimental 40CU images | Yes | No |
| Sensors and fan control | Manual setup, read-only `nct6683` | `nct6687` loaded by the image |
| Fan curve | BIOS curve; Game Mode's fan control toggle starts the Steam Deck's fan service | Curve following the hotter of the CPU and GPU, started and stopped by Game Mode's toggle (`ujust bc250-fan`) |
| VRM power sensors | Not included | `bc250_vrm` driver, can be turned off with `ujust bc250-vrm disable` |
| CPU ACPI fix | Not included | Built into the initramfs |
| Hardware watchdog | Off on Deck images | On, reboots after a 60-second lockup |
| Rollback after a bad update | greenboot with Bazzite's checks | Also rolls back when the GPU driver doesn't start |
| HDMI-CEC | Bazzite default (off) | On when the DisplayPort adapter passes CEC through, and the TV switches to the board after boot |
| Performance overlay readings | Wrong watts, temperatures and clocks | Real readings through a patched MangoHud (`ujust bc250-mangohud`) |
| TV turned on after the board | Game Mode can start at the wrong size, black screen until it restarts | Game Mode waits for a display at boot (`ujust bc250-display`) |
| Sleep | Bazzite default (enabled) | Turned off |
| IOMMU kernel argument | Not set | `amd_iommu=off` as a backup |
| CPU mitigations | On | Off (`mitigations=off`) |
| VRAM split | Set in a modified BIOS | 6 GB set on first boot and after a CMOS clear, no BIOS flash needed (`ujust bc250-vram`) |
| Maximum dynamic VRAM | Kernel default (about 8.25 GB in total on a 512 MB split) | GPU may borrow up to 11.5 GB of RAM (`ttm.pages_limit=3014656`) |
| Kernel arguments on install | Not applicable | Applied on first boot, `ujust bc250-kargs` to turn off |
| Swap | Bazzite default ZRAM (half the RAM) | zswap with a swap file of 4 to 32 GB depending on the drive, falls back to ZRAM capped at a quarter of the RAM |
| Governor COPR repo in the image | Left enabled | Removed after install |
| Signing key | 62fixolab | This repo's [`cosign.pub`](../cosign.pub) |
