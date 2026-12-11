# References and credits

None of this would be possible without the work of others. This repository simply bundles their work together to make the BC-250 potato friendly 🥔

## Base system and tooling

- [Bazzite](https://github.com/ublue-os/bazzite) and [Universal Blue](https://universal-blue.org/): the images everything here is built on.
- [ublue-os/akmods](https://github.com/ublue-os/akmods): builds the `nct6687d` kernel module that Bazzite ships.
- [BlueBuild](https://blue-build.org/): the recipe and module system used to build the images.
- [Sigstore cosign](https://github.com/sigstore/cosign): image signing.

## Earlier BC-250 images

- [62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images](https://github.com/62fixolab/Latest-Bazzite-AMD-BC-250-Patched-Images): the project this repository is forked from.
- vietsman's original images: [`bazzite-deck-patched`](https://github.com/vietsman/bazzite-deck-patched), [`bazzite-gnome-patched`](https://github.com/vietsman/bazzite-gnome-patched) and [`bazzite-kde-patched`](https://github.com/vietsman/bazzite-kde-patched).

## Fixes in the images

- [filippor/cyan-skillfish-governor](https://github.com/filippor/cyan-skillfish-governor): the GPU governor, including the `655%` GPU usage fix.
- [e-tho/bc250-acpi-fix](https://github.com/e-tho/bc250-acpi-fix): the CPU idle and frequency ACPI tables. It credits [shinf1x](https://github.com/bc250-collective/bc250-acpi-fix) for the original tables, [rw-r-r-0644](https://github.com/rw-r-r-0644/bc250-acpi-fix) for the fixes, and [mendesrr](https://github.com/mendesrr/bc250-acpi-fix-updated-8c) for 8-core support.
- [Fred78290/nct6687d](https://github.com/Fred78290/nct6687d): the sensor and fan-control driver.
- [Hexxeh/bc250-vrm-dkms](https://github.com/Hexxeh/bc250-vrm-dkms): the VRM sensor driver.
- [fanoush/bc250_memcfg](https://github.com/fanoush/bc250_memcfg): sets the VRAM split in CMOS without a BIOS flash. It builds on a tool first shared by ethkey.
- [fedora-iot/greenboot-rs](https://github.com/fedora-iot/greenboot-rs): the boot health checks and rollback that the GPU health check plugs into.
- [linux-cec](https://gitlab.steamos.cloud/holo/linux-cec): Valve's `cecd`, which Bazzite ships and the image turns on for HDMI-CEC.
- [samedayhurt/bc250-buddy](https://github.com/samedayhurt/bc250-buddy): the hardware watchdog setup, and the zswap with a swap file approach together with [NexGen-3D-Printing/SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine).

## Documentation and community toolkits

- [elektricM/amd-bc250-docs](https://github.com/elektricM/amd-bc250-docs), published as the [AMD BC-250 guide](https://elektricm.github.io/amd-bc250-docs/): the main source for which fixes to add and why.
- [NexGen-3D-Printing/SteamMachine](https://github.com/NexGen-3D-Printing/SteamMachine), [samedayhurt/bc250-buddy](https://github.com/samedayhurt/bc250-buddy), [NeOdYmS/bazzite-bc250-toolkit](https://github.com/NeOdYmS/bazzite-bc250-toolkit) and [RobertoTorino/bc250-bazzite](https://github.com/RobertoTorino/bc250-bazzite): community setup toolkits whose fixes were reviewed for these images.

## Bazzite documentation

- [Updates, rollbacks, and rebasing](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/)
- [Rebase guide](https://docs.bazzite.gg/Installing_and_Managing_Software/Updates_Rollbacks_and_Rebasing/rebase_guide/)
- [ujust commands](https://docs.bazzite.gg/Installing_and_Managing_Software/ujust/)
- [Sunshine](https://docs.bazzite.gg/Advanced/sunshine/)

Projects and ideas that are not in the images yet are listed in [things to look into](to-look-into.md).

Licences of bundled third-party files are listed in [NOTICE](../NOTICE).
