#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime
import json
import shlex
import subprocess
from pathlib import Path

DOC = Path(__file__).resolve().parent.parent / "docs" / "test-machine.md"
HEADING = "## Software"
IMAGE_KARGS = ("amd_iommu", "mitigations", "ttm.pages_limit")
STATUSES = ("OK", "OFF", "WARN", "FAIL")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Measure a BC-250 and rewrite the Software section of docs/test-machine.md")
    parser.add_argument("--host", help="ssh destination of the board, such as user@192.168.1.20; omit to run on the board")
    parser.add_argument("--identity", help="ssh private key to log in with")
    parser.add_argument("--doc", type=Path, default=DOC)
    return parser.parse_args()


def runner(host: str | None, identity: str | None):
    def run(command: str) -> str:
        if host:
            ssh = ["ssh", *(["-i", identity] if identity else []), host, command]
            result = subprocess.run(ssh, text=True, capture_output=True)
        else:
            result = subprocess.run(["bash", "-c", command], text=True, capture_output=True)
        return result.stdout.strip()

    return run


def gigabytes(byte_count: int) -> str:
    return f"{byte_count / 2**30:.1f}".removesuffix(".0") + " GB"


def first_number(text: str) -> int:
    return int(text.split()[0]) if text else 0


def booted_image(run) -> dict:
    status = json.loads(run("rpm-ostree status --booted --json") or '{"deployments": []}')
    return next((d for d in status["deployments"] if d.get("booted")), {})


def image_cell(deployment: dict) -> str:
    reference = deployment.get("container-image-reference", "unknown")
    transport, _, image = reference.partition(":")
    verified = "signature-verified" if transport == "ostree-image-signed" else "not signature-verified"
    return f"`{image.removeprefix('docker://')}`, {verified}"


def image_kargs(cmdline: str) -> str:
    kept = [arg for arg in cmdline.split() if arg.split("=", 1)[0] in IMAGE_KARGS]
    return f"`{' '.join(kept)}`" if kept else "none"


def swap_cell(run) -> str:
    swaps = [line.split() for line in run("swapon --show=NAME,TYPE,SIZE --noheadings").splitlines()]
    files = [size for _, kind, size in swaps if kind == "file"]
    zswap = run("cat /sys/module/zswap/parameters/enabled") == "Y"
    if zswap and files:
        return f"zswap with a {files[0]} swap file"
    return ", ".join(" ".join(fields) for fields in swaps) or "none"


def check_cell(run) -> str:
    results = [line.split(None, 1) for line in run("/usr/libexec/bc250-check").splitlines()]
    results = [fields for fields in results if len(fields) == 2 and fields[0] in STATUSES]
    if not results:
        return "not available"
    problems = [f"{status} {detail}" for status, detail in results if status != "OK"]
    return "; ".join(problems).replace("|", "\\|") if problems else "every fix `OK`"


def software_section(run) -> list[str]:
    deployment = booted_image(run)
    vram = first_number(run("cat /sys/class/drm/card*/device/mem_info_vram_total"))
    gtt = first_number(run("cat /sys/class/drm/card*/device/mem_info_gtt_total"))
    ram = first_number(run("awk '/MemTotal/ {print $2}' /proc/meminfo")) * 1024
    rows = [
        ("Image", image_cell(deployment)),
        ("Bazzite version", deployment.get("version", "unknown")),
        ("Kernel", f"`{run('uname -r')}`"),
        ("Kernel arguments added by the image", image_kargs(run("cat /proc/cmdline"))),
        ("RAM seen by Linux", gigabytes(ram)),
        ("Fixed VRAM, and RAM the GPU can borrow (GTT)", f"{gigabytes(vram)}, up to {gigabytes(gtt)}"),
        ("Swap", swap_cell(run)),
        ("`ujust bc250-check`", check_cell(run)),
    ]
    today = datetime.date.today().strftime("%d-%m-%Y")
    return [
        HEADING,
        "",
        f"Measured on {today} with `scripts/test-machine-report.py`. These move on with Bazzite `stable`.",
        "",
        "| Item | Value |",
        "| --- | --- |",
        *(f"| {item} | {value} |" for item, value in rows),
        "",
    ]


def replace_section(doc: Path, section: list[str]) -> None:
    lines = doc.read_text(encoding="utf-8").splitlines()
    start = lines.index(HEADING)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    doc.write_text("\n".join(lines[:start] + section + lines[end:]) + "\n", encoding="utf-8")


def main() -> int:
    args = parse_args()
    run = runner(args.host, args.identity)
    replace_section(args.doc, software_section(run))
    print(f"Updated the Software section of {args.doc} from {shlex.quote(args.host or 'this machine')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
