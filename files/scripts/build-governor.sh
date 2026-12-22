#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/pinned-source.sh"

commit="61f97b805b3c73eaecd3a03eb923e616e2cc3e66"
sha256="8e4b294b8596edca7b6b1e2d7dfcb35f2d361ba11c8a2fb9aa955c4e8e3f6868"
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
