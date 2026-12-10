[doc("Turn zswap with a swap file on or off, or change the swap file size. It is on by default, replaces ZRAM and sizes the swap file to the drive. Use: ujust bc250-zswap enable|disable|status [auto|SIZE], for example enable 12G")]
[group("bc250")]
bc250-zswap ACTION="status" SIZE="auto":
    #!/usr/bin/bash
    set -euo pipefail
    case "{{ ACTION }}" in
        enable|disable) sudo /usr/libexec/bc250-zswap "{{ ACTION }}" "{{ SIZE }}" ;;
        status) /usr/libexec/bc250-zswap status ;;
        *)
            echo "Usage: ujust bc250-zswap enable|disable|status [auto|SIZE]" >&2
            exit 1
            ;;
    esac

[doc("Turn the VRM sensor driver for CPU and GPU voltage, current, power and VRM temperature on or off. It is on by default. Use: ujust bc250-vrm enable|disable|status")]
[group("bc250")]
bc250-vrm ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    override="/etc/modprobe.d/bc250-vrm.conf"

    show_status() {
        if [[ -f "${override}" ]]; then
            echo "bc250-vrm: disabled"
        else
            echo "bc250-vrm: enabled"
        fi
        if [[ -d /sys/module/bc250_vrm ]]; then
            echo "Driver: loaded"
            sensors 'bc250_vrm-*' 2>/dev/null || true
        else
            echo "Driver: not loaded"
        fi
    }

    enable_vrm() {
        if ! modinfo bc250_vrm >/dev/null 2>&1; then
            echo "This image has no bc250_vrm driver for kernel $(uname -r)." >&2
            exit 1
        fi
        sudo rm -f "${override}"
        sudo modprobe bc250_vrm
        echo "The VRM sensor driver is loaded, and loads at every boot."
        sensors 'bc250_vrm-*' 2>/dev/null || true
    }

    disable_vrm() {
        sudo mkdir -p "$(dirname "${override}")"
        printf 'blacklist bc250_vrm\n' | sudo tee "${override}" >/dev/null
        if [[ -d /sys/module/bc250_vrm ]]; then
            sudo modprobe -r bc250_vrm
        fi
        echo "The VRM sensor driver is unloaded and stays off at boot."
    }

    case "{{ ACTION }}" in
        enable) enable_vrm ;;
        disable) disable_vrm ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-vrm enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Turn the image's BC-250 kernel arguments (amd_iommu, mitigations, ttm.pages_limit) on or off. They are on by default and applied on first boot. Use: ujust bc250-kargs enable|disable|status")]
