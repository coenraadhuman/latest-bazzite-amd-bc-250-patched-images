# BIOS

The images work on any BIOS. The recommended BIOS is the guide's: `BC250_3.00_CHIPSETMENU.ROM` (SHA256 `48fbe5d3…`, [below](#stock-p300-and-p500-compared)), stock P3.00 with the chipset menu. A custom BIOS isn't needed: the parts that limit the BC-250 are signed by AMD, and what a BIOS mod can change, the images already do from Linux.

Investigated 15-12-2026 with [psptool](https://github.com/PSPReverse/PSPTool), on the stock images in [bc250-collective/amd_smu_reverse_engineering](https://github.com/bc250-collective/amd_smu_reverse_engineering/tree/main/bc250_bios) and the [BC-250 guide](https://elektricm.github.io/amd-bc250-docs/bios/flashing/).

## Versions

| BIOS | By | Changes | Source |
| --- | --- | --- | --- |
| Stock P1.00, P2.x, P3.00, P5.00 | ASRock | 8/8 GB VRAM split, chipset menu hidden. No changelog. Same ACPI tables in all ([e-tho](https://github.com/e-tho/bc250-acpi-fix)) | Public ASRock releases, mirrored by bc250-collective |
| P3.00 CHIPSETMENU (the "Segfault mod") | Segfault ([TuxThePenguin0/bc250-bios](https://gitlab.com/TuxThePenguin0/bc250-bios)) | Setup menu edits only, no added drivers: the Security tab becomes Chipset, linking AMD CBS NBIO Common Options. Security tab lost, some CBS pages still hidden. [Steps](https://gitlab.com/TuxThePenguin0/bc250-bios/-/blob/main/CHIPSETMENU.md) to rebuild it. The guide's recommended mod: the first public one (19-10-2024), from when it was the only way to change the VRAM split | GitLab, built from the author's P3.00 dump |
| MeiMeiDXE-T-v2 | Forbidden-Darkness | Chipset menu, plus a DXE driver that unlocks 8 cores every boot. Rewrites the boot block: the riskiest | Community mirror |
| P5.00_clv | Unknown | All hidden settings, including ReBAR. Easy to brick | Discord only, no known hash |

No mod is documented to fix sleep or RDRAND, or to ship working ACPI CPU tables.

## Stock P3.00 and P5.00 compared

40 of 256 64 KB blocks differ.

| Part | P3.00 | P5.00 | Signed by AMD |
| --- | --- | --- | --- |
| AGESA | `RBNBDK-BL5 46.1.2.211126` | `46.1.2.220426` | |
| SMU firmware (both copies) | 0.58.6.0 | 0.58.7.1 | Yes |
| Memory training (ABL0 to ABL4) | 21.11.26.0 | 22.4.6.0 | Yes |
| Memory controller firmware (`UMC_FW`) | 81.2.12.0 | 81.2.12.0 | Yes |
| PSP trusted OS, drivers, debug unlock | `0.1C.0.2`, `29.1C.0.1` | `0.1C.0.3`, `29.1C.0.3` | Yes |
| Security policy, keys, XHCI, IP config | Same | Same | Yes |
| AMI UEFI BIOS (2 MB) and memory defaults (`APCB`) | | Changed | No |

| File | SHA256 | Source | Compared with `Robin3.00` |
| --- | --- | --- | --- |
| `Robin3.00`, stock P3.00 | `5d659a3b3fe5cc416c65851da5036941f482d0d0c3724fe7fa62856a1cbac701` | bc250-collective | Factory NVRAM: the clean stock image |
| `BC250_3.00.ROM`, the guide's stock P3.00 | `07595ca3aecf8a4caa28a397b5298f3946a1b769f87b16f67adc369c3f69045c` | [TuxThePenguin0](https://gitlab.com/TuxThePenguin0/bc250-bios) | Segfault's dump of a used board "after a settings clear": saved NVRAM variables, `APCB` differs in 1,786 bytes. Otherwise identical |
| `BC250_3.00_CHIPSETMENU.ROM`, the guide's recommended mod | `48fbe5d366e6a56e2fdffdca848426216ba1f083610dab63db89d2f4e6c940b5` (matches the guide) | TuxThePenguin0 | The dump above with rebuilt UEFI volumes (322 pages differ). Keeps the dump's NVRAM and `APCB`. Boot block and AMD parts identical |
| `Robin5.00`, stock P5.00 | `0d6f136cb120cf3b2de26d5c4d7f255604fdbf4b9442af5ba55419b95b89aa82` (matches the guide) | ASRock `4U12G BIOS Update.zip` (kenavru), mirrored by 5 repos | |
| `Robin5.00`, stock P5.00 | `a8ebd8105096b7ac9cb0dc526d0383bb72eed1c6c748616091890a22856bad86` | bc250-collective | Differs from the ASRock zip's copy in one compressed UEFI volume (111,720 bytes); NVRAM, AMD parts and boot block identical. Unexplained: use the ASRock zip's copy |

CHIPSETMENU checked on 15-12-2026: all 9 copies in the guide's 6 sources hash to `48fbe5d3…` (TuxThePenguin0, forgenam, tipitochen as `BC250CHIPSETMENU.ROM`, csabakecskemeti as `Robin3.00` in its folder and zip, scrakcho as `.ROM` and `.bin` in its zip, dannybastos in its zip). Their stock P5.00 copies hash to `0d6f136c…`. Watch the name: csabakecskemeti's `Robin3.00` is CHIPSETMENU, bc250-collective's is stock.

The P3.00 to P5.00 comparison above holds for both P5.00 copies: their AMD parts are identical. Confirm a file's hash before flashing it.

What P5.00 fixes is unknown: AMD and ASRock don't say. Community SMU tools target P3.00's SMU firmware: the [smu-plus governor](https://github.com/bc250-collective/cyan-skillfish-governor) doesn't work correctly on P5.00, and the [memory temperature tool](https://github.com/pan-Rijovich/bc250-memory-temperature) needs P3.00. Not compared: setup menu options and CPU microcode, both inside the compressed UEFI volumes.

## MeiMeiDXE-T-v2 compared with stock P3.00

From a `flashrom` dump of the [test board](test-machine.md) (Winbond W25Q128.V, SHA256 `c076c70ad74a8d7db8c5203086ae58753ebc0bda72f738b8ae1c9a854bce63d1`):

| Region | Compared with stock |
| --- | --- |
| Boot block (top 2 MB) | Identical |
| AMD-signed PSP area, memory training cache | Identical |
| UEFI main volumes | 327 of 845 4 KB pages differ: the mod's DXE driver and menus |
| NVRAM | 9 of 32 pages differ: settings, plus `MeiMeiDXEv3` variables (`SmuUnlockVar`, `SmuPatchVar`, `CoreVar`, `CoreFactoryMaskVar`, `AcpiVar`, `LearnFactoryFlag`) |
| `APCB` | 1 page differs, likely the VRAM setting |

So on this dump the "flashes the boot block" warning doesn't bite: going back to stock only replaces the UEFI part. `SmuPatchVar` suggests the mod changes SMU behaviour at boot, not only the core mask.

## Which base a board runs

`dmidecode` only shows the version string, the same for stock and modded. The kernel logs the SMU firmware, which mods keep from their base:

```bash
journalctl -k -b | grep 'smu fw version'
```

| `smu fw version` | Base |
| --- | --- |
| `0x00580600 (88.6.0)` | P3.00 |
| `0x00580701 (88.7.1)` | P5.00 |

## How much stems from the BIOS

| Fix in the images | Cause | A BIOS mod could fix it |
| --- | --- | --- |
| CPU power management | BIOS: CPU tables target undeclared objects and publish no frequency steps | Yes, the images load correct tables from the initramfs |
| VRAM split | BIOS: stock hides the setting | Yes, the images write it to CMOS |
| IOMMU off | BIOS setting, cause unknown | Only its default, `amd_iommu=off` backs it up |
| GPU governor | Partly BIOS: GPU scaling is "locked by BIOS" ([guide](https://elektricm.github.io/amd-bc250-docs/troubleshooting/performance/)), plus kernel clock limits | No |
| No sleep | Unknown, the SMU is suspected | No mod fixes it |
| Hardware watchdog | Lockups, cause unknown | Unknown |
| Performance overlay readings | Driver. MeiMeiDXE makes `pp_dpm_sclk` show nonsense, as the [guide](https://elektricm.github.io/amd-bc250-docs/system/8core-unlock/) warns for the 8-core unlock | No, a mod can cause it |
| Sensors, VRM, VRAM ceiling, mitigations, CEC, display wait, rollback, kernel arguments, zswap | Linux | No |

Confirmed on the [test board](test-machine.md) on 15-12-2026: MeiMeiDXE-T-v2 caused its false readings. With it, `pp_dpm_sclk` showed 4600 MHz, `OD_VDDC` about 1900 V and Game Mode's GPU slider ran to 4575 MHz. On CHIPSETMENU with 6 cores: `pp_dpm_sclk` 1000/1500/2000 MHz, `OD_VDDC` 799 mV and a slider of 1000 to 2000 MHz. No kernel or governor fix is needed for them.

## Why not a custom BIOS

| What limits the board | Where | Changeable |
| --- | --- | --- |
| SMU firmware: clocks, voltages, power, sleep, readings | PSP, signed by AMD | No, the PSP checks its signature at boot |
| Setup menus, defaults, DXE drivers, ACPI tables | AMI UEFI BIOS | Yes, what the mods change |

What a UEFI mod adds and how the images cover it:

| Mod feature | In the images |
| --- | --- |
| ACPI CPU tables | Initramfs, all 16 threads get idle and frequency states |
| VRAM split | `bc250_memcfg` to CMOS |
| IOMMU off | Kernel argument |
| 8-core unlock | Not yet. A Linux script runs the same SMU steps as MeiMeiDXE, undone by a cold boot |
| ReBAR | Not yet. The GPU BAR is 256 MB. Only P5.00_clv offers it |

Against a custom BIOS: brick risk, an SPI programmer needed to test, and no licence to redistribute ASRock's firmware.

## Flashing

| Route | Notes |
| --- | --- |
| UEFI shell, AMI AFU | The usual route. Power loss while writing bricks the board |
| `flashrom -p internal` from Linux | Tested on one board. "Advanced users only" |
| External SPI programmer | The only full recovery. Chip `BIOS_A1` (16 MB), not `SIO1_R`. Avoid 5 V black CH341A boards |

Dual BIOS is unconfirmed, and AMI USB crisis recovery hasn't been shown to work. The images never flash the BIOS. See the [guide's flashing page](https://elektricm.github.io/amd-bc250-docs/bios/flashing/) and [recovery page](https://elektricm.github.io/amd-bc250-docs/bios/recovery/).
