#!/usr/bin/env bash
set -euo pipefail

package="terra-mangohud"
built="/tmp/bc250-mangohud"

if ! version="$(rpm -q --qf '%{VERSION}-%{RELEASE}' "${package}.x86_64")"; then
    echo "${package} isn't installed, so there is no MangoHud to patch"
    rm -rf "${built}"
    exit 0
fi

rpm_file="${built}/${package}-${version}.x86_64.rpm"
if [[ -f "${rpm_file}" ]] && rpm -Uvh --nosignature --replacepkgs --replacefiles "${rpm_file}"; then
    echo "Installed ${package} ${version} with the BC-250 sensor patch"
else
    echo "WARNING: no patched ${package} ${version} to install, the image keeps the stock MangoHud" >&2
fi

rm -rf "${built}"
