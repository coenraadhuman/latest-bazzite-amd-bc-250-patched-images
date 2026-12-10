[doc("Turn zswap with a swap file on or off, or change the swap file size. It is on by default, replaces ZRAM and sizes the swap file to the drive. Use: ujust bc250-zswap enable|disable|status [auto|SIZE], for example enable 12G")]
[group("bc250")]
bc250-zswap ACTION="status" SIZE="auto":
    @/usr/libexec/bc250-zswap "{{ ACTION }}" "{{ SIZE }}"

[doc("Turn the VRM sensor driver for CPU and GPU voltage, current, power and VRM temperature on or off. It is on by default. Use: ujust bc250-vrm enable|disable|status")]
[group("bc250")]
bc250-vrm ACTION="status":
    @/usr/libexec/bc250-vrm "{{ ACTION }}"

[doc("Turn the image's BC-250 kernel arguments (amd_iommu, mitigations, ttm.pages_limit) on or off. They are on by default and applied on first boot. Use: ujust bc250-kargs enable|disable|status")]
[group("bc250")]
bc250-kargs ACTION="status":
    @/usr/libexec/bc250-kargs "{{ ACTION }}"

[doc("Turn the hardware watchdog on or off. It is on by default and reboots the board after 60 seconds if it locks up. Use: ujust bc250-watchdog enable|disable|status")]
[group("bc250")]
bc250-watchdog ACTION="status":
    @/usr/libexec/bc250-watchdog "{{ ACTION }}"

[doc("Turn the GPU health check that rolls back a bad update on or off. It is on by default. Use: ujust bc250-health-check enable|disable|status")]
[group("bc250")]
bc250-health-check ACTION="status":
    @/usr/libexec/bc250-health-check "{{ ACTION }}"

[doc("Turn HDMI-CEC through a DisplayPort adapter on or off. It is on by default when the adapter passes CEC through, and switches the TV to the BC-250 at login. Use: ujust bc250-cec enable|disable|status")]
[group("bc250")]
bc250-cec ACTION="status":
    @/usr/libexec/bc250-cec "{{ ACTION }}"

[doc("Turn waiting for a display before Game Mode starts on or off. It is on by default, so Steam starts at the TV's real resolution when the TV is turned on after the board. Turn it off to stream from a board without a display. Use: ujust bc250-display enable|disable|status")]
[group("bc250")]
bc250-display ACTION="status":
    @/usr/libexec/bc250-display "{{ ACTION }}"

[doc("Turn the GPU governor that scales GPU clocks on or off. It is on by default. Use: ujust bc250-governor enable|disable|status")]
[group("bc250")]
bc250-governor ACTION="status":
    @/usr/libexec/bc250-governor "{{ ACTION }}"

[doc("Turn the no-sleep fix on or off. It is on by default, because the BC-250 often doesn't wake up from sleep. disable lets the board sleep again. Use: ujust bc250-no-sleep enable|disable|status")]
[group("bc250")]
bc250-no-sleep ACTION="status":
    @/usr/libexec/bc250-no-sleep "{{ ACTION }}"

[doc("Show or set the VRAM split, stored in CMOS. It is 6144 MB by default and set again automatically after a CMOS clear. bios leaves it to the BIOS menu. Use: ujust bc250-vram status|recommended|bios|<MB>, then reboot")]
[group("bc250")]
bc250-vram SIZE="status":
    @/usr/libexec/bc250-vram "{{ SIZE }}"

[doc("Check that every BC-250 fix is working. Fixes you turned off show as OFF. Use: ujust bc250-check")]
[group("bc250")]
bc250-check:
    @/usr/libexec/bc250-check
