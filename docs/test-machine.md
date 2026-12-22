# My test machine

I test every image on one BC-250, my own, used for couch gaming on my TV. Problems I hit get fixed in the images. I have no other test hardware, so a fix may behave differently with another BIOS, PSU, adapter or display. If yours differs, please [help me test](#help-me-test-the-images).

Starting out? Copy a build known to work. Experienced? Judge how close your setup is.

## Hardware

| Part | On my board |
| --- | --- |
| Board | ASRock AMD BC-250 (`/sys/class/dmi/id/board_name`) |
| BIOS | `BC250_3.00_CHIPSETMENU.ROM`, the [recommended BIOS](bios.md): American Megatrends P3.00 dated 09-12-2021 (SMU firmware 88.6.0) with the chipset menu, flashed from USB. Before 15-12-2026: MeiMeiDXE-T-v2. |
| BIOS settings | 6 GB VRAM split [set in the BIOS menu](fixes.md#setting-the-split-in-the-bios-menu-instead). BIOS ACPI fix off, so only the image's tables load ([why](install.md#coming-from-manual-fixes)). Secure Boot off. |
| CPU | AMD BC-250, 6 cores and 12 threads, 800–3200 MHz from the image's ACPI fix |
| GPU | AMD Cyan Skillfish `[1002:13fe]` |
| Memory | 16 GB GDDR6 shared by CPU and GPU, 6 GB VRAM split. What Linux and the GPU see is under [software](#software). |
| Storage | Sabrent 1 TB NVMe SSD in the M.2 slot: Bazzite, games and the image's swap file (`/var/swap/swapfile`, used by zswap) |
| Network | Realtek RTL8851BU USB adapter (`0bda:b851`, Wi-Fi 6 and Bluetooth), using the in-kernel `rtw89_8851bu` and `btusb` drivers, nothing extra installed. The onboard Realtek RTL8111 Gigabit Ethernet works but I don't use it. |
| Controller | Xbox Wireless Controller over the adapter's Bluetooth |
| Keyboard and mouse | Apple Magic Keyboard with Touch ID and Numeric Keypad, Logitech G502 X, over USB, mostly for setup and the desktop |
| Display | 65-inch Philips 4K TV (2023), reports as `Philips UHDTV`, HDR10 and HDR10+ |
| Display adapter | DisplayPort to HDMI 2.0 (needed for 4K at 60 Hz; a 4K at 30 Hz adapter limits the TV to 30 Hz), passes HDMI-CEC through |
| Case | [AMD BC-250 cooling case for the ASRock board](https://www.etsy.com/listing/4405362103/amd-bc250-computer-cooling-case-asrock), from Etsy |
| Cooling | Two ARCTIC P14 Pro Reverse (140 mm) above the heatsink, one ARCTIC P12 Pro Reverse (120 mm) on the memory side |

## Notes

- **Games:** Hogwarts Legacy crashes on a 512 MB split and runs on 6 GB ([why 6 GB](fixes.md#vram-split-set-on-first-boot)).
- **Display:** Game Mode drives the TV at 3840x2160, 60 Hz; Steam runs games at 1920x1080, 60 Hz, scaled up by Game Mode.
- **HDMI-CEC:** the GPU offers `/dev/cec0` on `DP-1`. The TV switches to the board after boot and its remote controls Steam ([HDMI-CEC](fixes.md#hdmi-cec-through-a-displayport-adapter)).
- **Fans:** all three are 4-pin PWM, daisy-chained to the board's single 4-pin PWM header. The board controls them as one, and `nct6687` reports one speed. Idle: about 600 RPM, CPU about 45 °C, GPU about 38 °C.

## Following `testing`

The test machine runs the images before anyone else gets them ([releases](../CONTRIBUTING.md#releases)). Rebase once, then updates come from `testing`:

```bash
rpm-ostree rebase ostree-image-signed:docker://ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:testing
```

## Software

Measured on 11-12-2026 with `scripts/test-machine-report.py`. These move on with Bazzite `stable`.

| Item | Value |
| --- | --- |
| Image | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest`, signature-verified |
| Bazzite version | 45.20261207 |
| Kernel | `7.3.6-ogc4.1.fc45.x86_64` |
| Kernel arguments added by the image | `ttm.pages_limit=3014656 amd_iommu=off mitigations=off` |
| RAM seen by Linux | 9.4 GB |
| Fixed VRAM, and RAM the GPU can borrow (GTT) | 6 GB, up to 9.4 GB |
| Swap | zswap with a 32G swap file |
| `ujust bc250-check` | every fix `OK` |

## Compare your own board

Run these on your BC-250 to compare it with mine:

```bash
cat /sys/class/dmi/id/board_name /sys/class/dmi/id/bios_version /sys/class/dmi/id/bios_date
lscpu | grep -E "Model name|^CPU\(s\)|MHz"
free -h
cat /sys/class/drm/card*/device/mem_info_vram_total
lsblk -d -o NAME,SIZE,MODEL,TRAN
lsusb
rpm-ostree status --booted
ujust bc250-check
```

## Help me test the images

Results help most when your board differs: another BIOS (e.g. P5.00), PSU, KDE or a non-Deck image, another adapter or monitor, or Ethernet. Open a [GitHub issue](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/issues) with:

- the output of [compare your own board](#compare-your-own-board);
- your PSU, cooling and display adapter;
- what worked, what didn't, and the games you tried.
