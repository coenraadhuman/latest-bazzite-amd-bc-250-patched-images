#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/pinned-source.sh"

commit="15476479b83d03c2a584ecd0fab3088c62c6b2bf"
sha256="097e2902f38459f2f1576db0760ed64f5c5b175b72f475756f1332a6fb2605c9"
url="https://github.com/coenraadhuman/cyan-skillfish-governor/archive/${commit}.tar.gz"
binary=/usr/bin/cyan-skillfish-governor-smu

if ! rpm -q cyan-skillfish-governor-smu >/dev/null; then
    echo "cyan-skillfish-governor-smu isn't installed, so there is no governor to replace" >&2
    exit 1
fi

add_build_tools cargo rust gcc libdrm-devel
source_dir="$(fetch_pinned_source "${url}" "${sha256}" "cyan-skillfish-governor-${commit}")"

CYAN_SKILLFISH_GOVERNOR_VERSION="fork-${commit:0:7}" \
    CARGO_HOME="$(dirname "${source_dir}")/cargo" \
    cargo build --release --locked --manifest-path "${source_dir}/Cargo.toml"

install -m 0755 "${source_dir}/target/release/cyan-skillfish-governor-smu" "${binary}"
install -m 0755 "${source_dir}/scripts/cyan-skillfish-performance-mode" /usr/bin/cyan-skillfish-performance-mode
install -D -m 0644 "${source_dir}/LICENSE" /usr/share/licenses/bc250-governor/LICENSE
"${binary}" --version

clean_up_build "${source_dir}"
