#!/usr/bin/env bash
set -euo pipefail

mapfile -t kernels < <(find /usr/lib/modules -mindepth 1 -maxdepth 1 -type d -printf '%f\n')
if [[ "${#kernels[@]}" -ne 1 ]]; then
    echo "Expected exactly one kernel in /usr/lib/modules, found: ${kernels[*]:-none}" >&2
    exit 1
fi

kernel="${kernels[0]}"
initramfs="/usr/lib/modules/${kernel}/initramfs.img"

os_release="/usr/lib/os-release"
saved_os_release="$(mktemp --tmpdir 'os-release-XXXXXXXXXX')"
cp "${os_release}" "${saved_os_release}"
sed -Ei -e '/^((OSTREE_)?(IMAGE_)?VERSION|PRETTY_NAME|BUILD_ID|BOOTLOADER_NAME|IMAGE_ID)=/d' "${os_release}"

DRACUT_NO_XATTR=1 /usr/bin/dracut \
    --no-hostonly \
    --kver "${kernel}" \
    --reproducible \
    --add fido2 \
    -f "${initramfs}"

cp "${saved_os_release}" "${os_release}"
rm "${saved_os_release}"
chmod 0600 "${initramfs}"

contents="$(lsinitrd "${initramfs}")"
for table in /usr/share/bc250-acpi-fix/*.aml; do
    name="$(basename "${table}")"
    if ! grep -q "kernel/firmware/acpi/${name}" <<< "${contents}"; then
        echo "ACPI table ${name} is missing from ${initramfs}" >&2
        exit 1
    fi
    echo "ACPI table ${name} is in the initramfs"
done
