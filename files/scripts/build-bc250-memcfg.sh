#!/usr/bin/env bash
set -euo pipefail

commit="222420fbaeedadb7894fb0a782bdb61fa7b084af"
sha256="319c78280a8dbba2ebabe274f45b5a0222399b393b5f119824e716d56dd8d4a4"
url="https://github.com/fanoush/bc250_memcfg/archive/${commit}.tar.gz"

missing=()
for tool in make gcc gcc-c++; do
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
source_dir="${workdir}/bc250_memcfg-${commit}"

make -C "${source_dir}"

install -D -m 0755 "${source_dir}/bc250memcfg" /usr/libexec/bc250-memcfg
install -D -m 0644 "${source_dir}/LICENSE" /usr/share/licenses/bc250-memcfg/LICENSE

rm -rf "${workdir}"
if [[ "${#missing[@]}" -gt 0 ]]; then
    dnf5 -y remove "${missing[@]}"
fi
