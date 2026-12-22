[doc("zswap with a drive-sized swap file instead of ZRAM, size changeable. On by default. Use: ujust bc250-zswap enable|disable|status [auto|SIZE], e.g. enable 12G")]
[group("bc250")]
bc250-zswap ACTION="status" SIZE="auto":
    @/usr/libexec/bc250-zswap "{{ ACTION }}" "{{ SIZE }}"

[doc("Fan curve following the hotter of the CPU and GPU; stands aside for CoolerControl. On by default. Use: ujust bc250-fan enable|disable|status")]
[group("bc250")]
bc250-fan ACTION="status":
    @/usr/libexec/bc250-fan "{{ ACTION }}"

[doc("VRM sensor driver: CPU and GPU voltage, current, power and VRM temperature. On by default. Use: ujust bc250-vrm enable|disable|status")]
[group("bc250")]
bc250-vrm ACTION="status":
    @/usr/libexec/bc250-vrm "{{ ACTION }}"

[doc("Kernel arguments amd_iommu, mitigations and ttm.pages_limit, applied on first boot. On by default. Use: ujust bc250-kargs enable|disable|status")]
[group("bc250")]
bc250-kargs ACTION="status":
    @/usr/libexec/bc250-kargs "{{ ACTION }}"

[doc("Hardware watchdog: reboots after 60 seconds if the board locks up. On by default. Use: ujust bc250-watchdog enable|disable|status")]
[group("bc250")]
bc250-watchdog ACTION="status":
    @/usr/libexec/bc250-watchdog "{{ ACTION }}"

[doc("GPU health check that rolls back a bad update. On by default. Use: ujust bc250-health-check enable|disable|status")]
[group("bc250")]
bc250-health-check ACTION="status":
    @/usr/libexec/bc250-health-check "{{ ACTION }}"

[doc("HDMI-CEC through a DisplayPort adapter: switches the TV to the BC-250 at login. On by default if the adapter passes CEC. Use: ujust bc250-cec enable|disable|status")]
[group("bc250")]
bc250-cec ACTION="status":
    @/usr/libexec/bc250-cec "{{ ACTION }}"

[doc("Show whether the performance overlay is the patched MangoHud that shows the BC-250's real watts and temperatures. Use: ujust bc250-mangohud status")]
[group("bc250")]
bc250-mangohud ACTION="status":
    @/usr/libexec/bc250-mangohud "{{ ACTION }}"

[doc("Game Mode waits for a display, so a TV turned on later shows a picture. On by default; turn off to stream without a display. Use: ujust bc250-display enable|disable|status")]
[group("bc250")]
bc250-display ACTION="status":
    @/usr/libexec/bc250-display "{{ ACTION }}"

[doc("GPU governor that scales GPU clocks. On by default. Use: ujust bc250-governor enable|disable|status")]
[group("bc250")]
bc250-governor ACTION="status":
    @/usr/libexec/bc250-governor "{{ ACTION }}"

[doc("Game Mode's GPU clock controls, run by the GPU governor: Manual GPU Clock from 1000 to 2000 MHz. On by default; takes effect after a reboot. Use: ujust bc250-game-mode-gpu enable|disable|status")]
[group("bc250")]
bc250-game-mode-gpu ACTION="status":
    @/usr/libexec/bc250-game-mode-gpu "{{ ACTION }}"

[doc("Sleep turned off, because only the power button wakes the BC-250. On by default; disable allows sleep. Use: ujust bc250-no-sleep enable|disable|status")]
[group("bc250")]
bc250-no-sleep ACTION="status":
    @/usr/libexec/bc250-no-sleep "{{ ACTION }}"

[doc("Show or set the VRAM split in CMOS: 6144 MB by default, set again after a CMOS clear; bios leaves it to the BIOS menu. Use: ujust bc250-vram status|recommended|bios|<MB>, then reboot")]
[group("bc250")]
bc250-vram SIZE="status":
    @/usr/libexec/bc250-vram "{{ SIZE }}"

[doc("Check every BC-250 fix; ones you turned off show OFF. Use: ujust bc250-check")]
[group("bc250")]
bc250-check:
    @/usr/libexec/bc250-check
