#!/usr/bin/env bash

shopt -s inherit_errexit

build_tools_added=()

add_build_tools() {
    local tool
    for tool in "$@"; do
        rpm -q "${tool}" >/dev/null 2>&1 || build_tools_added+=("${tool}")
    done
    if (( ${#build_tools_added[@]} > 0 )); then
        dnf5 -y install "${build_tools_added[@]}"
    fi
}

fetch_pinned_source() {
    local url="$1" sha256="$2" directory="$3" workdir
    workdir="$(mktemp -d)"
    curl -fsSL -o "${workdir}/source.tar.gz" "${url}"
    echo "${sha256}  ${workdir}/source.tar.gz" | sha256sum -c - >&2
    tar -xzf "${workdir}/source.tar.gz" -C "${workdir}"
    echo "${workdir}/${directory}"
}

clean_up_build() {
    rm -rf "$(dirname "$1")"
    if (( ${#build_tools_added[@]} > 0 )); then
        dnf5 -y remove "${build_tools_added[@]}"
    fi
}
