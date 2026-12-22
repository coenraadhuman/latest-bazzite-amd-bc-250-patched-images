#!/usr/bin/env bash
set -euo pipefail

platform=/usr/share/steamos-manager/platform.toml
deck_unit="jupiter-fan-control.service"
unit="bc250-fan.service"

if ! grep -q "^systemd = \"${deck_unit}\"$" "${platform}"; then
    echo "${platform} has no '${deck_unit}' fan control line to replace:" >&2
    cat "${platform}" >&2
    exit 1
fi
sed -i "s/^systemd = \"${deck_unit}\"$/systemd = \"${unit}\"/" "${platform}"

test -f "/usr/lib/systemd/system/${unit}"
grep -n -A1 '^\[fan_control\]' "${platform}"
