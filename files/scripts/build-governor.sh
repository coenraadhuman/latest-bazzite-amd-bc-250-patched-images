#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/pinned-source.sh"

commit="fbc85a358e30cdd27dbfadfb1bc09c546a3912fc"
sha256="fd993df8eb4ccc1152dddcc8c6035e556a9b8ec4a37f55fe6e39353008c8a558"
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
