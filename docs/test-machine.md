# My test machine

I test every image on one BC-250: my own, which I use for couch gaming on my TV. When something goes wrong during a session, I note it and fix it in the images. I don't have any other test hardware yet, so a fix that works on my board may still behave differently on a board with another BIOS, power supply, adapter or display. If your setup differs, I'd love to hear how it goes. See [Help me test the images](#help-me-test-the-images).

This page lists what my board is and what it runs. If you're just starting, you can copy a build I know works. If you already know your way around the BC-250, you can judge how close your setup is to mine. I took these measurements on 10-12-2026.

## At a glance

| Part | On my board |
| --- | --- |
| Board | ASRock AMD BC-250 |
| BIOS | Modded American Megatrends P3.00, dated 09-12-2021, flashed from USB |
| CPU | AMD BC-250, 16 threads visible, 800 to 3200 MHz |
| GPU | AMD Cyan Skillfish `[1002:13fe]` |
| Memory | 16 GB GDDR6 shared by the CPU and GPU, 6 GB VRAM split set in the BIOS |
| Storage | Sabrent 1 TB NVMe SSD |
| Network | Realtek RTL8851BU USB Wi-Fi 6 adapter, which also provides Bluetooth. I don't use the onboard Gigabit Ethernet. |
| Controller | Xbox Wireless Controller over Bluetooth |
| Keyboard and mouse | Apple Magic Keyboard with Touch ID and Numeric Keypad, Logitech G502 X, both over USB |
| Display | 65-inch Philips 4K TV (2023) at 3840x2160, 60 Hz, through a DisplayPort to HDMI adapter that passes HDMI-CEC through |
| Case | [AMD BC-250 cooling case for the ASRock board](https://www.etsy.com/listing/4405362103/amd-bc250-computer-cooling-case-asrock), from Etsy |
| Cooling | Two ARCTIC P14 Pro Reverse (140 mm) above the heatsink, one ARCTIC P12 Pro Reverse (120 mm) on the memory side, daisy-chained to the board's single 4-pin PWM header |
| Image | `bazzite-bc250-patched-deck-gnome`, Game Mode with a GNOME desktop |

## Board and firmware

- **Board:** ASRock AMD BC-250, as reported by the firmware (`/sys/class/dmi/id/board_name`).
- **BIOS:** a modded American Megatrends P3.00, dated 09-12-2021, which I flashed from a USB stick. P3.00 is the version the [BC-250 guide recommends](https://elektricm.github.io/amd-bc250-docs/bios/flashing/).
- **VRAM split:** 6 GB, set in the BIOS menu. See [Setting the split in the BIOS menu instead](fixes.md#setting-the-split-in-the-bios-menu-instead).
- **BIOS ACPI fix:** turned off in the BIOS, so only the image's ACPI tables are loaded. See [Coming from manual fixes](install.md#coming-from-manual-fixes).
- **Secure Boot:** off.

## CPU and memory

My CPU shows 16 threads, with frequency scaling from 800 to 3200 MHz from the image's ACPI fix.

The board has 16 GB of GDDR6 shared between the CPU and the GPU. With the 6 GB split, Linux sees 9.4 GB of RAM, and the GPU has 6 GB of fixed VRAM. It can also borrow up to the 9.4 GB of RAM outside the split, which the kernel reports as 10116968448 bytes of GTT.

On my board, Hogwarts Legacy crashes on the 512 MB split and runs on the 6 GB split. See [VRAM split set on first boot](fixes.md#vram-split-set-on-first-boot) for why the image defaults to 6 GB.

## Storage

I use a Sabrent 1 TB NVMe SSD in the board's M.2 slot for Bazzite, my games and the swap file. The image created a 32 GB swap file at `/var/swap/swapfile`, used by zswap.

## Display and HDMI-CEC

My TV is a 65-inch Philips 4K TV from 2023. It reports itself as `Philips UHDTV` and supports HDR10 and HDR10+. Game Mode drives it at 3840x2160 at 60 Hz, and Steam runs my games at 1920x1080 at 60 Hz, which Game Mode scales up to the TV's resolution.

The board only has DisplayPort outputs, so my TV is connected through a DisplayPort to HDMI adapter. The adapter carries 4K at 60 Hz, so it needs to support HDMI 2.0; a 4K at 30 Hz adapter would limit the TV to 30 Hz. It also passes HDMI-CEC through, so the GPU driver offers a CEC device (`/dev/cec0`) on `DP-1`. My TV switches to the board after boot, and I can control Steam with the TV remote. See [HDMI-CEC](fixes.md#hdmi-cec-through-a-displayport-adapter).

## Network and Bluetooth

The board's onboard Realtek RTL8111 Gigabit Ethernet works, but I don't use it. I get Wi-Fi and Bluetooth from one USB adapter, a Realtek RTL8851BU (`0bda:b851`, Wi-Fi 6). Bazzite drives it with the in-kernel `rtw89_8851bu` Wi-Fi driver and `btusb` for Bluetooth, so I didn't need to install anything extra.

## Input

- **Controller:** an Xbox Wireless Controller, paired over the USB adapter's Bluetooth.
- **Keyboard and mouse:** an Apple Magic Keyboard with Touch ID and Numeric Keypad and a Logitech G502 X, both plugged in over USB. I mostly use them for setup and the desktop.

## Case and cooling

My board sits in an [AMD BC-250 cooling case made for the ASRock board](https://www.etsy.com/listing/4405362103/amd-bc250-computer-cooling-case-asrock), which I bought on Etsy. I cool it with three ARCTIC Pro Reverse fans:

- Two ARCTIC P14 Pro Reverse, 140 mm, above the heatsink. They come in a 3-pack; I use two.
- One ARCTIC P12 Pro Reverse, 120 mm, on the memory side.

All three are 4-pin PWM fans, daisy-chained together and plugged into the board's single 4-pin PWM fan header. The board controls them as one fan, and the `nct6687` sensor driver reports only one fan speed for the chain. At idle it reads about 600 RPM, with the CPU at about 45 °C and the GPU at about 38 °C.

## Software

| Item | Value |
| --- | --- |
| Image | `ghcr.io/coenraadhuman/bazzite-bc250-patched-deck-gnome:latest`, signature-verified |
| Bazzite version | 45.20261207 |
| Kernel | `7.3.6-ogc4.1.fc45.x86_64` |
| Kernel arguments added by the image | `ttm.pages_limit=3014656 amd_iommu=off mitigations=off` |
| Swap | zswap with a 32 GB swap file |

The image updates with Bazzite `stable`, so these versions move on. When I took these measurements, `ujust bc250-check` showed every fix as `OK`, apart from a warning that the VRAM split the image last set didn't match the 6 GB my board reported. That's expected after changing the split in the BIOS menu, and `ujust bc250-vram bios` clears it.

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

Results from your board help most when it differs from mine: another BIOS such as P5.00, another power supply, KDE or a non-Deck image, a different adapter or monitor, or Ethernet. Open an issue on [GitHub](https://github.com/coenraadhuman/latest-bazzite-amd-bc-250-patched-images/issues) with:

- the output of the commands in [Compare your own board](#compare-your-own-board);
- your power supply, cooling and display adapter;
- what worked, what didn't, and the games you tried.
