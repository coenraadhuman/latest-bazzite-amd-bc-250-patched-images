[doc("Replace ZRAM with zswap and a swap file on disk. Use: ujust bc250-zswap enable|disable|status [SIZE], SIZE defaults to 16G")]
[group("bc250")]
bc250-zswap ACTION="status" SIZE="16G":
    #!/usr/bin/bash
    set -euo pipefail
    swap_dir="/var/swap"
    swap_file="${swap_dir}/swapfile"
    zram_conf="/etc/systemd/zram-generator.conf.d/99-bc250-zswap.conf"
    tmpfiles_conf="/etc/tmpfiles.d/bc250-zswap.conf"
    sysctl_conf="/etc/sysctl.d/99-bc250-zswap.conf"
    fstab_line="${swap_file} none swap defaults,nofail 0 0"

    show_status() {
        echo "Swap devices:"
        swapon --show || true
        echo
        for parameter in enabled compressor max_pool_percent; do
            echo "zswap ${parameter}: $(cat /sys/module/zswap/parameters/${parameter} 2>/dev/null || echo unknown)"
        done
        echo "vm.swappiness: $(sysctl -n vm.swappiness)"
        if [[ -f "${tmpfiles_conf}" ]]; then
            echo "bc250-zswap: enabled"
        else
            echo "bc250-zswap: disabled"
        fi
    }

    enable_zswap() {
        if [[ "$(findmnt -no FSTYPE --target /var)" != "btrfs" ]]; then
            echo "/var is not on Btrfs, so this command can't create the swap file." >&2
            exit 1
        fi
        if ! sudo btrfs subvolume show "${swap_dir}" >/dev/null 2>&1; then
            sudo btrfs subvolume create "${swap_dir}"
        fi
        if [[ ! -f "${swap_file}" ]]; then
            sudo btrfs filesystem mkswapfile --size "{{ SIZE }}" "${swap_file}"
        fi
        if command -v semanage >/dev/null 2>&1; then
            sudo semanage fcontext -a -t swapfile_t "${swap_dir}(/.*)?" 2>/dev/null || sudo semanage fcontext -m -t swapfile_t "${swap_dir}(/.*)?"
            sudo restorecon -RF "${swap_dir}"
        else
            sudo chcon -t swapfile_t "${swap_file}"
        fi
        if ! grep -qF "${swap_file}" /etc/fstab; then
            echo "${fstab_line}" | sudo tee -a /etc/fstab >/dev/null
        fi
        sudo mkdir -p "$(dirname "${zram_conf}")" "$(dirname "${tmpfiles_conf}")" "$(dirname "${sysctl_conf}")"
        printf '[zram0]\nzram-size = 0\n' | sudo tee "${zram_conf}" >/dev/null
        printf 'w /sys/module/zswap/parameters/compressor - - - - lz4\nw /sys/module/zswap/parameters/max_pool_percent - - - - 25\nw /sys/module/zswap/parameters/enabled - - - - 1\n' | sudo tee "${tmpfiles_conf}" >/dev/null
        printf 'vm.swappiness = 120\n' | sudo tee "${sysctl_conf}" >/dev/null
        sudo systemd-tmpfiles --create "${tmpfiles_conf}"
        sudo sysctl -q -p "${sysctl_conf}"
        if ! swapon --show=NAME --noheadings | grep -qx "${swap_file}"; then
            sudo swapon "${swap_file}"
        fi
        echo "zswap is on with a {{ SIZE }} swap file. Reboot to remove ZRAM."
    }

    disable_zswap() {
        if swapon --show=NAME --noheadings | grep -qx "${swap_file}"; then
            sudo swapoff "${swap_file}"
        fi
        sudo sed -i "\|^${swap_file} |d" /etc/fstab
        sudo rm -f "${zram_conf}" "${tmpfiles_conf}" "${sysctl_conf}"
        echo 0 | sudo tee /sys/module/zswap/parameters/enabled >/dev/null
        if command -v semanage >/dev/null 2>&1; then
            sudo semanage fcontext -d "${swap_dir}(/.*)?" 2>/dev/null || true
        fi
        if [[ -f "${swap_file}" ]]; then
            sudo rm -f "${swap_file}"
        fi
        if sudo btrfs subvolume show "${swap_dir}" >/dev/null 2>&1; then
            sudo btrfs subvolume delete "${swap_dir}"
        fi
        echo "zswap and the swap file are removed. Reboot to bring ZRAM back."
    }

    case "{{ ACTION }}" in
        enable) enable_zswap ;;
        disable) disable_zswap ;;
        status) show_status ;;
        *)
            echo "Usage: ujust bc250-zswap enable|disable|status [SIZE]" >&2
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
