# Included fixes

Every image adds the same BC-250 fixes on top of Bazzite `stable`. Each section says what the fix does, how to check it after installing, and how to change it.

Fixes are evaluated one at a time against the [AMD BC-250 guide](https://elektricm.github.io/amd-bc250-docs/) and the community setup toolkits before they are added.

## Check everything at once

```bash
ujust bc250-check
```

It checks every fix below and prints one line each: `OK`, `OFF` for a fix you turned off with its `ujust` command, `WARN`, or `FAIL`. It also checks that you're on the signed BC-250 image and that Secure Boot is off. It warns when the VRAM split is under 4 GB, and when Game Mode crashed in this boot or the previous one because the fixed VRAM was full. The sections below explain each fix and how to check it by hand.

## GPU frequency scaling

The BC-250 GPU doesn't scale its clocks with stock AMD power management. The image installs and enables [`cyan-skillfish-governor-smu`](https://github.com/filippor/cyan-skillfish-governor). Its default `fix-metrics` setting also fixes the MangoHud/radeontop `655%` GPU usage reading.

Check the service and the GPU frequency table:

```bash
systemctl status cyan-skillfish-governor-smu --no-pager
for f in /sys/class/drm/card*/device/pp_dpm_sclk; do echo "$f"; cat "$f"; done
```

The BC-250 GPU can appear as `card0` or `card1`, so the loop checks both. MangoHud/radeontop should show normal GPU usage instead of `655%`.

The governor's settings are in `/etc/cyan-skillfish-governor-smu/config.toml`. Restart the service after editing it:

```bash
sudo systemctl restart cyan-skillfish-governor-smu
```

Turn the governor off, or back on. Both apply straight away. With it off, GPU clocks no longer scale with load:

```bash
ujust bc250-governor disable
ujust bc250-governor enable
```

## Temperature sensors and fan control

The board's Nuvoton NCT6686D chip needs the `nct6687` driver for fan control. Bazzite already ships that driver. The image loads it with `force=1` and blocks the older read-only `nct6683` driver, because loading both conflicts.

Check that there is one `nct6686-isa-0a20` block with named labels such as `CPU Fan` and `VRM MOS`, and that only `nct6687` is loaded:

```bash
sensors
lsmod | grep nct66
```

For fan curves, install CoolerControl:

```bash
ujust install-coolercontrol
```

## VRM sensors

The image includes the [`bc250_vrm`](https://github.com/Hexxeh/bc250-vrm-dkms) driver, built for the image's kernel, and it loads automatically on a BC-250. It reads the board's power controller and adds the 12 V input voltage, CPU and GPU voltage, current and power, and the CPU and GPU VRM temperatures to `sensors`, CoolerControl and MangoHud. That helps when chasing crashes, reboots or PSU limits.

It adds to `nct6687` rather than replacing it: `nct6687` keeps the fans, and the two drivers use separate ports on the chip. Check it:

```bash
ujust bc250-vrm status
```

If it causes problems on your board, turn it off, and back on later:

```bash
ujust bc250-vrm disable
ujust bc250-vrm enable
```

The driver is built by this repository, not signed by Universal Blue, so it only loads with Secure Boot turned off. The [BC-250 guide](https://elektricm.github.io/amd-bc250-docs/troubleshooting/boot/#secure-boot) already recommends that.

## CPU power management (ACPI fix)

The stock firmware's CPU idle table never loads, and it doesn't publish CPU frequency steps at all. The image builds the ACPI tables from [`e-tho/bc250-acpi-fix`](https://github.com/e-tho/bc250-acpi-fix) v1.1.1 into its initramfs. They add the idle states POLL, C1 and C2, and eight frequency steps from 800 MHz to 3.2 GHz, which lowers idle power and heat. GRUB and `/boot` are not changed.

Check that all three tables load, and that the frequency steps and idle states are there:

```bash
sudo dmesg | grep -iE 'ACPI.*(SSDT|Table Upgrade)'
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_available_frequencies
cat /sys/devices/system/cpu/cpu0/cpuidle/state*/name
```

If tables fail to load as duplicates, an older manual ACPI fix or the BIOS is loading them too. See [Coming from manual fixes](install.md#coming-from-manual-fixes).

## Kernel arguments applied on first boot

The image sets three kernel arguments: `amd_iommu=off`, `mitigations=off` and `ttm.pages_limit=3014656`. Each is explained in its own section below.

bootc applies an image's kernel arguments, but `rpm-ostree rebase` doesn't. So the image also runs `bc250-hardware-setup.service` at boot, the same way Bazzite applies its own hardware fixes. It adds any argument that is missing, shows "Preparing BC-250" on the boot screen and reboots once. After that it does nothing until a later image adds a new argument.

It leaves your choices alone:

- If you already set an argument to another value, for example your own `ttm.pages_limit`, it keeps yours.
- If you remove an argument after it was added, it isn't added back.

Check which arguments are active:

```bash
ujust bc250-kargs status
```

Turn them all off, or back on. Both need a reboot:

```bash
ujust bc250-kargs disable
ujust bc250-kargs enable
```

To turn off just one, remove it with `rpm-ostree kargs --delete-if-present=<argument>` and reboot. The sections below show the command for each. `ujust bc250-check` then shows it as `OFF`.

## IOMMU turned off (backup)

IOMMU on the BC-250 causes crashes and boot hangs, and it should be disabled in the BIOS. As a backup in case the BIOS setting is missed or lost after a CMOS clear, the image also sets the `amd_iommu=off` kernel argument.

Check that it's active:

```bash
grep -o amd_iommu=off /proc/cmdline
```

To remove it:

```bash
rpm-ostree kargs --delete-if-present=amd_iommu=off
systemctl reboot
```

## CPU mitigations turned off

The image sets the `mitigations=off` kernel argument. It turns off the kernel's protections against CPU side-channel attacks such as Spectre, Retbleed and Inception, which cost CPU performance on Zen 2. The BC-250 is a single-user gaming box, so the image trades that protection for speed.

> [!WARNING]
> With mitigations off, code running on the board can more easily read memory it shouldn't, for example from a malicious website or game. If you browse the web or run untrusted software on the board, consider turning them back on.

Check that it's active:

```bash
grep -o mitigations=off /proc/cmdline
grep . /sys/devices/system/cpu/vulnerabilities/*
```

To turn mitigations back on, remove it and reboot. It isn't added back:

```bash
rpm-ostree kargs --delete-if-present=mitigations=off
systemctl reboot
```

## VRAM split set on first boot

The BC-250's 16 GB is split between RAM and a fixed minimum of VRAM. The stock BIOS reserves 8 GB as VRAM, which normal programs can never use. On top of the fixed split, the GPU borrows more memory as games need it, up to the [higher VRAM ceiling](#higher-vram-ceiling), and gives it back when they close. The split can only change with a reboot.

The image uses a 6144 MB (6 GB) split, which leaves about 9.4 GB of RAM for the system.

Where the 6 GB comes from:

- The [BC-250 guide's VRAM page](https://elektricm.github.io/amd-bc250-docs/bios/vram/#what-vram-split-is-best) generally suggests 256 or 512 MB together with the [higher VRAM ceiling](#higher-vram-ceiling), because that leaves the most RAM for the system.
- The same page, under [A second crash mechanism the kernel parameter does not fix](https://elektricm.github.io/amd-bc250-docs/bios/vram/#a-second-crash-mechanism-the-kernel-parameter-does-not-fix), describes Cyberpunk 2077 crashing Game Mode on a 512 MB split with `Failed to pin framebuffer`. The higher ceiling doesn't help with that. The fix it gives is a larger split: "6 GB (`UMA_SIZE 6144`) resolved it and the crash never returned". That result comes from one tester on one board.
- On a BC-250 running these images, Hogwarts Legacy crashed the same way at 512 MB, also with the [RADV unified heap](#radv-unified-memory-heap-is-left-off) off, and runs at 6 GB.

> [!WARNING]
> Hogwarts Legacy doesn't work on a 512 MB split. The screen's framebuffer has to fit in the fixed VRAM, and the game fills it, so Game Mode aborts with `Failed to pin framebuffer` in the journal. With 6 GB it runs.

On its first boot, the image sets the split to 6144 MB with [bc250_memcfg](https://github.com/fanoush/bc250_memcfg), which works with the stock P3.00 and P5.00 BIOS, so no BIOS flash is needed for this. The split is stored in CMOS and takes effect after the reboot that the first boot does anyway.

A CMOS clear, for example after a BIOS flash or when the battery is removed, resets the split. The image notices at the next boot, sets your split again and reboots once.

It leaves the split alone if:

- it's already the split you chose;
- the memory settings in CMOS don't look valid, so writing them could stop the board from booting;
- Secure Boot is on, in which case it tries again on the next boot.

If setting the split doesn't take effect, usually because a modded BIOS has its own VRAM setting that wins, it stops trying after two attempts. `ujust bc250-check` then shows it as failed.

Check the split. "Active" is the current one, "Chosen" the one the image keeps, "Stored in CMOS" the one used at the next boot:

```bash
ujust bc250-vram status
```

Choose another split, in MB, and reboot. `recommended` chooses 6144 MB. The BC-250 doesn't boot with a 2048 MB split, so that one is refused:

```bash
ujust bc250-vram 512
ujust bc250-vram recommended
systemctl reboot
```

Boards set up with an earlier image keep the 512 MB split they got then. Switch them with `ujust bc250-vram recommended`.

Games that crash out of Game Mode with `Failed to pin framebuffer` in the journal need a larger split. See [A second crash mechanism](https://elektricm.github.io/amd-bc250-docs/bios/vram/#a-second-crash-mechanism-the-kernel-parameter-does-not-fix) in the guide.

### Setting the split in the BIOS menu instead

A modded BIOS, such as the P3.00 Chipset Menu or MeiMeiDXE BIOS, has its own VRAM setting under Chipset > GFX Configuration. To use that instead, tell the image to leave the split alone:

```bash
ujust bc250-vram bios
```

To hand it back to the image, choose a split again, for example with `ujust bc250-vram recommended`.

If `ujust bc250-vram` says the memory settings in CMOS don't look valid, with the signature `CMOS_BAD_ERROR_CODE`, your BIOS doesn't use the CMOS memory settings. This happens with modded BIOSes whose VRAM menu is in use, such as MeiMeiDXE. The image then never writes CMOS. Set the split in the BIOS menu and run `ujust bc250-vram bios`.

## Higher VRAM ceiling

The BC-250 shares its 16 GB between the CPU and the GPU. The BIOS VRAM split only sets the minimum VRAM; the GPU borrows more from RAM as games need it. By default the kernel lets it borrow about half of the RAM outside the split: about 8.25 GB of VRAM in total on a 512 MB split, and about 11 GB on a 6 GB split. On a small split, games set to use 8 GB or more of VRAM then crash.

The image sets `ttm.pages_limit=3014656`, which lets the GPU borrow up to 11.5 GB of RAM (3014656 pages of 4 KB) on top of the split. On a 512 MB split that's 12 GB of VRAM in total, the value the BC-250 guide uses in its Bazzite command. On the image's 6 GB split, the limit is more than the 9.4 GB of RAM outside the split, so the GPU may borrow all of it if a game asks for that much. Unlike a fixed split, borrowed memory goes back to normal RAM when the game closes. See [Solving crashes with 512 MB VRAM split](https://elektricm.github.io/amd-bc250-docs/bios/vram/#solving-crashes-with-512mb-vram-split) in the BC-250 guide.

Check that it's active:

```bash
grep -o 'ttm.pages_limit=[0-9]*' /proc/cmdline
```

To use a different ceiling, replace the value. The formula is GB × 262144, so 10 GB is `2621440`:

```bash
rpm-ostree kargs --replace=ttm.pages_limit=2621440
systemctl reboot
```

This doesn't fix every crash on a 512 MB split. If the journal shows `Failed to pin framebuffer with error -12` followed by gamescope aborting, the game filled the small fixed VRAM carve that the screen's framebuffers need. A larger VRAM split avoids that. See [A second crash mechanism](https://elektricm.github.io/amd-bc250-docs/bios/vram/#a-second-crash-mechanism-the-kernel-parameter-does-not-fix) in the guide.

## RADV unified memory heap is left off

On an APU like the BC-250, RADV reports the shared memory as two heaps: the fixed VRAM, and the system memory the GPU can borrow. The `radv_enable_unified_heap_on_apu` option reports one heap with all of the memory instead. The [BC-250 guide suggests it](https://elektricm.github.io/amd-bc250-docs/drivers/radv/#memory-management) for out-of-memory crashes on a small VRAM split. The image leaves it off, as Mesa does, and has no switch for it. Bazzite turns it on only for Red Dead Redemption 2.

> [!WARNING]
> Hogwarts Legacy doesn't start with the unified heap on. In that mode every memory type is marked as GPU memory and none is cached for the CPU, so the game's DirectX 12 layer (vkd3d-proton) can't find the memory it asks for and the game reports "out of video memory".

## zswap with a swap file

The CPU and GPU share the same memory, and the GPU's dynamic VRAM comes out of it. Bazzite's ZRAM, swap compressed into RAM, can grow to half the RAM and then competes with the GPU, which the BC-250 guide links to hangs. Heavy loads, such as shader compilation that briefly needs more memory than the board has, make it worse.

The image replaces ZRAM with zswap and a swap file on disk. zswap keeps a compressed cache in RAM, capped at 25%, and moves the least-used pages to the swap file when the cache is full. Memory pressure then ends in slower disk swapping instead of a hang. This is what the community toolkits set up.

`bc250-zswap-setup.service` sets it up at boot:

- it creates the swap file at `/var/swap/swapfile` on its own Btrfs subvolume and adds it to `/etc/fstab`;
- it sizes the swap file to the drive, and resizes it at boot when the right size changes;
- it turns ZRAM off and zswap on, with lz4 compression and a 25% cap, through config files only, with no kernel arguments;
- it sets `vm.swappiness` to 120. Bazzite's 180 suits ZRAM, but pushes too much to disk with a swap file.

The size depends on the size of the drive `/var` is on:

| Drive | Swap file |
|---|---|
| Under 100 GB | 4 GB |
| 100 to 200 GB, such as a 128 GB drive | 8 GB |
| 200 to 400 GB, such as a 256 GB drive | 16 GB |
| 400 GB or more, such as a 512 GB or 1 TB drive | 32 GB |

The larger sizes follow [NexGen-3D-Printing/SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine), whose setup scripts create a 32 GB swap file for large drives and 16 GB for small ones.

The swap file never takes more than a quarter of the free space, counting the space the swap file already uses. On a nearly full drive it halves the size until it fits, down to 1 GB. If the drive fills up, the next boot shrinks the swap file, and it grows back when space is freed.

If `/var` isn't on Btrfs, or even 1 GB doesn't fit, it skips the setup and keeps ZRAM. It tries again at the next boot.

Check it. The swap file should be listed, ZRAM gone and zswap enabled:

```bash
ujust bc250-zswap status
```

To choose a fixed size instead, give it as the second argument. It needs twice that size free, and it's applied right away if the swap file isn't in use, otherwise at the next boot. `auto` goes back to sizing by the drive:

```bash
ujust bc250-zswap enable 12G
ujust bc250-zswap enable auto
```

### Turning it off

This removes the swap file and the settings, and stays off. Reboot to bring ZRAM back:

```bash
ujust bc250-zswap disable
systemctl reboot
```

With zswap off, ZRAM is capped at a quarter of the RAM, about 2.4 GB on the 6 GB split, instead of Bazzite's half. To change that, add your own setting in `/etc`. Files there with a later name win:

```bash
sudo mkdir -p /etc/systemd/zram-generator.conf.d
printf '[zram0]\nzram-size = ram / 2\n' | sudo tee /etc/systemd/zram-generator.conf.d/90-local.conf
systemctl reboot
```

## Hardware watchdog

The BC-250 can lock up hard: the screen freezes, the journal stops mid-second, and the board stays dead until someone power-cycles it. The image arms the chip's SP5100 TCO hardware watchdog, so a lockup turns into an automatic reboot after 60 seconds. This is the setup from [bc250-buddy](https://github.com/samedayhurt/bc250-buddy).

- `bc250-watchdog.service` loads the `sp5100_tco` driver. Bazzite's Deck images block that driver by default, which was meant for the Steam Deck.
- A systemd setting makes systemd ping the watchdog, with a 60-second timeout.

The watchdog only helps when the system hangs. If the power supply or the VRM trips, the board is off and no software can bring it back.

Check it. `Runtime watchdog` should be `1min` and the device `SP5100 TCO timer`:

```bash
ujust bc250-watchdog status
```

Turn it off, or back on. Both apply straight away:

```bash
ujust bc250-watchdog disable
ujust bc250-watchdog enable
```

Bazzite's own `ujust configure-watchdog disable` also keeps the image from loading the driver.

## Rollback after a bad update

Bazzite runs [greenboot](https://github.com/fedora-iot/greenboot-rs) at every boot, about 20 seconds in. It runs a set of health checks, and if a required check fails it reboots and tries again, up to three times. If the boots that fail follow an update, it then rolls back to the image you had before.

The checks that run:

- **BC-250 GPU check**, added by the image: see below.
- **Watchdog check**, from Bazzite: a boot that the [hardware watchdog](#hardware-watchdog) caused within an hour of an update fails. A lockup right after an update then counts against the update.
- Bazzite turns off greenboot's other two checks, which test that the update servers can be reached, so a boot without internet doesn't count as failed.

Greenboot only counts boots once a check has failed. A boot that locks up before the checks run, for example a kernel that hangs early, is rebooted by the watchdog but doesn't start the count, so it won't roll back on its own. Pick the previous image in the boot menu instead.

The image adds a BC-250 check: the `amdgpu` driver has to be running the GPU within three minutes of the health checks starting. It usually is within 10 seconds of power-on, so the margin is large. A new kernel that breaks the BC-250's GPU is the most likely way an update goes wrong on this board. The check sits in `/usr/lib/greenboot/check/required.d/50_bc250_gpu.sh`. It skips boards that aren't a BC-250, and boots where you turned the GPU driver off on purpose, for example with `nomodeset`.

> [!NOTE]
> The check doesn't need an update to fail. If the GPU driver doesn't start on a normal boot, greenboot still reboots up to three times. With no update to roll back, it then stops and leaves a message at login. Check `journalctl -b -u greenboot-healthcheck` to see why.

Check the result of this boot:

```bash
ujust bc250-health-check status
```

Turn the BC-250 check off, or back on. Bazzite's own health checks keep running:

```bash
ujust bc250-health-check disable
ujust bc250-health-check enable
```

## HDMI-CEC through a DisplayPort adapter

The BC-250 only has DisplayPort, so HDMI-CEC needs a DisplayPort to HDMI adapter that passes CEC through. With such an adapter the GPU driver offers a CEC device, `/dev/cec0` on `DP-1`. Bazzite can then use Valve's `cecd` to switch the TV to the BC-250, let the TV remote control Steam, and use Steam's HDMI-CEC settings. Bazzite leaves it off by default.

When the image finds a CEC device on the GPU, it turns CEC on for you, the same way `ujust cec-mode native` does. It does this once, so a later `ujust cec-mode dgpu` stays as you set it:

- `bc250-cec-setup.service` sets Bazzite's CEC mode to native at boot and turns off Bazzite's older libcec services;
- `bc250-cec.service` turns on Valve's `cecd` when you log in.

It also fixes the TV not switching to the BC-250 at boot. `cecd` wakes the TV as soon as it starts, at the moment Game Mode or the desktop sets the screen mode. The DisplayPort link briefly drops for that, the CEC messages get lost, and `cecd` doesn't try again. The service asks `cecd` to wake the TV again about 10 seconds after the session starts, and tries up to four times. It doesn't wake the TV if you turned that off in Steam's HDMI-CEC settings.

The CEC device only appears once the GPU has seen the TV. If the TV was off when the board started, there's no CEC device at boot, so the TV can't be woken. Turn the TV on with its own remote: when the CEC device appears, `bc250-cec-hotplug.service` sets CEC up, switches the TV to the BC-250, and the TV remote controls Steam from then on.

Check it:

```bash
ujust bc250-cec status
```

Turn it off, or back on. `disable` turns `cecd` off, puts Bazzite's CEC settings back to their defaults and stays off; `enable` sets it up again and switches the TV to the BC-250:

```bash
ujust bc250-cec disable
ujust bc250-cec enable
```

## Game Mode waits for a display

If no display is connected when the board powers on, for example when the TV is off at the wall or the cable is unplugged, the TV shows a black screen with the backlight on once you connect it. Steam is running, but the first Game Mode start after the board sets up the display itself doesn't reach the TV. Turning the TV off and on, or switching inputs, doesn't fix it. Only restarting Game Mode does.

The image holds Game Mode back at boot until a display is connected and waits 5 seconds for it to settle. It then sets up the display once with a short gamescope run before starting Game Mode, so Steam shows up on the TV the first time. Until then the board shows nothing, which is the same as before, because there is no display yet. A TV in standby that still shows up as connected isn't held back. The desktop isn't affected: GNOME and KDE handle a display that's connected later.

Check it:

```bash
ujust bc250-display status
```

A board without a display never starts Game Mode while this is on. Turn it off if you stream from the board without a display connected, for example with Steam Remote Play or Sunshine, and back on:

```bash
ujust bc250-display disable
ujust bc250-display enable
```

## Sleep and suspend turned off

The BC-250 can only use `s2idle`, and it often doesn't wake up from it. After sitting idle the box then looks dead until it's power-cycled. The image turns sleep off:

- Suspend and hibernate are not allowed, so desktops hide those options.
- The sleep targets are masked, which also stops Steam Game Mode's own idle suspend.
- The suspend and hibernate keys are ignored. The power button works as before.

Check that sleep is blocked:

```bash
ujust bc250-no-sleep status
```

If a future BIOS or kernel makes resume reliable on your board, turn the fix off to allow sleep again, and reboot. `enable` blocks sleep again:

```bash
ujust bc250-no-sleep disable
systemctl reboot
```
