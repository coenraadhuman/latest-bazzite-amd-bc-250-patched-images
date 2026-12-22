#!/usr/bin/env python3
"""Check that a BC-250 runs the image on :testing and that it is healthy, before promoting it to :latest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re

from board import add_board_arguments, booted_image, runner
from ghcr_images import TESTING_TAG

GPU_TROUBLE = re.compile(r"amdgpu.*(timeout|GPU reset|ring .* timed out|Failed to initialize)", re.IGNORECASE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    add_board_arguments(parser)
    return parser.parse_args()


def published_digests(run, image: str) -> list[str]:
    raw = run(f"skopeo inspect --raw docker://{image}")
    if not raw:
        return []
    manifest = json.loads(raw)
    platforms = [entry["digest"] for entry in manifest.get("manifests", [])]
    return platforms or [f"sha256:{hashlib.sha256(raw.encode()).hexdigest()}"]


def image_problems(run) -> list[str]:
    deployment = booted_image(run)
    reference = deployment.get("container-image-reference", "")
    image = reference.rpartition("docker://")[2]
    if not image.endswith(f":{TESTING_TAG}"):
        return [f"The board runs {image or 'an unknown image'}, not a :{TESTING_TAG} image. Rebase it first, see docs/test-machine.md."]
    booted = deployment.get("container-image-reference-digest", "")
    published = published_digests(run, image)
    if not published:
        return [f"Could not read the digests of {image} from the registry."]
    if booted not in published:
        return [f"The board runs {booted}, but :{TESTING_TAG} is {' or '.join(published)}. Update and reboot it: ujust update"]
    print(f"Image: {image} at {booted}")
    return []


def check_problems(run) -> list[str]:
    output = run("/usr/libexec/bc250-check")
    print(output)
    failed = [line.strip() for line in output.splitlines() if line.split()[:1] == ["FAIL"]]
    if "All checks passed." not in output and not failed:
        return ["ujust bc250-check did not finish."]
    return failed


def unit_problems(run) -> list[str]:
    failed = run("systemctl --failed --no-legend --plain").splitlines()
    return [f"Failed unit: {line.split()[0]}" for line in failed if line.strip()]


def gpu_problems(run) -> list[str]:
    kernel_log = run("journalctl --boot --dmesg --no-pager --output=cat")
    return [f"Kernel log: {line}" for line in kernel_log.splitlines() if GPU_TROUBLE.search(line)]


def main() -> int:
    args = parse_args()
    run = runner(args.host, args.identity)
    problems = image_problems(run)
    if not problems:
        problems = check_problems(run) + unit_problems(run) + gpu_problems(run)
    if problems:
        print("\nNot ready to promote:")
        for problem in problems:
            print(f"  {problem}")
        return 1
    print(f"\nThe board is healthy on :{TESTING_TAG}. Play a game for a while, then promote: Actions, Promote tested images, Run workflow.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
