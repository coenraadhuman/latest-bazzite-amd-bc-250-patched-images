#!/usr/bin/env bash
set -euo pipefail

profile=/usr/share/steamos-manager/devices/bc-250.toml
remote=/usr/share/bc250-game-mode-gpu/bc250-governor.toml
link=/etc/steamos-manager/remotes.d/bc250-governor.toml

if ! grep -q '^driver = "amdgpu"$' "${profile}"; then
    echo "${profile} has no 'driver = \"amdgpu\"' line to replace:" >&2
    cat "${profile}" >&2
    exit 1
fi
sed -i 's/^driver = "amdgpu"$/driver = "none"/' "${profile}"

test -f "${remote}"
mkdir -p "$(dirname "${link}")"
ln -sf "${remote}" "${link}"
grep -n '^driver' "${profile}"
ls -l "${link}"
