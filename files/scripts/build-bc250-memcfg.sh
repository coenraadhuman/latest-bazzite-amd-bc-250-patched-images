#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/pinned-source.sh"

commit="222420fbaeedadb7894fb0a782bdb61fa7b084af"
sha256="319c78280a8dbba2ebabe274f45b5a0222399b393b5f119824e716d56dd8d4a4"
url="https://github.com/fanoush/bc250_memcfg/archive/${commit}.tar.gz"

add_build_tools make gcc gcc-c++
source_dir="$(fetch_pinned_source "${url}" "${sha256}" "bc250_memcfg-${commit}")"

make -C "${source_dir}"

install -D -m 0755 "${source_dir}/bc250memcfg" /usr/libexec/bc250-memcfg
install -D -m 0644 "${source_dir}/LICENSE" /usr/share/licenses/bc250-memcfg/LICENSE

clean_up_build "${source_dir}"
