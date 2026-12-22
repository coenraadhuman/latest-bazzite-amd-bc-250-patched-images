from __future__ import annotations

import argparse
import json
import subprocess


def add_board_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--host", help="ssh destination of the board, such as user@192.168.1.20; omit to run on the board")
    parser.add_argument("--identity", help="ssh private key to log in with")


def runner(host: str | None, identity: str | None):
    def run(command: str) -> str:
        if host:
            ssh = ["ssh", *(["-i", identity] if identity else []), host, command]
            result = subprocess.run(ssh, text=True, capture_output=True)
        else:
            result = subprocess.run(["bash", "-c", command], text=True, capture_output=True)
        return result.stdout.strip()

    return run


def booted_image(run) -> dict:
    status = json.loads(run("rpm-ostree status --booted --json") or '{"deployments": []}')
    return next((d for d in status["deployments"] if d.get("booted")), {})
