#!/usr/bin/env bash
set -euo pipefail

package="terra-mangohud"
patch_name="mangohud-bc250.patch"
patch_file="$(dirname "${BASH_SOURCE[0]}")/patches/${patch_name}"
output="/out/bc250-mangohud"

mkdir -p "${output}"

if ! version="$(rpm -q --qf '%{VERSION}-%{RELEASE}' "${package}.x86_64")"; then
    echo "${package} isn't installed, so there is no MangoHud to patch"
    exit 0
fi

releasever="$(rpm -E '%fedora')"
for repo in extras-source mesa; do
    cat >"/etc/yum.repos.d/bc250-terra-${repo}.repo" <<EOF
[bc250-terra-${repo}]
name=Terra ${releasever} ${repo}
baseurl=https://repos.fyralabs.com/terra${releasever}-${repo}
gpgcheck=1
repo_gpgcheck=1
gpgkey=https://repos.fyralabs.com/terra${releasever}-${repo}/key.asc
enabled=0
EOF
done

workdir="$(mktemp -d)"
topdir="${workdir}/rpmbuild"
dnf_options=(-y --setopt=disable_excludes=* --enablerepo=bc250-terra-mesa)

patched_build() {
    local spec="${topdir}/SPECS/${package}.spec" last_patch mangoapp
    dnf5 "${dnf_options[@]}" install rpm-build dnf5-plugins || return 1
    dnf5 -y download --source --enablerepo=bc250-terra-extras-source --destdir="${workdir}/source" "${package}-${version}" || return 1
    find "${workdir}/source" -name '*.src.rpm' -exec rpm -i --define "_topdir ${topdir}" {} + || return 1
    cp "${patch_file}" "${topdir}/SOURCES/${patch_name}"
    last_patch="$(grep -n '^Patch[0-9]*:' "${spec}" | tail -n 1 | cut -d: -f1)"
    sed -i "${last_patch:-$(grep -n '^Source0:' "${spec}" | cut -d: -f1)}a Patch1000: ${patch_name}" "${spec}"
    dnf5 "${dnf_options[@]}" builddep "${spec}" || return 1
    rpmbuild -bb --noclean --define "_topdir ${topdir}" --target x86_64 --without tests "${spec}" || return 1
    mangoapp="$(find "${topdir}" -path '*BUILDROOT*/usr/bin/mangoapp' -type f | head -n 1)"
    [[ -n "${mangoapp}" ]] && grep -aq bc250_vrm "${mangoapp}"
}

if patched_build; then
    cp "${topdir}/RPMS/x86_64/${package}-${version}.x86_64.rpm" "${output}/"
    echo "Built ${package} ${version} with the BC-250 sensor patch"
else
    echo "WARNING: the BC-250 MangoHud patch didn't build for ${package} ${version}, the image keeps the stock MangoHud" >&2
fi
