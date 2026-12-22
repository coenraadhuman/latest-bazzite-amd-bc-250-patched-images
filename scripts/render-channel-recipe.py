#!/usr/bin/env python3
"""Render a BlueBuild recipe for a specific Bazzite channel and package name."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def replace_prefixed_line(lines: list[str], prefix: str, replacement: str) -> list[str]:
    replaced = False
    rendered: list[str] = []

    for line in lines:
        if line.startswith(prefix):
            rendered.append(replacement)
            replaced = True
        else:
            rendered.append(line)

    if not replaced:
        raise SystemExit(f"Could not find required line starting with {prefix!r}.")

    return rendered


def add_block(lines: list[str], key: str, entries: list[str]) -> list[str]:
    if not entries:
        return lines
    if any(line.startswith(f"{key}:") for line in lines):
        raise SystemExit(f"The recipe already has {key}; merge them in render-channel-recipe.py.")
    insert_at = next(index for index, line in enumerate(lines) if line.startswith("image-version:")) + 1
    return lines[:insert_at] + [f"{key}:", *entries] + lines[insert_at:]


def label_entries(labels: list[str]) -> list[str]:
    entries: list[str] = []
    for label in labels:
        key, separator, value = label.partition("=")
        if not separator or not key:
            raise SystemExit(f"Invalid label {label!r}, expected KEY=VALUE.")
        entries.append(f"  {key}: {json.dumps(value)}")
    return entries


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--channel", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--label", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("--alt-tag", action="append", default=[], metavar="TAG", help="Publish under this tag instead of latest.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    lines = args.recipe.read_text(encoding="utf-8").splitlines()
    lines = replace_prefixed_line(lines, "name:", f"name: {args.name}")
    lines = replace_prefixed_line(lines, "image-version:", f"image-version: {args.channel}")
    lines = [
        line.replace(" stable image ", f" {args.channel} image ")
        if line.startswith("description:")
        else line
        for line in lines
    ]
    lines = add_block(lines, "labels", label_entries(args.label))
    lines = add_block(lines, "alt-tags", [f"  - {tag}" for tag in args.alt_tag])

    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Rendered {args.output} for {args.name}:{args.channel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
