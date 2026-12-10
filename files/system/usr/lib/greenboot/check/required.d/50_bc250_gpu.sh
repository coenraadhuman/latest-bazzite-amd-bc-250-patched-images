#!/usr/bin/bash
set -uo pipefail

if [[ -f /etc/bc250/health-check-disabled ]]; then
    echo "The BC-250 GPU health check is turned off"
    exit 0
fi
if [[ "$(cat /sys/class/dmi/id/board_name 2>/dev/null)" != *"AMD BC-250"* ]]; then
    exit 0
fi
if [[ " $(cat /proc/cmdline) " =~ \ (nomodeset|amdgpu\.modeset=0|modprobe\.blacklist=[^\ ]*amdgpu[^\ ]*)\  ]]; then
    echo "The GPU driver is turned off on the kernel command line, skipping the BC-250 GPU health check"
    exit 0
fi

for _ in $(seq 180); do
    for card in /sys/class/drm/card*; do
        driver="$(readlink "${card}/device/driver" 2>/dev/null)" || continue
        vram="$(cat "${card}/device/mem_info_vram_total" 2>/dev/null || echo 0)"
        if [[ "${driver##*/}" == "amdgpu" ]] && (( vram > 0 )); then
            echo "The amdgpu driver is running the BC-250 GPU with $(( vram / 1048576 )) MB VRAM"
            exit 0
        fi
    done
    sleep 1
done

echo "The amdgpu driver didn't start on the BC-250 GPU" >&2
exit 1
