#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/pinned-source.sh"

commit="3001a066c33ea8b61a94b38851c9c1448cef1fcd"
sha256="4ddb10834603dd735deec8d60d4fb01c1338a2b109fbfa9048d79dd6de4e25f9"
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
