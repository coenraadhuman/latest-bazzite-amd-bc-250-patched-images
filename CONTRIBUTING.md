# Contributing

Thanks for helping make the BC-250 work out of the box with Bazzite. I test on one board, [my own](docs/test-machine.md), so results from other boards are the most useful thing you can give, even without writing code.

## Ways to help

| Help | Do |
| --- | --- |
| Share your results | Especially if your BIOS, PSU, adapter, display, desktop or image differs from mine. Open an issue with the [compare your own board](docs/test-machine.md#compare-your-own-board) output (incl. `ujust bc250-check`), your PSU, cooling and display adapter, and what worked, what didn't and which games. |
| Report a problem | Open an issue with your image (`rpm-ostree status --booted`), `ujust bc250-check` output, what you did, expected and got, and the fix's log (e.g. `journalctl -b -u bc250-hardware-setup` or `journalctl -b --user -u bc250-cec`). |
| Suggest or add a fix | Open an issue first to agree the approach. Link the source: the [BC-250 guide](https://elektricm.github.io/amd-bc250-docs/), a community project, a Discord thread or your own testing. |
| Improve the docs | Typos, unclear steps and outdated information are welcome as a pull request. |

Remove anything personal from logs before posting, such as serial numbers, network names and MAC addresses.

## What makes a good fix

- **On by default, with an off switch:** a `ujust bc250-<name>` command turns it off and on.
- **Opt-in when risky:** off by default if it could harm the hardware or CMOS settings (e.g. an overclock) or breaks real games.
- **No custom kernel:** official Bazzite `stable` with fixes on top. Kernel modules are built for Bazzite's kernel at build time.
- **Safe on other hardware:** it checks for a BC-250 and does nothing otherwise.
- **Tested on a BC-250:** say which board, BIOS and image, and what you checked.
- **One fix per pull request:** simpler reviews and reverts.

## Where things go

| What | Where |
| --- | --- |
| Files installed into the image | `files/system/`, mapped to `/` |
| Scripts run during the image build | `files/scripts/`, listed in the `script` module of `recipes/bc250-common.yml`. `pinned-source.sh` downloads and checks a pinned source archive. |
| Services, kernel arguments, packages | `recipes/bc250-common.yml`, shared by all six images |
| The fix | `files/system/usr/libexec/bc250-<name>` with `enable`, `disable`, `status` and `check`. It sources `bc250-lib` for `OK`/`WARN`/`FAIL` lines and shared lookups, and asks for `sudo` itself when needed. |
| The `ujust bc250-*` command | One-line recipe in `files/justfiles/bc250.just` calling the script, with `[doc()]` and `[group("bc250")]` |
| Its line in `ujust bc250-check` | The script's `check` action; add the name to the list in `files/system/usr/libexec/bc250-check` |
| What it does, how to check and turn it off | A section in `docs/fixes.md` |
| One-line summary | A row in the "What every image adds" table in `README.md` (copied into the release notes) and in `docs/compared-with-upstream.md` |
| Third-party code or files | A `NOTICE` entry with project, licence and copyright |

## Conventions

- **No comments** anywhere except a script's shebang. Use clear names and small functions.
- **Shell formatting:** `shfmt --indent 4 --case-indent` (four spaces, `case` branches indented).
- **Bash scripts** start with `#!/usr/bin/bash` and `set -euo pipefail`, or `set -uo pipefail` when a failing command mustn't stop the script.
- **Docs:** British English, dates as DD-MM-YYYY. Short sentences, tables where they fit. Write for the board's user: what a fix does, how to check and change it, no implementation details they don't need. Don't put versions, counts or other values that change in docs; link to where they're kept, or date them. The test machine's software is generated with `scripts/test-machine-report.py`.
- **Settings and markers** on the board live in `/etc/bc250/`, or `~/.config/bc250/` for user services.

## Testing

CI checks every pull request:

| Check | Tool |
| --- | --- |
| Shell syntax and lint, following the sourced `bc250-lib` and `pinned-source.sh` | `bash -n`, `shellcheck` |
| Shell formatting | `shfmt` |
| No comments | `grep` |
| Recipes, `ujust` commands, Python scripts and udev rules parse | PyYAML, `just --list`, `py_compile`, `udevadm verify` |
| Doc links point to existing files and headings | `scripts/check-doc-links.py` |
| Code smells: duplication, long files, too many parameters | [habit-hooks](https://github.com/habit-hooks/homebrew-tap) (`habit-hooks --all`) |

Images aren't built for pull requests. I build them after merging, and CI checks each built image with `bootc container lint`. Before a pull request:

- check scripts with `bash -n`, and `shellcheck --external-sources --source-path=SCRIPTDIR --source-path=files/system` if you have it;
- format them with `shfmt --write --indent 4 --case-indent`;
- run `scripts/check-doc-links.py` and `habit-hooks --all`;
- run your scripts on a BC-250 (copy to `/tmp` on the board, no image build needed);
- for recipe changes, build with [BlueBuild](https://blue-build.org/) and rebase a board to it, if you can.

## Commits and pull requests

Short, lowercase subjects starting with a type:

| Type | For |
| --- | --- |
| `feat:` | A new fix or command |
| `fix:` | A correction to an existing fix |
| `docs:` | Documentation only |
| `ci:` | Build and release workflows |
| `chore:` | Anything else that doesn't change the images |

Example: `feat: add a fan curve that follows the hotter of the cpu and gpu`. Use the subject as the pull request title; describe what changed, why, and what you tested on which board.

## Releases

Bazzite updates reach users by themselves. Only a change from this repository waits for a test on a BC-250:

| What changed | What CI does | Tag |
| --- | --- | --- |
| A new Bazzite `stable`, nothing waiting for a test | Builds from `main` and releases | `latest` and `testing` |
| A commit here that changes the images | Builds from `main` | `testing` only |
| A new Bazzite `stable` while a change is waiting | Builds twice: the commit `latest` was built from on the new Bazzite, and `main` on the new Bazzite | `latest`, and `testing` |

A change leaves `testing` in two steps:

| Step | What | Who |
| --- | --- | --- |
| Test | My [test machine](docs/test-machine.md) follows `testing`. `scripts/test-on-board.py --host <user@board>` checks it runs that image, `ujust bc250-check` passes, no service failed and the GPU driver logged no resets | Me |
| Promote | The "Promote tested images" workflow moves `latest` to the tested images and publishes the release | Me, from the Actions tab |

The release is named after the images' Bazzite version (e.g. `45.20261215`), and the images are tagged with it. A new Bazzite base makes a new release. A change here on the same Bazzite updates that release and moves its tag. The notes group the commits since the previous release by type, so the commit subject is what users read. `scripts/publish-release.py` without `--publish` writes the notes to `release-preview/` for a preview, and `scripts/promote-testing.py` without `--publish` lists what would be promoted.

You never need a signing key: CI signs images after I merge.

## Security

Report security problems, such as with image signing, privately through the repository's **Security** tab, not in a public issue.

## Licence

By contributing, you agree that your contribution is licensed under the [MIT License](LICENSE). Third-party code keeps its own licence and needs a `NOTICE` entry.
