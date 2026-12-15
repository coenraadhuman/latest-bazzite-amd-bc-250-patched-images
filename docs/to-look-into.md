# Things to look into

Useful for the BC-250 but not in the images yet. Each is tested on the board and added on its own, if at all.

## Projects

| Project | Why it might be worth it |
| --- | --- |
| [simpmix/bc250-encoding-decoding-fix](https://github.com/simpmix/bc250-encoding-decoding-fix) | The BC-250's video engine (VCN) can't be used. This adds H.264/HEVC encoding on Vulkan compute and libx264/x265, and decoding on the CPU, for Sunshine/Moonlight, Steam Remote Play and WiVRn wireless VR, plus a fix for the missing DisplayPort/HDMI audio clock. |
| [pan-Rijovich/bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature) | The GDDR6 memory has no sensor and can overheat unseen, apart from pixel artefacts in games. This reads each chip's own temperature (mode register MR3) by patching the SMU firmware at runtime, MIT. [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry) ships it as an opt-in. Only on BIOS P3.00, and not a kernel sensor, so `sensors`, CoolerControl and MangoHud can't read it yet. At most an opt-in. |
| [flightlessmango/MangoHud](https://github.com/flightlessmango/MangoHud) | BC-250 support upstream ([issue #1912](https://github.com/flightlessmango/MangoHud/issues/1912)) would let the image drop its [MangoHud patch](fixes.md#real-readings-in-the-performance-overlay) and rebuild. Needs a pull request with the patch. |
| [bc250-collective/amd_smu_reverse_engineering](https://github.com/bc250-collective/amd_smu_reverse_engineering) | Reverse-engineered BC-250 SMU firmware and message list. Its kernel patch prints the whole SMU metrics table (per-core clocks, power, temperatures), useful when chasing readings. It replaces `pp_dpm_socclk`, so it's for testing only. |
| [bc250-collective/cyan-skillfish-governor](https://github.com/bc250-collective/cyan-skillfish-governor) | `cyan-skillfish-governor-smu-plus`: switches SMU power profiles and sets memory clocks by CPU load. Needs BIOS P3.00 (Robin 3.00); not for Robin 5.00. A source of fixes for this project's governor fork, not a replacement. |
| [OpenGamingCollective/steamos-manager](https://github.com/OpenGamingCollective/steamos-manager) | Bazzite's `steamos-manager` already matches the BC-250 (`bc-250.toml`). Its fan control toggle starts the Steam Deck's `jupiter-fan-control`. Its GPU clock controls fail on the BC-250 (the kernel rejects its clock writes), so the image hands them to the governor through a remote interface ([Game Mode GPU clock controls](fixes.md#game-mode-gpu-clock-controls)). Its fan control toggle and performance profiles could use the same route. Its remote relay caches properties, so a change signal sent straight after a write can carry the old value: worth reporting. |
| [Dkhanas/bc250-power-controller](https://github.com/Dkhanas/bc250-power-controller) | A Raspberry Pi Pico 2 W board that gives the BC-250 a real power button and clean power on and off, the other half of the images turning unreliable sleep off. |

## Ideas deferred from earlier reviews

From reviewing the community toolkits. Each would be an opt-in `ujust bc250-*` command with an undo.

| Idea | Why it might be worth it |
| --- | --- |
| CPU overclock ([bc250-collective/bc250_smu_oc](https://github.com/bc250-collective/bc250_smu_oc)) | Higher CPU clocks through the SMU. Needs good cooling and a stable PSU. |
| BIOS base in `ujust bc250-check` | Report P3.00 or P5.00 from the SMU firmware version, which mods keep. See [BIOS](bios.md#which-base-a-board-runs). |
| 8-core unlock (`ujust bc250-cores`) | The SMU steps MeiMeiDXE runs at boot, from Linux, for stock BIOSes. A cold boot undoes it ([guide](https://elektricm.github.io/amd-bc250-docs/system/8core-unlock/)). |
| ReBAR from Linux | The GPU BAR is 256 MB, and only the Discord-only P5.00_clv BIOS offers ReBAR. Untested whether Linux can resize it. |
| Wi-Fi power saving off | On by default with an off switch, not opt-in: a NetworkManager drop-in with `wifi.powersave = 2`. With it on, the [test board](test-machine.md)'s RTL8851BU (`rtw89_8851bu`) didn't answer multicast mDNS queries, so `steambc250.local` didn't resolve. Turned off (with an avahi restart and a reconnect, so not proven on its own): mDNS works, 3.6 ms average ping to the router. |
| Bluetooth ERTM (`bluetooth.disable_ertm=0`), not planned | [RobertoTorino/bc250-bazzite](https://github.com/RobertoTorino/bc250-bazzite/tree/main/apps/quickfix) turns ERTM on for Bluetooth file transfers. Bazzite turns it off on purpose (`bluetooth.disable_ertm=1`, from `bazzite-hardware-setup`) because Xbox Wireless controllers on older firmware often won't pair or stay connected with it on. It would trade controller support for file transfers. |
