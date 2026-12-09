# Included fixes

Every image adds the same BC-250 fixes on top of Bazzite `stable`. Each section says what the fix does, how to check it after installing, and how to change it.

Fixes are evaluated one at a time against the [AMD BC-250 guide](https://elektricm.github.io/amd-bc250-docs/) and the community setup toolkits before they are added.

## Check the image

```bash
rpm-ostree status
```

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

## CPU power management (ACPI fix)

The stock firmware's CPU idle table never loads, and it doesn't publish CPU frequency steps at all. The image builds the ACPI tables from [`e-tho/bc250-acpi-fix`](https://github.com/e-tho/bc250-acpi-fix) v1.1.1 into its initramfs. They add the idle states POLL, C1 and C2, and eight frequency steps from 800 MHz to 3.2 GHz, which lowers idle power and heat. GRUB and `/boot` are not changed.

Check that all three tables load, and that the frequency steps and idle states are there:

```bash
sudo dmesg | grep -iE 'ACPI.*(SSDT|Table Upgrade)'
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_available_frequencies
cat /sys/devices/system/cpu/cpu0/cpuidle/state*/name
```

If tables fail to load as duplicates, an older manual ACPI fix or the BIOS is loading them too. See [Coming from manual fixes](install.md#coming-from-manual-fixes).

## Sleep and suspend turned off

The BC-250 can only use `s2idle`, and it often doesn't wake up from it. After sitting idle the box then looks dead until it's power-cycled. The image turns sleep off:

- Suspend and hibernate are not allowed, so desktops hide those options.
- The sleep targets are masked, which also stops Steam Game Mode's own idle suspend.
- The suspend and hibernate keys are ignored. The power button works as before.

Check that sleep is disabled:

```bash
systemctl status suspend.target --no-pager
```

If a future BIOS or kernel makes resume reliable on your board, you can turn sleep back on:

```bash
sudo systemctl unmask sleep.target suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target
sudo mkdir -p /etc/systemd/sleep.conf.d
printf '[Sleep]\nAllowSuspend=yes\n' | sudo tee /etc/systemd/sleep.conf.d/bc250-allow-sleep.conf
systemctl reboot
```
