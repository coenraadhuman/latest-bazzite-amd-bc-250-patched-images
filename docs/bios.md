# BIOS

The images work on any BIOS. Stock P3.00 is the recommended base. A custom BIOS isn't needed: the parts that limit the BC-250 are signed by AMD, and what a BIOS mod can change, the images already do from Linux.

Investigated 15-12-2026 with [psptool](https://github.com/PSPReverse/PSPTool), on the stock images in [bc250-collective/amd_smu_reverse_engineering](https://github.com/bc250-collective/amd_smu_reverse_engineering/tree/main/bc250_bios) and the [BC-250 guide](https://elektricm.github.io/amd-bc250-docs/bios/flashing/).

## Versions

| BIOS | By | Changes | Source |
| --- | --- | --- | --- |
| Stock P1.00, P2.x, P3.00, P5.00 | ASRock | 8/8 GB VRAM split, chipset menu hidden. No changelog. Same ACPI tables in all ([e-tho](https://github.com/e-tho/bc250-acpi-fix)) | Public ASRock releases, mirrored by bc250-collective |
| P3.00 CHIPSETMENU | TuxThePenguin0 | Chipset menu, so a VRAM setting. The guide's recommended mod | Community mirror |
| MeiMeiDXE-T-v2 | Forbidden-Darkness | Chipset menu, plus a DXE driver that unlocks 8 cores every boot. Rewrites the boot block: the riskiest | Community mirror |
| P5.00_clv | Unknown | All hidden settings, including ReBAR. Easy to brick | Discord only, no known hash |
| P3.00 Segfault mod | Segfault | Unknown | Named in the guide only |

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

| File analysed | SHA256 | Guide's hash for its file |
| --- | --- | --- |
| `Robin3.00` | `5d659a3b3fe5cc416c65851da5036941f482d0d0c3724fe7fa62856a1cbac701` | `07595ca3…` (`BC250_3.00.ROM`) |
| `Robin5.00` | `a8ebd8105096b7ac9cb0dc526d0383bb72eed1c6c748616091890a22856bad86` | `0d6f136c…` |

The hashes differ from the guide's, perhaps from packaging. Confirm a file's hash before recommending it.

What P5.00 fixes is unknown: AMD and ASRock don't say. Community SMU tools target P3.00's SMU firmware: the [smu-plus governor](https://github.com/bc250-collective/cyan-skillfish-governor) doesn't work correctly on P5.00, and the [memory temperature tool](https://github.com/pan-Rijovich/bc250-memory-temperature) needs P3.00. Not compared: setup menu options and CPU microcode, both inside the compressed UEFI volumes.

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
| Performance overlay readings | Driver. The 8-core unlock also makes `pp_dpm_sclk` show nonsense ([guide](https://elektricm.github.io/amd-bc250-docs/system/8core-unlock/)) | No, a mod may cause it |
| Sensors, VRM, VRAM ceiling, mitigations, CEC, display wait, rollback, kernel arguments, zswap | Linux | No |

The [test board](test-machine.md) runs MeiMeiDXE-T-v2, so its false readings (`pp_dpm_sclk` 4600 MHz, `OD_VDDC` about 1900 V) may come from the 8-core unlock. Compare with a stock 6-core board before patching the kernel or governor.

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