[group("bc250")]
bc250-kargs ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    state_dir="/etc/bc250"
    disabled_file="${state_dir}/kargs-disabled"
    applied_file="${state_dir}/kargs-applied"
    mapfile -t image_kargs < <(grep -h '^kargs' /usr/lib/bootc/kargs.d/bluebuild-kargs*.toml 2>/dev/null | grep -o '"[^"]*"' | tr -d '"')
    read -r -a cmdline < /proc/cmdline

    is_active() {
        local karg="$1" current
        for current in "${cmdline[@]}"; do
            if [[ "${current}" == "${karg}" ]]; then
                return 0
            fi
        done
        return 1
    }

    show_status() {
        if [[ -f "${disabled_file}" ]]; then
            echo "bc250-kargs: disabled"
        else
            echo "bc250-kargs: enabled"
        fi
        for karg in "${image_kargs[@]}"; do
            if is_active "${karg}"; then
                echo "  ${karg}: active"
            else
                echo "  ${karg}: not active"
            fi
        done
    }

    has_key() {
        local current
        for current in "${cmdline[@]}"; do
            if [[ "${current%%=*}" == "$1" ]]; then
                return 0
            fi
        done
        return 1
    }

    enable_kargs() {
        arguments=()
        for karg in "${image_kargs[@]}"; do
            if ! has_key "${karg%%=*}"; then
                arguments+=("--append-if-missing=${karg}")
            fi
        done
        if (( ${#arguments[@]} > 0 )); then
            sudo rpm-ostree kargs "${arguments[@]}"
        fi
        sudo mkdir -p "${state_dir}"
        sudo rm -f "${disabled_file}"
        printf '%s\n' "${image_kargs[@]%%=*}" | sudo tee "${applied_file}" >/dev/null
        echo "The BC-250 kernel arguments are on. Reboot to apply them: systemctl reboot"
    }

    disable_kargs() {
        arguments=()
        for karg in "${image_kargs[@]}"; do
            arguments+=("--delete-if-present=${karg}")
        done
        sudo rpm-ostree kargs "${arguments[@]}"
        sudo mkdir -p "${state_dir}"
        sudo touch "${disabled_file}"
        echo "The BC-250 kernel arguments are off and won't be added back. Reboot to apply: systemctl reboot"
    }

    case "{{ ACTION }}" in
        enable) enable_kargs ;;
        disable) disable_kargs ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-kargs enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Turn the hardware watchdog on or off. It is on by default and reboots the board after 60 seconds if it locks up. Use: ujust bc250-watchdog enable|disable|status")]
[group("bc250")]
bc250-watchdog ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    override="/etc/systemd/system.conf.d/bc250-watchdog.conf"

    show_status() {
        if [[ -f "${override}" ]]; then
            echo "bc250-watchdog: disabled"
        elif [[ "$(cat /proc/cmdline)" =~ (nowatchdog|modprobe\.blacklist=sp5100_tco) ]]; then
            echo "bc250-watchdog: disabled by ujust configure-watchdog"
        else
            echo "bc250-watchdog: enabled"
        fi
        echo "Runtime watchdog: $(systemctl show -p RuntimeWatchdogUSec --value)"
        if [[ -e /dev/watchdog0 ]]; then
            echo "Device: $(cat /sys/class/watchdog/watchdog0/identity 2>/dev/null || echo /dev/watchdog0)"
        else
            echo "Device: none"
        fi
    }

    enable_watchdog() {
        if [[ "$(cat /proc/cmdline)" =~ (nowatchdog|modprobe\.blacklist=sp5100_tco) ]]; then
            echo "Bazzite's watchdog setting is off. Turn it on first with: ujust configure-watchdog enable" >&2
            exit 1
        fi
        sudo rm -f "${override}"
        sudo modprobe sp5100_tco || true
        sudo systemctl daemon-reexec
        echo "The hardware watchdog is on."
        show_status
    }

    disable_watchdog() {
        sudo mkdir -p "$(dirname "${override}")"
        printf '[Manager]\nRuntimeWatchdogSec=0\n' | sudo tee "${override}" >/dev/null
        sudo systemctl daemon-reexec
        echo "The hardware watchdog is off and stays off at boot."
    }

    case "{{ ACTION }}" in
        enable) enable_watchdog ;;
        disable) disable_watchdog ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-watchdog enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Turn the GPU health check that rolls back a bad update on or off. It is on by default. Use: ujust bc250-health-check enable|disable|status")]
[group("bc250")]
bc250-health-check ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    marker="/etc/bc250/health-check-disabled"

    show_status() {
        if [[ -f "${marker}" ]]; then
            echo "bc250-health-check: disabled"
        else
            echo "bc250-health-check: enabled"
        fi
        echo "Result this boot: $(systemctl is-active greenboot-healthcheck.service 2>/dev/null || true)"
    }

    case "{{ ACTION }}" in
        enable)
            sudo rm -f "${marker}"
            echo "The GPU health check is on from the next boot."
            ;;
        disable)
            sudo mkdir -p "$(dirname "${marker}")"
            sudo touch "${marker}"
            echo "The GPU health check is off. Bazzite's own health checks still run."
            ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-health-check enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Turn HDMI-CEC through a DisplayPort adapter on or off. It is on by default when the adapter passes CEC through, and switches the TV to the BC-250 at login. Use: ujust bc250-cec enable|disable|status")]
