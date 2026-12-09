#!/usr/bin/env bash
set -euo pipefail

commit="67aea0d9416eec93ec058af3ff519e81af283950"
sha256="642bdb56f2ca9b49f1a7509156e5a75bf98dcd41aff59badc347fdf8ed124728"
url="https://github.com/Hexxeh/bc250-vrm-dkms/archive/${commit}.tar.gz"

mapfile -t kernels < <(find /usr/lib/modules -mindepth 1 -maxdepth 1 -type d -printf '%f\n')
if [[ "${#kernels[@]}" -ne 1 ]]; then
    echo "Expected exactly one kernel in /usr/lib/modules, found: ${kernels[*]:-none}" >&2
    exit 1
fi
kernel="${kernels[0]}"
kernel_build="/usr/lib/modules/${kernel}/build"
if [[ ! -f "${kernel_build}/Makefile" ]]; then
    echo "Kernel build files for ${kernel} are missing at ${kernel_build}" >&2
    exit 1
fi

make_args=()
tools=(make)
if grep -q '^CONFIG_CC_IS_CLANG=y' "${kernel_build}/.config"; then
    make_args+=(LLVM=1)
    tools+=(clang lld llvm)
else
    tools+=(gcc)
fi

missing=()
for tool in "${tools[@]}"; do
    if ! rpm -q "${tool}" >/dev/null 2>&1; then
        missing+=("${tool}")
    fi
done
if [[ "${#missing[@]}" -gt 0 ]]; then
    dnf5 -y install "${missing[@]}"
fi

workdir="$(mktemp -d)"
curl -fsSL -o "${workdir}/source.tar.gz" "${url}"
echo "${sha256}  ${workdir}/source.tar.gz" | sha256sum -c -
tar -xzf "${workdir}/source.tar.gz" -C "${workdir}"
source_dir="${workdir}/bc250-vrm-dkms-${commit}"

make -C "${kernel_build}" M="${source_dir}" "${make_args[@]}" modules

install -D -m 0644 "${source_dir}/bc250_vrm.ko" "/usr/lib/modules/${kernel}/extra/bc250-vrm/bc250_vrm.ko"
install -D -m 0644 "${source_dir}/LICENSE" /usr/share/licenses/bc250-vrm/LICENSE
depmod -a "${kernel}"
modinfo -k "${kernel}" bc250_vrm

rm -rf "${workdir}"
if [[ "${#missing[@]}" -gt 0 ]]; then
    dnf5 -y remove "${missing[@]}"
fi
