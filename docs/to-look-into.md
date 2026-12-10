# Things to look into

Projects and ideas that look useful for the BC-250 but are not in the images yet. Each one gets tested on the board and added on its own, if at all. Status is as of 09-12-2026.

## Projects

### 512 MB dynamic VRAM patch

[alexcid123/bc250-512mb-dynamic-vram-patch](https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch)

A patch to the `amdgpu` kernel driver that changes how the BC-250 handles memory when the BIOS is set to 512 MB dynamic VRAM. It targets crashes and out-of-memory errors in heavy games on that BIOS setting.

- **Status:** new (created 08-12-2026), no stars yet. The author tested it on Bazzite Deck with kernel `7.3.6-ogc4.1`.
- **How it works:** it rebuilds `amdgpu.ko` from the matching OGC kernel source with the patch applied. Most of the change sits behind the `amdgpu.cyan_skillfish_dynamic_uma` module option (on by default). One display change (DCN 2.0.1) is always applied.
- **What blocks it:**
  - It replaces the GPU driver itself. A bad build means no display.
  - The module has to be rebuilt for every kernel, from the exact OGC source tag. Bazzite ships `7.3.6-ogc4.1`, while the published tags are `v7.3.6-ogc4` and `v7.3.6-ogc5`.
  - With Secure Boot on, an unsigned `amdgpu.ko` won't load, so the GPU won't work.
  - It only helps boards whose BIOS is on 512 MB dynamic VRAM.
- **Next step:** try it by hand on a board with 512 MB dynamic VRAM and a game that crashes today. If it helps, look at building it at image build time, the same way as the VRM driver.

### Video encoding and decoding

[simpmix/bc250-encoding-decoding-fix](https://github.com/simpmix/bc250-encoding-decoding-fix)

The BC-250's video engine (VCN) can't be used, so there is no hardware video encoding or decoding. This project adds a VA-API driver (`bc250_drv_video.so`) that encodes H.264 and HEVC with Vulkan compute shaders and libx264/x265, and decodes on the CPU.

- **Status:** actively developed, 74 stars, GPL-3.0-only.
- **Why it matters:** Sunshine/Moonlight streaming, Steam Remote Play (it includes a 32-bit driver for Steam Link) and WiVRn wireless VR. It also includes a DKMS module that fixes the missing DisplayPort/HDMI audio clock.
- **What blocks it:**
  - Its installers target mutable distributions. For these images the driver and the audio module would have to be built and installed at image build time.
  - It needs to stay out of the way of Mesa's own VA-API driver.
  - Each part (encoder, decoder, audio fix) would need checking on the board.
- **Next step:** test streaming with Sunshine and Steam Remote Play, and check whether the audio clock fix is needed with current kernels. Start with the audio fix if it is, since it is the smallest piece.

### Power controller

[Dkhanas/bc250-power-controller](https://github.com/Dkhanas/bc250-power-controller)

A small Raspberry Pi Pico 2 W board that gives the BC-250 a real power button. It also lets a Bluetooth controller wake the board, offers a web page on your phone and a Home Assistant link, switches the power supply off after shutdown (via TPM pin 9), and runs a second fan.

- **Status:** hardware and firmware project, no stars yet, no licence. The README says the newest firmware has not been tested on real hardware yet.
- **Why it matters:** the images turn sleep off because resume is unreliable. A controller that powers the board on and off cleanly is the other half of that story.
- **What blocks it:** it is not an image fix. The setup scripts target SteamOS. The host side needs only a small part of that (the case button should shut down cleanly in Game Mode and on the desktop).
- **Next step:** if someone builds one, check what Bazzite needs on the host side and whether it fits as a `ujust` command.

## Ideas deferred from earlier reviews

These came up while reviewing the community toolkits. Each would be an opt-in `ujust bc250-*` command with a way to undo it.

- **CPU overclock (`bc250_smu_oc`):** higher CPU clocks through the SMU. It needs good cooling and a stable power supply.
- **Bluetooth ERTM (`bluetooth.disable_ertm=0`), not planned:** [RobertoTorino/bc250-bazzite](https://github.com/RobertoTorino/bc250-bazzite/tree/main/apps/quickfix) offers it to turn ERTM on, which sending files over Bluetooth needs. Bazzite turns ERTM off on purpose (`bluetooth.disable_ertm=1`, added by `bazzite-hardware-setup`) because Xbox Wireless controllers on older firmware often won't pair or stay connected with it on. Turning it back on would trade controller support for file transfers.
- **Known-bad kernel guard:** warn before updating to a kernel known to break the BC-250.
