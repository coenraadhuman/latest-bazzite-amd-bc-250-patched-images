# Included fixes

Every image adds these BC-250 fixes on top of Bazzite `stable`. Each is evaluated on its own against the [AMD BC-250 guide](https://elektricm.github.io/amd-bc250-docs/) and the community toolkits before it's added.

## Check everything at once

```bash
ujust bc250-check
```

One line per fix: `OK`, `OFF` (you turned it off), `WARN` or `FAIL`. It also checks you're on the signed BC-250 image with Secure Boot off, and warns if:

- the VRAM split is under 4 GB;
- Game Mode crashed on full fixed VRAM in this boot or the previous one.

## GPU frequency scaling

Stock AMD power management doesn't scale the BC-250's GPU clocks. The image runs [`cyan-skillfish-governor-smu`](https://github.com/filippor/cyan-skillfish-governor), built from [this project's fork](https://github.com/coenraadhuman/cyan-skillfish-governor/tree/smu); its default `fix-metrics` also fixes the `655%` GPU usage in MangoHud/radeontop.

The fork refuses any runtime clock below the config's `frequency-range.min` (1000 MHz): a fixed 500 MHz hung the GPU under game load. This covers `SetFixedFrequency`, `SetRange`, `cyan-skillfish-performance-mode` and thermal throttling.

It also sets the clock and its voltage once at start. Before, a GPU already at the target clock kept the firmware's boot voltage until the clock first changed (from [filippor's pull request 38](https://github.com/filippor/cyan-skillfish-governor/pull/38), not yet merged there).

The fork also carries these, none merged upstream yet:

| Change | Effect |
|---|---|
| Usage written once every `flush-every` cycles | The usage overlay is rewritten once a second, not every 100 ms |
| Fast throttling with a pinned clock | A pinned clock above the throttling temperature drops 100 MHz per second, not 10 |
| Thermal limit kept apart from the requested maximum | A raised clock limit applies at once unless the GPU is being throttled |
| Game Mode level and manual clock saved in `/run/cyan-skillfish-governor-smu` | A pinned clock survives a governor restart, not a reboot |
| Stale usage overlay cleared before the real metrics are opened | The governor starts again after a crash. Before, a killed governor left its overlay mounted and every restart failed |
| D-Bus service start retried every 5 seconds | A failed start no longer leaves the governor running with dead Game Mode clock controls |

```bash
systemctl status cyan-skillfish-governor-smu --no-pager
for f in /sys/class/drm/card*/device/pp_dpm_sclk; do echo "$f"; cat "$f"; done
```

The loop covers `card0` and `card1`, since the GPU can be either.

| To | Run |
| --- | --- |
| Apply edits to `/etc/cyan-skillfish-governor-smu/config.toml` | `sudo systemctl restart cyan-skillfish-governor-smu` |
| Turn off (clocks stop scaling) or on, straight away | `ujust bc250-governor disable` / `enable` |

## Game Mode GPU clock controls

Stock, Manual GPU Clock in the Quick Access Menu fails: the kernel driver can't set the BC-250's clocks the way `steamos-manager` asks, and the governor would override them. The deck images let the governor run these controls through `steamos-manager`'s remote interfaces. The desktop images have no `steamos-manager`, so they leave this out.

| Part | Change |
| --- | --- |
| `/usr/share/steamos-manager/devices/bc-250.toml` | `driver = "none"`, so `steamos-manager` uses the governor |
| `/etc/steamos-manager/remotes.d/bc250-governor.toml` | Points `steamos-manager` at the governor |

| Setting | Effect |
| --- | --- |
| Manual GPU Clock off | The governor scales clocks, 1000 to 1850 MHz by default |
| Manual GPU Clock on | Fixed clock from the slider, 1000 to 2000 MHz in steps of 100 |

```bash
steamosctl get-gpu-performance-level
steamosctl get-manual-gpu-clock-min
steamosctl get-manual-gpu-clock-max
```

| To | Run |
| --- | --- |
| Turn off (Game Mode shows no GPU clock controls) or on, after a reboot | `ujust bc250-game-mode-gpu disable` / `enable` |

## Temperature sensors and fan control

The board's Nuvoton NCT6686D needs the `nct6687` driver (shipped by Bazzite) for fan control. The image loads it with `force=1` and blocks the read-only `nct6683`, since both together conflict.

```bash
sensors
lsmod | grep nct66
```

Expect one `nct6686-isa-0a20` block with labels such as `CPU Fan` and `VRM MOS`, and only `nct6687` loaded.

## Fan curve

The image runs a curve on the board's fan header (`pwm2`), following the hotter of the CPU and the GPU. The stock heatsink is made for rack airflow, so the fan reaches full speed before the GPU throttles at 85 °C.

| Hotter of CPU and GPU | Fan |
| --- | --- |
| Up to 50 °C | 30 % |
| 60 °C | 40 % |
| 70 °C | 55 % |
| 78 °C | 75 % |
| 85 °C and above | 100 %, at once |

Between the points the speed is a straight line. It rises at most 2 % a second and falls at most 0.5 % a second, so the fan doesn't hunt.

| Case | What happens |
| --- | --- |
| CoolerControl is installed (`ujust install-coolercontrol`) | The image's curve stands aside and CoolerControl has the fan |
| The curve is stopped or crashes | The BIOS curve takes over, within 30 seconds after a crash |
| Deck images | Game Mode's fan control toggle starts and stops the curve until the next boot |

```bash
ujust bc250-fan status
```

| To | Run |
| --- | --- |
| Turn off (the BIOS controls the fan) or on | `ujust bc250-fan disable` / `enable` |

## VRM sensors

The [`bc250_vrm`](https://github.com/Hexxeh/bc250-vrm-dkms) driver, built for the image's kernel, loads on a BC-250. It reads the power controller and adds to `sensors` and CoolerControl:

- 12 V input voltage;
- CPU and GPU voltage, current and power;
- CPU and GPU VRM temperatures.

Useful when chasing crashes, reboots or PSU limits. It works alongside `nct6687`, which keeps the fans; they use separate ports on the chip.

| To | Run |
| --- | --- |
| Check | `ujust bc250-vrm status` |
| Turn off or on | `ujust bc250-vrm disable` / `enable` |

This repository builds it, not Universal Blue, so it isn't signed and needs Secure Boot off, as the [BC-250 guide](https://elektricm.github.io/amd-bc250-docs/troubleshooting/boot/#secure-boot) recommends anyway.

## CPU power management (ACPI fix)

The stock firmware's CPU idle table never loads, and it publishes no frequency steps. The image builds the [`e-tho/bc250-acpi-fix`](https://github.com/e-tho/bc250-acpi-fix) tables into its initramfs, without touching GRUB or `/boot`. They add idle states POLL, C1 and C2, and eight steps from 800 MHz to 3.2 GHz, lowering idle power and heat. Under load the CPU still boosts to about 3.5 GHz.

```bash
sudo dmesg | grep -iE 'ACPI.*(SSDT|Table Upgrade)'
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_available_frequencies
cat /sys/devices/system/cpu/cpu0/cpuidle/state*/name
```

All three tables should load, with the frequency steps and idle states listed. Duplicate errors mean an old manual fix or the BIOS loads them too: see [coming from manual fixes](install.md#coming-from-manual-fixes).

## Kernel arguments applied on first boot

| Argument | Section |
| --- | --- |
| `amd_iommu=off` | [IOMMU turned off](#iommu-turned-off-backup) |
| `mitigations=off` | [CPU mitigations turned off](#cpu-mitigations-turned-off) |
| `ttm.pages_limit=3014656` | [Higher VRAM ceiling](#higher-vram-ceiling) |

bootc applies an image's kernel arguments, `rpm-ostree rebase` doesn't. So, like Bazzite's own hardware fixes, `bc250-hardware-setup.service` adds missing ones at boot, shows "Preparing BC-250" on the boot screen and reboots once. Then it does nothing until a later image adds a new one. It respects your choices:

- an argument you set to another value (such as your own `ttm.pages_limit`) is kept;
- an argument you removed isn't added back.

| To | Run |
| --- | --- |
| Check | `ujust bc250-kargs status` |
| Turn all off or on (reboot) | `ujust bc250-kargs disable` / `enable` |
| Turn one off (reboot; shows `OFF` in `bc250-check`) | `rpm-ostree kargs --delete-if-present=<argument>` |

## IOMMU turned off (backup)

IOMMU causes crashes and boot hangs on the BC-250 and should be off in the BIOS. `amd_iommu=off` backs that up if the BIOS setting is missed or lost in a CMOS clear.

| To | Run |
| --- | --- |
| Check | `grep -o amd_iommu=off /proc/cmdline` |
| Remove (reboot) | `rpm-ostree kargs --delete-if-present=amd_iommu=off` |

## CPU mitigations turned off

`mitigations=off` drops the kernel's protections against CPU side-channel attacks (Spectre, Retbleed, Inception), which cost Zen 2 performance. The BC-250 is a single-user gaming box, so the image trades that protection for speed.

> [!WARNING]
> Code on the board, such as a malicious website or game, can then more easily read memory it shouldn't. If you browse the web or run untrusted software on it, consider turning them back on.

| To | Run |
| --- | --- |
| Check | `grep -o mitigations=off /proc/cmdline` and `grep . /sys/devices/system/cpu/vulnerabilities/*` |
| Turn mitigations back on (reboot; not re-added) | `rpm-ostree kargs --delete-if-present=mitigations=off` |

## VRAM split set on first boot

The 16 GB is split between RAM and a fixed minimum of VRAM, and only a reboot changes it. On top of it, the GPU borrows memory as games need it, up to the [higher VRAM ceiling](#higher-vram-ceiling), and gives it back when they close. The stock BIOS reserves 8 GB, which normal programs can never use.

The image uses **6144 MB (6 GB)**, leaving about 9.4 GB of RAM. Why 6 GB:

| Source | Finding |
| --- | --- |
| [Guide's VRAM page](https://elektricm.github.io/amd-bc250-docs/bios/vram/#what-vram-split-is-best) | Generally 256 or 512 MB plus the higher ceiling, for the most RAM |
| [Guide: a second crash mechanism](https://elektricm.github.io/amd-bc250-docs/bios/vram/#a-second-crash-mechanism-the-kernel-parameter-does-not-fix) | Cyberpunk 2077 crashed Game Mode at 512 MB with `Failed to pin framebuffer`; the ceiling doesn't help. "6 GB (`UMA_SIZE 6144`) resolved it and the crash never returned" (one tester, one board) |
| A BC-250 on these images | Hogwarts Legacy crashed the same way at 512 MB, with the [unified heap](#radv-unified-memory-heap-is-left-off) off too, and runs at 6 GB |

> [!WARNING]
> Hogwarts Legacy doesn't work at 512 MB. The screen's framebuffer must fit in the fixed VRAM; the game fills it, and Game Mode aborts with `Failed to pin framebuffer` in the journal.

How it's set:

- On first boot, [bc250_memcfg](https://github.com/fanoush/bc250_memcfg) writes it to CMOS. Works with the stock P3.00 and P5.00 BIOS, no flash needed. It applies on the reboot the first boot does anyway.
- After a CMOS clear (BIOS flash, battery removed), the next boot sets it again and reboots once.
- It's skipped when the split is already right, when the CMOS memory settings don't look valid (writing could stop the board booting), or when Secure Boot is on (retried next boot).
- If it doesn't take effect, usually because a modded BIOS's own VRAM setting wins, it stops after two attempts and `ujust bc250-check` shows it failed.

| To | Run |
| --- | --- |
| Check ("Active" now, "Chosen" the one the image keeps, "Stored in CMOS" for next boot) | `ujust bc250-vram status` |
| Choose a split in MB, then reboot | `ujust bc250-vram 512` |
| Back to 6144 MB, then reboot | `ujust bc250-vram recommended` |

2048 MB is refused: the BC-250 doesn't boot with it. Boards set up by an earlier image keep their 512 MB; switch with `ujust bc250-vram recommended`. Any game that crashes Game Mode with `Failed to pin framebuffer` needs a larger split.

### Setting the split in the BIOS menu instead

A modded BIOS (P3.00 Chipset Menu, MeiMeiDXE) has its own VRAM setting under Chipset > GFX Configuration. To use it, run `ujust bc250-vram bios` so the image leaves the split alone. Choose a split again (e.g. `ujust bc250-vram recommended`) to hand it back.

If `ujust bc250-vram` reports invalid CMOS memory settings with signature `CMOS_BAD_ERROR_CODE`, your BIOS doesn't use them, as with modded BIOSes whose VRAM menu is in use, such as MeiMeiDXE. The image then never writes CMOS: set the split in the BIOS and run `ujust bc250-vram bios`.

## Higher VRAM ceiling

The split only sets the minimum VRAM; the GPU borrows the rest from RAM. By default the kernel allows about half the RAM outside the split, so games set to 8 GB or more crash on a small split:

| Split | Default total VRAM | With the image |
| --- | --- | --- |
| 512 MB | about 8.25 GB | 12 GB (the guide's Bazzite value) |
| 6 GB | about 11 GB | 6 GB + up to all 9.4 GB of RAM outside the split (the limit is higher), if a game asks |

`ttm.pages_limit=3014656` lets the GPU borrow up to 11.5 GB (3014656 pages of 4 KB) on top of the split. Borrowed memory returns to RAM when the game closes. See [solving crashes with a 512 MB VRAM split](https://elektricm.github.io/amd-bc250-docs/bios/vram/#solving-crashes-with-512mb-vram-split).

| To | Run |
| --- | --- |
| Check | `grep -o 'ttm.pages_limit=[0-9]*' /proc/cmdline` |
| Set another ceiling (GB × 262144, so 10 GB is `2621440`), then reboot | `rpm-ostree kargs --replace=ttm.pages_limit=2621440` |

It doesn't fix `Failed to pin framebuffer with error -12` followed by gamescope aborting: the game filled the fixed VRAM the framebuffers need. A larger split avoids that ([guide](https://elektricm.github.io/amd-bc250-docs/bios/vram/#a-second-crash-mechanism-the-kernel-parameter-does-not-fix)).

## RADV unified memory heap is left off

RADV reports an APU's memory as two heaps, fixed VRAM and borrowable RAM. `radv_enable_unified_heap_on_apu` reports one heap instead, and the [guide suggests it](https://elektricm.github.io/amd-bc250-docs/drivers/radv/#memory-management) for out-of-memory crashes on a small split. The image leaves it off, as Mesa does, with no switch. Bazzite turns it on only for Red Dead Redemption 2.

> [!WARNING]
> Hogwarts Legacy doesn't start with it on. Every memory type is then GPU memory with none CPU-cached, so vkd3d-proton (its DirectX 12 layer) can't find the memory it asks for, and the game reports "out of video memory".

## zswap with a swap file

CPU and GPU share memory, and dynamic VRAM comes out of it. Bazzite's ZRAM (compressed swap in RAM) can grow to half the RAM and compete with the GPU, which the guide links to hangs, worse under spikes such as shader compilation that briefly needs more memory than the board has.

The image swaps ZRAM for zswap: a compressed RAM cache capped at 25% that moves least-used pages to a swap file on disk when it's full. Memory pressure then means slower swapping, not a hang, as in the community toolkits. `bc250-zswap-setup.service` at boot:

- creates `/var/swap/swapfile` on its own Btrfs subvolume and adds it to `/etc/fstab`;
- sizes it to the drive, resizing at boot when needed;
- turns ZRAM off and zswap on (lz4, 25% cap) with config files only, no kernel arguments;
- sets `vm.swappiness` to 120 (Bazzite's 180 suits ZRAM but swaps too much to disk).

| Drive holding `/var` | Swap file |
| --- | --- |
| Under 100 GB | 4 GB |
| 100–200 GB (e.g. 128 GB) | 8 GB |
| 200–400 GB (e.g. 256 GB) | 16 GB |
| 400 GB or more (e.g. 512 GB, 1 TB) | 32 GB |

The larger sizes follow [NexGen-3D-Printing/SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine) (32 GB for large drives, 16 GB for small).

- It never takes more than a quarter of free space (counting its own); on a nearly full drive it halves until it fits, down to 1 GB.
- A full drive shrinks it at next boot; it grows back when space frees up.
- If `/var` isn't Btrfs, or 1 GB doesn't fit, it keeps ZRAM and retries next boot.

| To | Run |
| --- | --- |
| Check (swap file listed, ZRAM gone, zswap on) | `ujust bc250-zswap status` |
| Fixed size (needs twice that free; now if swap is unused, else next boot) | `ujust bc250-zswap enable 12G` |
| Back to sizing by drive | `ujust bc250-zswap enable auto` |

### Turning it off

`ujust bc250-zswap disable` removes the swap file and settings and stays off. Reboot to get ZRAM back.

ZRAM is then capped at a quarter of RAM (about 2.4 GB on a 6 GB split) instead of Bazzite's half. To change it, add a later-named file in `/etc`:

```bash
sudo mkdir -p /etc/systemd/zram-generator.conf.d
printf '[zram0]\nzram-size = ram / 2\n' | sudo tee /etc/systemd/zram-generator.conf.d/90-local.conf
systemctl reboot
```

## Hardware watchdog

The BC-250 can lock up hard: frozen screen, journal stopped mid-second, dead until power-cycled. The image arms the SP5100 TCO hardware watchdog, so a lockup reboots after 60 seconds, as in [bc250-buddy](https://github.com/samedayhurt/bc250-buddy):

- `bc250-watchdog-sleep.service` pauses it during sleep, since nothing feeds it then;
- `bc250-watchdog.service` loads `sp5100_tco`, which Bazzite's Deck images block (meant for the Steam Deck);
- systemd pings it with a 60-second timeout.

It only helps when the system hangs. If the PSU or VRM trips, the board is off and no software can help.

| To | Run |
| --- | --- |
| Check (`Runtime watchdog` `1min`, device `SP5100 TCO timer`) | `ujust bc250-watchdog status` |
| Turn off or on, straight away | `ujust bc250-watchdog disable` / `enable` |

Bazzite's `ujust configure-watchdog disable` also stops the image loading the driver.

## Rollback after a bad update

Bazzite runs [greenboot](https://github.com/fedora-iot/greenboot-rs) about 20 seconds into each boot. If a required check fails, it reboots and retries up to three times; if the failing boots follow an update, it rolls back to the previous image.

| Check | From | Fails when |
| --- | --- | --- |
| BC-250 GPU | This image | `amdgpu` isn't running the GPU within three minutes of the checks starting (it usually is within 10 s of power-on) |
| Watchdog | Bazzite | The [hardware watchdog](#hardware-watchdog) rebooted within an hour of an update, so a lockup right after an update counts against it |
| Update servers reachable (two checks) | greenboot | Turned off by Bazzite, so a boot without internet isn't a failure |

- A kernel that breaks the GPU is the most likely bad update on this board.
- The GPU check is `/usr/lib/greenboot/check/required.d/50_bc250_gpu.sh`. It skips non-BC-250 boards and boots with the GPU driver turned off on purpose (e.g. `nomodeset`).
- Greenboot only counts boots once a check has failed. A boot that locks up before the checks run (e.g. an early kernel hang) is rebooted by the watchdog but doesn't start the count, so it won't roll back. Pick the previous image in the boot menu.

> [!NOTE]
> The GPU check also fails without an update. Greenboot then reboots up to three times, stops, and leaves a message at login. See why with `journalctl -b -u greenboot-healthcheck`.

| To | Run |
| --- | --- |
| Check this boot | `ujust bc250-health-check status` |
| Turn the BC-250 check off or on (Bazzite's keep running) | `ujust bc250-health-check disable` / `enable` |

## HDMI-CEC through a DisplayPort adapter

The BC-250 only has DisplayPort, so CEC needs a DisplayPort to HDMI adapter that passes it through. Then the GPU offers `/dev/cec0` on `DP-1`, and Valve's `cecd` can switch the TV to the BC-250, let the TV remote control Steam, and enable Steam's HDMI-CEC settings. Bazzite leaves it off.

When the image finds a CEC device on the GPU, it turns CEC on once, like `ujust cec-mode native` (a later `ujust cec-mode dgpu` stays as you set it):

| Service | Does |
| --- | --- |
| `bc250-cec-setup.service` | At boot: sets Bazzite's CEC mode to native, turns off its older libcec services |
| `bc250-cec.service` | At login: turns on `cecd` |
| `bc250-cec-hotplug.service` | When the CEC device appears later: sets CEC up and switches the TV to the BC-250 |

**TV not switching at boot:** `cecd` wakes the TV as Game Mode or the desktop sets the screen mode. The DisplayPort link drops briefly, the messages are lost, and `cecd` doesn't retry. The image asks `cecd` again about 10 seconds into the session, up to four times, unless you turned waking off in Steam's HDMI-CEC settings.

**TV off at power-on:** the CEC device only appears once the GPU sees the TV, so it can't be woken. Turn it on with its own remote; the hotplug service then takes over and the TV remote controls Steam.

| To | Run |
| --- | --- |
| Check | `ujust bc250-cec status` |
| Turn off (`cecd` off, Bazzite's CEC defaults, stays off) | `ujust bc250-cec disable` |
| Turn on (set up and switch the TV) | `ujust bc250-cec enable` |

## Game Mode waits for a display

**Problem:** with no display at power-on (TV off at the wall, cable unplugged), connecting it later gives a black screen with the backlight on. Steam runs, but the first Game Mode start after the board sets up the display doesn't reach the TV. Only restarting Game Mode helps, not turning the TV off and on or switching inputs.

**Fix:** at boot, Game Mode waits until a display is connected, then 5 seconds for it to settle, and sets the display up once with a short gamescope run before starting. Steam then appears first time.

- Until a display connects, nothing shows, same as before.
- A TV in standby that still reports as connected isn't held back.
- The desktop isn't affected; GNOME and KDE handle late displays.

| To | Run |
| --- | --- |
| Check | `ujust bc250-display status` |
| Turn off (needed to stream without a display, e.g. Steam Remote Play or Sunshine) or on | `ujust bc250-display disable` / `enable` |

With it on, a board without a display never starts Game Mode.

## Real readings in the performance overlay

The Steam performance overlay is MangoHud. Stock MangoHud shows wrong values on a BC-250. The image rebuilds Bazzite's own MangoHud package with [`mangohud-bc250.patch`](../files/scripts/patches/mangohud-bc250.patch), the way Bazzite adds its own patches. It keeps Bazzite's look and levels, and changes nothing on other hardware.

| Reading | Stock MangoHud | Patched |
| --- | --- | --- |
| CPU and GPU watts | GPU firmware figures, wrong (about 5 W and 1 W in a game) | The [VRM sensors](#vrm-sensors), averaged over about 1 second |
| CPU temperature | GPU firmware figure, wrong (about 5 °C) | The CPU's own `k10temp` sensor |
| GPU temperature | GPU firmware figure, a few degrees low | The GPU's edge sensor, as `sensors` shows it |
| GPU clock | Hidden | Shown, from the driver's `sclk` sensor, which matches the GPU firmware |
| VRAM clock | Wrong, always 450 MHz | Hidden |
| GPU power limit | Shows 0 W | Hidden |
| GPU voltage (level 4) | Hidden | Shown: the driver's set voltage, which the VRM confirms |
| Junction, VRAM and RAM temperature | 0 °C, no sensors | Hidden, as on the Steam Deck |
| Fan speed (level 4) | Hidden | The board fan from the [Nuvoton sensor](#temperature-sensors-and-fan-control) |
| Network (level 4) | Every interface, also Podman's virtual ones | Only the network cards |

Check it with `ujust bc250-mangohud status`.

If a new MangoHud doesn't fit the patch, the image keeps stock MangoHud and `ujust bc250-check` warns until the patch is updated.

## Sleep and suspend turned off

The BC-250 only has `s2idle`, and only the power button wakes it: a keyboard, a controller or a timer doesn't, so after sitting idle it looks dead. So the image:

- disallows suspend and hibernate, so desktops hide them;
- masks the sleep targets, which also stops Game Mode's idle suspend;
- ignores the suspend and hibernate keys (the power button works as before).

| To | Run |
| --- | --- |
| Check | `ujust bc250-no-sleep status` |
| Allow sleep, woken with the power button, then reboot | `ujust bc250-no-sleep disable` |
| Block sleep again | `ujust bc250-no-sleep enable` |

With sleep allowed, the image makes a sleep and a wake work, tested on 22-12-2026 ([sleep investigation](current-work.md#sleep-investigation)):

| Step | What the image does |
| --- | --- |
| Going to sleep | Pauses the [hardware watchdog](#hardware-watchdog), which otherwise resets a sleeping board after at most 60 seconds. The TV goes to standby over [HDMI-CEC](#hdmi-cec-through-a-displayport-adapter) |
| Waking | Arms the watchdog again, asks the TV to switch back to the BC-250, and sets the display up again, without which the TV stays black |

Sleep stays off by default for two reasons:

- only the power button wakes the board. A Bluetooth controller and the TV remote were tried and don't;
- a wake that hangs isn't recovered, because the watchdog is paused. That happened once in seven sleeps, with extra wake sources switched on for a test;
- it saves little power. This BIOS isn't set up for `s2idle`, so the hardware stays powered: after 14 minutes asleep the board was as warm as when idle, and the fan keeps the speed it had.
