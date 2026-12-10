#!/usr/bin/env python3
"""Generate grouped GitHub release notes for published BC-250 images."""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

from bc250_packages import Repository
from ghcr_images import Registry, unique_package_commit_tag
from release_notes import Build, render_notes


def normalize_date(value: str | None) -> tuple[str, str]:
    if value is None:
        today = dt.datetime.now(dt.timezone.utc).date()
        return today.strftime("%Y%m%d"), today.strftime("%Y.%m.%d")

    raw = value.strip()
    match = re.fullmatch(r"(\d{4})[.-]?(\d{2})[.-]?(\d{2})", raw)
    if not match:
        raise SystemExit(f"Invalid date '{value}'. Use YYYY.MM.DD, YYYY-MM-DD, or YYYYMMDD.")

    y, m, d = match.groups()
    dt.date(int(y), int(m), int(d))
    return f"{y}{m}{d}", f"{y}.{m}.{d}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", required=True, help="GitHub/GHCR owner, for example coenraadhuman.")
    parser.add_argument("--repo", default="latest-bazzite-amd-bc-250-patched-images")
    parser.add_argument("--date", help="Release date as YYYY.MM.DD, YYYY-MM-DD, or YYYYMMDD. Defaults to UTC today.")
    parser.add_argument("--commit", help="Commit SHA to show in release notes.")
    parser.add_argument("--run-url", help="Workflow run URL to show in release notes.")
    parser.add_argument("--output", help="Write release notes to this file. Defaults to stdout.")
    parser.add_argument("--list-dates", action="store_true", help="List known publish dates, oldest first, and exit.")
    parser.add_argument("--print-package-commit-tag", action="store_true", help="Print the unique package commit tag for a date and exit.")
    parser.add_argument("--retries", type=int, default=8)
    parser.add_argument("--retry-delay", type=int, default=10)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    registry = Registry(owner=args.owner, retries=args.retries, retry_delay=args.retry_delay)

    if args.list_dates:
        for date_value in registry.list_dates():
            print(date_value)
        return 0

    date_ymd, date_display = normalize_date(args.date)
    entries = registry.collect_entries(date_ymd)
    if not entries:
        raise SystemExit(f"No package tags found for {date_display}.")

    if args.print_package_commit_tag:
        commit_tag = unique_package_commit_tag(entries)
        if commit_tag:
            print(commit_tag)
        return 0

    notes = render_notes(
        Repository(owner=args.owner, name=args.repo),
        Build(date_display=date_display, commit=args.commit, run_url=args.run_url),
        entries,
    )

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(notes, encoding="utf-8")
    else:
        sys.stdout.write(notes)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
