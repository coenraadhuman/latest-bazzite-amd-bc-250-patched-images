# Current work: Game Mode control like a Steam Deck

Goal: control the BC-250 from Game Mode the way a Steam Deck is controlled, through Bazzite's `steamos-manager` and the GPU governor. Part of the [end goal](../README.md).

## Where things stand (22-12-2026)

| Item | State |
| --- | --- |
| Test board | `BC250_3.00_CHIPSETMENU.ROM` ([BIOS](bios.md)), 6 cores, 6 GB VRAM set in the BIOS, `ujust bc250-check` all OK |
| False GPU readings | Solved: MeiMeiDXE caused them. On CHIPSETMENU `pp_dpm_sclk` reads 1000/1500/2000 MHz, `OD_VDDC` 799 mV |
| Game Mode GPU controls | Step 1 done and in the images: they work through the governor, 1000 to 2000 MHz. Why they failed before is below |
| Governor fork | [coenraadhuman/cyan-skillfish-governor](https://github.com/coenraadhuman/cyan-skillfish-governor), branch `smu`, nine commits ahead of filippor's `34cea69`: the Game Mode interface with the safe range, the first-write fix from filippor's open pull request 38, three loop fixes, the saved Game Mode state, the restart-after-crash fix with a stray NUL byte removed, and the D-Bus start retry. Offered upstream: the safe range as [pull request 39](https://github.com/filippor/cyan-skillfish-governor/pull/39), the three loop fixes as [pull request 40](https://github.com/filippor/cyan-skillfish-governor/pull/40), the restart-after-crash fix as [pull request 41](https://github.com/filippor/cyan-skillfish-governor/pull/41). filippor's last activity was 04-11-2026 |
| Governor D-Bus calls | Tested on the board, all work as a normal user. See [governor D-Bus tests](#governor-d-bus-tests) |
| Step 1 design | Done: no `steamos-manager` fork needed. See [design for step 1](#design-for-step-1) |
| Overlay readings | Step 3 done and in the images |
| Sleep | Works when allowed, tested on 22-12-2026: wakes on the power button only and saves little power, so it stays off by default. See [sleep investigation](#sleep-investigation) |

## Game Mode GPU controls fail

Before step 1, tested on the board with `steamosctl`, then restored to `auto`:

| Call | Result |
| --- | --- |
| `steamosctl set-gpu-performance-level manual` | Kernel: `Failed to set performance level 2`; `Invalid argument (os error 22)` |
| `steamosctl set-manual-gpu-clock 1500` | `Invalid argument (os error 22)` |

Why:

| Part | Behaviour |
| --- | --- |
| `steamos-manager` (`gpu.rs`) | Writes `s 0 <MHz>`, `s 1 <MHz>`, `c` to `pp_od_clk_voltage` |
| Kernel `cyan_skillfish_ppt.c` | Accepts only `vc 0 <MHz> <mV>`, `r` and `c`, 1000 to 2000 MHz and 700 to 1129 mV. Anything else returns `EOPNOTSUPP`. Has no manual performance level |
| Governor | Sets clocks through the SMU and never reads `power_dpm_force_performance_level`, so it would override a manual clock anyway |

## Sources

| What | Where |
| --- | --- |
| Bazzite's `steamos-manager` | Package `steamos-manager-powerstation` `0~20261031.git051c074`, from [OpenGamingCollective/steamos-manager](https://github.com/OpenGamingCollective/steamos-manager) branch `dev`, commit `051c074` |
| BC-250 profile | `data/devices/bc-250.toml`, added by Vicki Pfau (Valve) in `a8bfd2b` on 13-07-2026: DMI match, `[gpu_performance] driver = "amdgpu"` only |
| Device config options | `steamos-manager/src/hardware.rs` `DeviceConfig`: `gpu_performance` (`driver`: amdgpu, intel, devfreq, none; `clocks` min/max; `limits`), `performance_profile` (`driver`: power_station, acpi, custom with per-profile `cpufreq` ranges and `gpu_performance_level`), `tdp_limit` (`method`: amdgpu_hwmon, firmware_attribute, remote_interface, power_station, none), `fan_speed`, `gpu_power_profile`, `cec_hw` |
| Fan control toggle | Global `platform.toml` `[fan_control] systemd = "jupiter-fan-control.service"`, the Steam Deck's. Not per device |
| Governor D-Bus | `com.cyanskillfish.Governor`, in `src/dbus.rs`. `PerformanceMode`: `SetFixedFrequency`, `SetRange`, `SetLoadTarget`, `SetTemperatureThresholds`, `SetParameters`, property `Enabled`. `Range`: properties `Min`, `Max`. `TestMode` is root only. Any user may call `PerformanceMode` |
| Remote interfaces | `steamos-manager` README, "Interoperability". A daemon on the system bus can provide `GpuPerformanceLevel1` (and `FanControl1`, `PerformanceProfile1`, `TdpLimit1` and others). Config: a TOML file in `/usr/share/steamos-manager/remotes.d` or `/etc/steamos-manager/remotes.d`, section `[GpuPerformanceLevel1]`, keys `bus_name`, `object_path`. Only fills a gap: used only when the device has no native driver for that interface |
| `GpuPerformanceLevel1` | `data/interfaces/com.steampowered.SteamOSManager1.xml`: `AvailableGpuPerformanceLevels` (`as`), `GpuPerformanceLevel` (`s`, read/write), `ManualGpuClock` (`u`, read/write), `ManualGpuClockMin` (`u`), `ManualGpuClockMax` (`u`). Property changes reach Steam through the remote's `PropertiesChanged` signals |
| Device configs | Read only from `/usr/share/steamos-manager/devices`. No `/etc` override |

## Governor D-Bus tests

Tested on 15-12-2026 with `busctl --system` as user `coen`, reading `freq1_input` and `in0_input` from the `amdgpu` hwmon. Ended on `SetRange 0 0`, back at 1000 MHz and 799 mV.

| Call | Result |
| --- | --- |
| Start | `Enabled` false, range 1000 to 1850, 1000 MHz, 799 mV |
| `SetFixedFrequency 1500` | `Enabled` true, 1500 MHz, 893 mV |
| `SetFixedFrequency 1200` | 1200 MHz, 843 mV. Clocks between the DPM levels work |
| `SetFixedFrequency 2000` | 2000 MHz, 949 mV |
| `SetFixedFrequency 750` and `500` | 750 MHz at 749 mV, 500 MHz at 699 mV. Lower than the kernel's 1000 MHz floor |
| `SetFixedFrequency 400` and `2100` | Refused: `out of allowed range 500..=2000 MHz`. Clock unchanged |
| `SetRange 1200 1600` | `Enabled` false, scales within 1200 to 1600 |
| `SetRange 1600 1200` | Refused: `min 1600 > max 1200` |
| `SetRange 0 0` | Back to the config range 1000 to 1850, scales down to 1000 MHz within about 5 s |
| `Enabled` true | Pins to the allowed maximum, 2000 MHz |
| `Enabled` false | Back to the config range |

| Finding | Note |
| --- | --- |
| `Enabled` means "pinned" | True for a fixed clock or performance mode, false while scaling. Not "governor on" |
| Kernel shows the clock | `pp_dpm_sclk` level 1 shows the governor's clock. `power_dpm_force_performance_level` stays `auto` |
| State is in memory | A governor restart returns to the config range |
| Allowed range | 500 to 2000 MHz from the `safe-points`. The config range 1000 to 1850 is only the default for scaling. 500 MHz is not safe under load, see [step 1 progress](#step-1-progress) |

## Design for step 1

The governor provides `GpuPerformanceLevel1` itself as a `steamos-manager` remote interface. `steamos-manager` relays it to Steam. No `steamos-manager` code changes.

| Part | Change | Where | Upstream later |
| --- | --- | --- | --- |
| Governor | New interface `com.steampowered.SteamOSManager1.GpuPerformanceLevel1` at `/com/cyanskillfish/Governor/SteamOSManager`, in a new `src/steamos.rs` | Governor fork | filippor |
| Governor | Config switch `[dbus] steamos-manager = true`. When false, the interface is not served | Governor fork | filippor |
| Remote config | `/etc/steamos-manager/remotes.d/cyan-skillfish-governor.toml`: `[GpuPerformanceLevel1]`, `bus_name = "com.cyanskillfish.Governor"`, `object_path = "/com/cyanskillfish/Governor/SteamOSManager"` | Image now, governor package later | filippor |
| Device profile | Build step changes `bc-250.toml` `[gpu_performance] driver` from `amdgpu` to `none`, so the remote is used. Fails the build if the line is missing | Image | OpenGamingCollective |
| Image | Build the governor from the fork instead of filippor's COPR | Image | |

How the governor answers:

| Property | Read | Write |
| --- | --- | --- |
| `AvailableGpuPerformanceLevels` | `auto`, `manual` | |
| `GpuPerformanceLevel` | `manual` when pinned (`Enabled` true), else `auto` | `auto`: as `SetRange 0 0`. `manual`: as `SetFixedFrequency` with the saved manual clock |
| `ManualGpuClock` | The saved manual clock, by default the config maximum (1850) | Saves the clock. If the level is `manual`, applies it at once. Out of range is refused |
| `ManualGpuClockMin`, `ManualGpuClockMax` | The config scaling minimum to the allowed maximum, 1000 to 2000 | |

| Detail | Choice |
| --- | --- |
| Signals | Emit `PropertiesChanged` for `GpuPerformanceLevel` and `ManualGpuClock` on every change, also from `PerformanceMode` calls and the `cyan-skillfish-performance-mode` wrapper, so Steam stays in step |
| Order of Steam's writes | Saving the clock and applying it only in `manual` works whether Steam sets the level or the clock first |
| D-Bus policy | No change. The existing policy already lets any user call the governor, and the `steamos-manager` user daemon runs as the logged-in user |
| Off switch | Delete the `remotes.d` file, or set `steamos-manager = false` in the governor config. Game Mode then hides the GPU controls instead of showing broken ones |
| Governor restart | Steam reads `auto` again. Steam reapplies per-game settings at game start |

Open choices:

| Choice | Recommended | Why |
| --- | --- | --- |
| Levels beyond `auto` and `manual` | Leave out `low` and `high` | Steam's GPU clock toggle only switches between `auto` and `manual` |
| Manual slider range | 1000 to 2000: the config scaling minimum to the allowed maximum | 500 MHz passed at idle but hung the GPU under game load, see [step 1 progress](#step-1-progress) |
| Code location | In the governor | It owns the state and already uses `zbus`. A separate bridge daemon adds a service and a second source of truth |

## Plan

One fix at a time, each tested on the board, on by default with an off switch.

| Step | Work | Where | Upstream later |
| --- | --- | --- | --- |
| 1 | The governor provides `GpuPerformanceLevel1` as a `steamos-manager` remote interface. See [design for step 1](#design-for-step-1) | Governor fork, image | filippor, OpenGamingCollective |
| 2 | Fan control toggle runs a BC-250 quiet fan curve on `nct6687` instead of `jupiter-fan-control`. The images are BC-250 only, so the image can override `platform.toml` | Image | Bazzite |
| 3 | MangoHud: check the GPU and VRAM clocks under load on CHIPSETMENU. If right, stop hiding them in [`mangohud-bc250.patch`](../files/scripts/patches/mangohud-bc250.patch) | Image | MangoHud |
| 4 | Performance profiles in Game Mode (for example Quiet, Balanced, Performance) with the `custom` driver | Image, `steamos-manager` | OpenGamingCollective |

## Step 1 progress

Governor fork, branch `smu`: `src/steamos.rs` (rules, 11 tests), `GpuPerformanceLevel1` in `src/dbus.rs`, `[dbus] steamos-manager` switch (2 tests). The open choices were taken as recommended.

Tested on the board on 15-12-2026 with a test binary in a `/usr` overlay, `bc-250.toml` set to `driver = "none"` and the `remotes.d` file:

| Check | Result |
| --- | --- |
| `steamos-manager` picks up the remote | `RemoteInterfaces` lists `GpuPerformanceLevel1` |
| Limits and levels | `steamosctl`: min 500 (now 1000, see below), max 2000, levels `auto` and `manual` |
| Clock set in `auto` | Saved, clock keeps scaling |
| `manual` | 1500 MHz at 893 mV, then a new clock 1200 MHz at 843 mV applies at once |
| 2100 MHz, level `high` | Refused with a clear error, nothing changes |
| `auto` | Back to scaling, down to 1000 MHz |
| `Enabled` set by the wrapper | Level reads `manual`, then `auto` |
| Reads right after a write | Correct |
| Governor signals | Every change signalled. Changes made by a property write are sent twice (zbus sends one, the watcher another), which does no harm |
| `steamos-manager` relayed signals | Some stale or missing. Its remote proxy caches properties, so the signal it sends straight after a write can carry the old value. Upstream fix: `CacheProperties::No` on the remote proxy in `steamos-manager-macros` |

Game Mode test, 15-12-2026, slider at its lowest while in a game:

| Time | Event |
| --- | --- |
| 15:53:49 to 15:53:54 | 2000, 1900, 1800 MHz under load: fine |
| 15:53:55 | 500 MHz at 699 mV. Steam wrote it 66 times while the slider moved |
| 15:54:15 | GPU page faults, then `ring gfx_0.0.0 timeout` and a ring reset about every 10 s as the game and Xwayland restarted |
| 15:56:58 | `gamescope-session-plus` exited. Kernel and SSH stayed up |

Fix in the governor fork: a safe range, from the higher of the lowest `safe-points` frequency and `frequency-range.min` up to the highest `safe-points` frequency, 1000 to 2000 MHz on the board. New `src/safe_range.rs`, 9 tests, 54 in total.

| Path | Before | Now |
| --- | --- | --- |
| `ManualGpuClock`, the Game Mode slider | Down to 500 | Down to 1000 |
| `SetFixedFrequency`, `--fixed-frequency` | Down to 500 | Down to 1000 |
| `SetRange`, `SetParameters`, `Range/Current` min and max | Down to 500, so `SetRange 0 500` capped the clock under load | Down to 1000 |
| `Enabled` true | Range 500 to 2000 | Safe range |
| Thermal throttling | Could step down to 500 under load | Stops at 1000 |
| `Range/Allowed` | 500 to 2000 | Safe range |
| `TestMode` (root) | Not limited | Not limited |

`safety.sh` on the board, 15-12-2026: `Range/Allowed` and `steamosctl` report 1000 to 2000. `SetFixedFrequency 500` and `999`, `SetRange 0 500` and `500 1500`, `Range/Current` `Max 900`, `SetParameters 500 1500 …` and `set-manual-gpu-clock 999` are all refused, and the clock and range stay unchanged. `SetFixedFrequency 1000` gives 1000 MHz, `Enabled` true gives 1000 to 2000 at 2000 MHz. No GPU faults.

Game Mode retest after a reboot and `setup.sh`, 15-12-2026, Cyberpunk 2077:

| Finding | Detail |
| --- | --- |
| Slider | 1850, 1100, 1000, 2000, 1900, 1000 MHz all applied between 16:16:19 and 16:16:28. Floor 1000 held, no GPU faults |
| Steam UI | Stopped responding to the Xbox button and Xbox + A. Steam receives the button (`controller_ui.txt`: "Guide button sent to JS") but shows nothing |
| UI loop | From 16:16:12, `webhelper_js.txt` logs "Trying to change focus to already selected tab" with Decky's `TabsHook` re-patching, about 18 times a second. Three `steamwebhelper` processes at about 100 % CPU. Never seen before today on this board |
| Timing | The loop started 7 s before Steam's first GPU write, when the Quick Access Menu opened |
| D-Bus | Idle during the loop: no `PropertiesChanged` and no governor requests. `steamos-manager` and the governor answer in under 30 ms |
| Load | Cyberpunk about 460 % CPU on 6 cores, GPU idle enough to stay at 1000 MHz in `auto` |
| Decky | Loader 3.3.1, one plugin: Hoard |

After restarting Game Mode:

| Check | Result |
| --- | --- |
| Cyberpunk benchmark, pinned at 1000 MHz from 16:27:18 | No GPU faults. 1000 MHz holds under load |
| Quick Access Menu during the game | Closes at once. `controller_ui.txt`: the Steam UI gets focus, then the game window (AppID 1091500) takes it back in the same second |
| Menus with the game closed | Stay open |

After a reboot to the stock setup the menus also close while Cyberpunk runs, so the focus problem is Cyberpunk with gamescope, not the new interface.

Load test at the slider maximum, 15-12-2026, Cyberpunk benchmark once, pinned at 2000 MHz from 16:40:50 to 16:43:06, logged every 2 s:

| Measure | Result |
| --- | --- |
| Clock | 2000 MHz in all 67 samples, no throttling |
| Under load (52 samples over 90 W) | 931 to 949 mV, 113 W average, 141 W peak |
| Temperature | 73 °C peak, level at about 68 °C average in both loaded minutes |
| GPU faults | None |

Image changes, 15-12-2026, in the images since that day:

| File | Change |
| --- | --- |
| `files/scripts/build-governor.sh` | Builds the governor from the fork at a pinned commit and replaces the COPR binary and `cyan-skillfish-performance-mode` |
| `files/scripts/configure-game-mode-gpu.sh` | `bc-250.toml` to `driver = "none"`, fails the build if the line is gone. Links the remote config into `/etc` |
| `files/system/usr/share/bc250-game-mode-gpu/bc250-governor.toml` | The remote config |
| `files/system/usr/libexec/bc250-game-mode-gpu`, `bc250.just`, `bc250-check` | `ujust bc250-game-mode-gpu enable\|disable\|status`, check line |
| `README.md`, `docs/fixes.md`, `docs/compared-with-upstream.md`, `docs/to-look-into.md` | The new fix |


## Step 3 progress

Under load in auto mode, with the governor between 1400 and 1700 MHz:

| Source | GPU clock | VRAM clock |
| --- | --- | --- |
| `gpu_metrics` (firmware) | Follows the governor | 450 MHz, fixed |
| `pp_dpm_sclk` / `pp_dpm_mclk` | Follows the governor | 450 MHz, one level |
| hwmon `freq1` (`sclk`), MangoHud's source | Follows the governor | No `freq2` |

At 1850 MHz the driver's `vddgfx` reads 918 mV and the VRM 904 to 918 mV. Stock MangoHud turns efficiency off at level 4 on every GPU.

| Reading | Now |
| --- | --- |
| GPU clock, GPU voltage | Shown |
| VRAM clock (fixed 450 MHz), power limit (no cap), junction, VRAM and RAM temperature (no sensors) | Hidden |
 Tested in Game Mode with a build of the patch: level 3 shows the GPU clock, level 4 the clock and voltage, all matching the sensors. Steam's `nis_steam_sharpness` option is unknown to MangoHud 0.8.4, stock as well: harmless.

Steps 2 and 4 could use the same route: `FanControl1` and `PerformanceProfile1` are also remote interfaces.

## Sleep investigation

Tested on the board on 22-12-2026 over SSH, with the kernel's staged sleep tests (`/sys/power/pm_test`) and real 20-second sleeps with a timed wake (`rtcwake -m freeze`). Sleep stays [turned off](fixes.md#sleep-and-suspend-turned-off) by default.

| Test | Result |
| --- | --- |
| Sleep states the firmware offers | `s2idle` only (ACPI S0, S4, S5; no S3, no low-power idle device) |
| Staged test: freeze programs | Passes |
| Staged test: suspend and resume all devices, GPU included | Passes in 0.3 s. Game Mode, the governor and the display carry on. Wi-Fi reconnects after about 12 s |
| Staged test: platform | Passes |
| Real sleep, 20 s timed wake | Never wakes. The [hardware watchdog](fixes.md#hardware-watchdog) reboots the board about a minute later |
| Same, with the deepest CPU idle state (C2) turned off | Never wakes |
| Same, with the GPU driver not loaded (`nomodeset`) | Never wakes, so the GPU driver isn't the cause |
| Real sleep with the watchdog off, woken with the power button | Wakes. Slept 4 min 42 s, resumed in 0.3 s on the same boot. Game Mode, the governor, CoolerControl, Bluetooth controller and Wi-Fi all came back, and `ujust bc250-check` passes |

| Finding | Detail |
| --- | --- |
| The clock alarm doesn't fire | By default the kernel uses the ACPI alarm for this BIOS (`rtc_cmos.use_acpi_alarm` reads `Y`). Awake, a 4-second alarm never raises an interrupt. With `rtc_cmos.use_acpi_alarm=0` it fires on IRQ 8, but still doesn't wake a sleeping board |
| No USB wake sources | Every USB device and hub has `power/wakeup` `disabled`, so a keyboard or controller can't wake the board |
| The watchdog ends any sleep | The SP5100 timer keeps counting while the board sleeps and nothing feeds it, so a board that is allowed to sleep is reset after at most 60 s |
| Sleep through `systemctl suspend` with the watchdog pause | Slept 95 s, past the watchdog's 60 s, woke on the power button and the watchdog was armed again. The TV went to standby and came back on, but didn't switch to the board; the image now asks it to after every wake (`bc250-cec-resume.service`) |
| The TV is black after a wake | Game Mode draws normally, but the TV shows nothing after its standby. Switching the console away and back makes the driver set the display up again and the picture returns. The image now does that after every wake (`bc250-display-resume.service`), once the TV reports it is on |
| Sleep saves little | The kernel warns the BIOS isn't configured for suspend-to-idle, and suspending the devices takes 0.05 s. After 14 minutes asleep: CPU 50 °C, GPU 49 °C, fan 687 RPM, the same as idle awake |
| The board sleeps and wakes | The earlier sleeps weren't hung, only never woken: the power button (ACPI, IRQ 9) wakes it. The image now pauses the watchdog during sleep (`bc250-watchdog-sleep.service`). What's missing is a wake source besides the power button |
| A Bluetooth controller doesn't wake it | With `power/wakeup` on for the Wi-Fi and Bluetooth adapter and its USB port, pressing the controller's button did nothing. The adapter only registered the event at the moment the power button woke the board |
| The TV remote doesn't wake it | `steamosctl hdmi-cec-wake-device-supported` reads false. With `power/wakeup` on for the GPU, turning the TV on and pressing buttons did nothing |
| Leave the extra wake sources off | The one sleep with `power/wakeup` on for the GPU never came back: no picture, no network, power-cycled after 20 minutes. The six sleeps without it all woke. With the watchdog paused, nothing recovers a wake that hangs |
| Still open | Whether a wired USB keyboard or a controller's USB receiver can wake the board, and the power draw asleep at the wall |
| Don't detach the GPU driver | Unbinding `amdgpu` from a running board crashes the driver (`dc_link_aux_transfer_raw`). The reboot that followed hung at the end of shutdown until the board was power-cycled |

## Boot time

Measured on 22-12-2026: about 52 s from power-on to the Steam UI.

| Stage | Time | Note |
| --- | --- | --- |
| BIOS | 12.9 s | Not changeable from Linux |
| Boot menu and loading the kernel | 4.1 s | The menu waits 1 s |
| Kernel and initramfs | 8.5 s | 4 to 5 s of it is Bazzite mounting the image (`ostree-prepare-root`), on every boot |
| Start-up to Game Mode starting | 18.7 s | The BC-250 services add under 0.2 s |
| Game Mode to the Steam UI | about 8 s | Steam |

`systemd-analyze` reports over a minute for start-up on some boots. That is the weekly `fstrim` finishing in the background, not a delay.

## Open items

| Item | Note |
| --- | --- |
| Fan curve | Done from Linux with the agreed values and tested on 22-12-2026, see [fan curve](fixes.md#fan-curve). Its 30 % floor is what the BIOS runs at idle (about 1170 RPM), so it is not quieter than the BIOS at idle. Setting the same curve in the BIOS is open: its fan fields aren't known |
| Wi-Fi power saving off | Tested on 22-12-2026: already off in Game Mode without a fix. See [to look into](to-look-into.md) |
