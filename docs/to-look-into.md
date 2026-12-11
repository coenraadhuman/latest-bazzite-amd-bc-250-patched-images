# Things to look into

Useful for the BC-250 but not in the images yet. Each is tested on the board and added on its own, if at all.

## Projects

| Project | Why it might be worth it |
| --- | --- |
| [simpmix/bc250-encoding-decoding-fix](https://github.com/simpmix/bc250-encoding-decoding-fix) | The BC-250's video engine (VCN) can't be used. This adds H.264/HEVC encoding on Vulkan compute and libx264/x265, and decoding on the CPU, for Sunshine/Moonlight, Steam Remote Play and WiVRn wireless VR, plus a fix for the missing DisplayPort/HDMI audio clock. |
| [pan-Rijovich/bc250-memory-temperature](https://github.com/pan-Rijovich/bc250-memory-temperature) | The GDDR6 memory has no sensor and can overheat unseen, apart from pixel artefacts in games. This reads each chip's own temperature (mode register MR3) by patching the SMU firmware at runtime, MIT. [BC250-Telemetry](https://github.com/onlinermm/BC250-Telemetry) ships it as an opt-in. Only on BIOS P3.00, and not a kernel sensor, so `sensors`, CoolerControl and MangoHud can't read it yet. At most an opt-in. |
| [flightlessmango/MangoHud](https://github.com/flightlessmango/MangoHud) | BC-250 support upstream ([issue #1912](https://github.com/flightlessmango/MangoHud/issues/1912)) would let the image drop its [MangoHud patch](fixes.md#real-readings-in-the-performance-overlay) and rebuild. Needs a pull request with the patch. |
| [Dkhanas/bc250-power-controller](https://github.com/Dkhanas/bc250-power-controller) | A Raspberry Pi Pico 2 W board that gives the BC-250 a real power button and clean power on and off, the other half of the images turning unreliable sleep off. |

## Ideas deferred from earlier reviews

From reviewing the community toolkits. Each would be an opt-in `ujust bc250-*` command with an undo.

| Idea | Why it might be worth it |
| --- | --- |
| CPU overclock (`bc250_smu_oc`) | Higher CPU clocks through the SMU. Needs good cooling and a stable PSU. |
| Bluetooth ERTM (`bluetooth.disable_ertm=0`), not planned | [RobertoTorino/bc250-bazzite](https://github.com/RobertoTorino/bc250-bazzite/tree/main/apps/quickfix) turns ERTM on for Bluetooth file transfers. Bazzite turns it off on purpose (`bluetooth.disable_ertm=1`, from `bazzite-hardware-setup`) because Xbox Wireless controllers on older firmware often won't pair or stay connected with it on. It would trade controller support for file transfers. |