[group("bc250")]
bc250-cec ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    case "{{ ACTION }}" in
        enable|disable)
            sudo /usr/libexec/bc250-cec-setup "{{ ACTION }}"
            /usr/libexec/bc250-cec "{{ ACTION }}"
            ;;
        status) /usr/libexec/bc250-cec status ;;
        *)
            echo "Usage: ujust bc250-cec enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Turn the GPU governor that scales GPU clocks on or off. It is on by default. Use: ujust bc250-governor enable|disable|status")]
[group("bc250")]
bc250-governor ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    unit="cyan-skillfish-governor-smu.service"

    show_status() {
        if [[ "$(systemctl is-enabled "${unit}" 2>/dev/null || true)" == "masked" ]]; then
            echo "bc250-governor: disabled"
        else
            echo "bc250-governor: enabled"
        fi
        echo "Service: $(systemctl is-active "${unit}" 2>/dev/null || true)"
    }

    enable_governor() {
        sudo systemctl unmask "${unit}"
        sudo systemctl enable --now "${unit}"
        echo "The GPU governor is on and starts at every boot."
    }

    disable_governor() {
        sudo systemctl disable --now "${unit}"
        sudo systemctl mask "${unit}"
        echo "The GPU governor is off and stays off at boot. GPU clocks no longer scale with load."
    }

    case "{{ ACTION }}" in
        enable) enable_governor ;;
        disable) disable_governor ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-governor enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Turn the no-sleep fix on or off. It is on by default, because the BC-250 often doesn't wake up from sleep. disable lets the board sleep again. Use: ujust bc250-no-sleep enable|disable|status")]
[group("bc250")]
bc250-no-sleep ACTION="status":
    #!/usr/bin/bash
    set -euo pipefail
    targets=(sleep.target suspend.target hibernate.target hybrid-sleep.target suspend-then-hibernate.target)
    sleep_override="/etc/systemd/sleep.conf.d/bc250-no-sleep.conf"
    logind_override="/etc/systemd/logind.conf.d/bc250-no-sleep.conf"

    show_status() {
        if [[ -f "${sleep_override}" ]]; then
            echo "bc250-no-sleep: disabled, sleep is allowed"
        else
            echo "bc250-no-sleep: enabled, sleep is blocked"
        fi
        for target in "${targets[@]}"; do
            echo "  ${target}: $(systemctl is-enabled "${target}" 2>/dev/null || true)"
        done
    }

    enable_no_sleep() {
        sudo rm -f "${sleep_override}" "${logind_override}"
        sudo systemctl mask "${targets[@]}"
        echo "Sleep is blocked again. Reboot to apply it everywhere: systemctl reboot"
    }

    disable_no_sleep() {
        sudo mkdir -p "$(dirname "${sleep_override}")" "$(dirname "${logind_override}")"
        printf '[Sleep]\n' | sudo tee "${sleep_override}" >/dev/null
        printf '[Login]\n' | sudo tee "${logind_override}" >/dev/null
        sudo systemctl unmask "${targets[@]}"
        echo "Sleep is allowed again. Reboot to apply it everywhere: systemctl reboot"
    }

    case "{{ ACTION }}" in
        enable) enable_no_sleep ;;
        disable) disable_no_sleep ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-no-sleep enable|disable|status" >&2
            exit 1
            ;;
    esac

[doc("Show or set the VRAM split, stored in CMOS. It is 6144 MB by default and set again automatically after a CMOS clear. bios leaves it to the BIOS menu. Use: ujust bc250-vram status|recommended|bios|<MB>, then reboot")]
[group("bc250")]
bc250-vram SIZE="status":
    #!/usr/bin/bash
    set -euo pipefail
    sudo /usr/libexec/bc250-vram "{{ SIZE }}"

[doc("Check that every BC-250 fix is working. Fixes you turned off show as OFF. Use: ujust bc250-check")]
[group("bc250")]
bc250-check:
    @/usr/libexec/bc250-check
