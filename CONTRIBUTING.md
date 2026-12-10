# Contributing

Thanks for helping. These images aim to make the AMD BC-250 work out of the box with Bazzite, and right now I test them on one board, [my own](docs/test-machine.md). Results from other boards are the most useful thing you can give, even if you never write a line of code.

## Ways to help

### Share your results

Tell me how the images run on your board, especially if it differs from mine: another BIOS, power supply, adapter, display, desktop or image. Open an issue with:

- the output of the commands in [Compare your own board](docs/test-machine.md#compare-your-own-board), including `ujust bc250-check`;
- your power supply, cooling and display adapter;
- what worked, what didn't, and the games you tried.

### Report a problem

Open an issue with:

- the image you're on, from `rpm-ostree status --booted`;
- the output of `ujust bc250-check`;
- what you did, what you expected and what happened;
- the log of the fix involved, for example `journalctl -b -u bc250-hardware-setup` or `journalctl -b --user -u bc250-cec`.

Remove anything personal from logs before you post them, such as serial numbers, network names and MAC addresses.

### Suggest or add a fix

Open an issue before you start, so we can agree on the approach. Link the source: the [BC-250 guide](https://elektricm.github.io/amd-bc250-docs/), a community project, a Discord thread or your own testing.

### Improve the docs

Typos, unclear steps and outdated information are always welcome as a pull request.

## What makes a good fix

- **On by default, with a way to turn it off.** Every fix ships turned on and comes with a `ujust bc250-<name>` command to turn it off and back on.
- **Opt-in instead when it's risky.** A fix stays off by default when it could harm the hardware or the CMOS settings, such as an overclock, or when it breaks real games.
- **No custom kernel.** The images are the official Bazzite `stable` image with fixes layered on top. Kernel modules are built for Bazzite's own kernel at build time.
- **Safe on other hardware.** A fix checks that it's running on a BC-250 and does nothing otherwise.
- **Tested on a BC-250.** Say which board, BIOS and image you tested on, and what you checked.
- **One fix per pull request.** It keeps reviews and reverts simple.

## Where things go

| What | Where |
| --- | --- |
| Files installed into the image | `files/system/`, which maps to `/` in the image |
| Scripts that run while the image is built | `files/scripts/`, listed in the `script` module of `recipes/bc250-common.yml`. `pinned-source.sh` downloads and checks a pinned source archive |
| Services to enable, kernel arguments, packages | `recipes/bc250-common.yml`, shared by all six images |
| The fix itself | `files/system/usr/libexec/bc250-<name>`, with `enable`, `disable`, `status` and `check` actions. It sources `bc250-lib` for the `OK`, `WARN` and `FAIL` lines and shared lookups, and asks for `sudo` itself when an action needs root |
| The `ujust bc250-*` command | A one-line recipe in `files/justfiles/bc250.just` that calls the script, with a `[doc()]` line and `[group("bc250")]` |
| The fix's line in `ujust bc250-check` | The script's `check` action. Add the fix's name to the list in `files/system/usr/libexec/bc250-check` |
| What the fix does, how to check it, how to turn it off | A section in `docs/fixes.md` |
| The one-line summary | "What every image adds" in `README.md`, which the release notes copy, and the row in `docs/compared-with-upstream.md` |
| Third-party code or files | A `NOTICE` entry with the project, licence and copyright |

## Conventions

- **No comments** in any file, apart from a script's shebang line. Use clear names and small functions instead.
- **Shell formatting** follows `shfmt --indent 4 --case-indent`: four spaces, with `case` branches indented.
- **Bash scripts** start with `#!/usr/bin/bash` and `set -euo pipefail`, or `set -uo pipefail` when a failing command must not stop the script.
- **Docs** are written in British English, with dates as DD-MM-YYYY. Write for the person using the board: what a fix does, how to check it and how to change it. Leave out implementation details they don't need.
- **Settings and markers** the fixes keep on the board live in `/etc/bc250/`, or `~/.config/bc250/` for user services.

## Testing

Every pull request runs a quick check in CI. It runs `bash -n` and `shellcheck` on the shell scripts, following the shared `bc250-lib` and `pinned-source.sh` they source, checks their formatting with `shfmt`, makes sure there are no comments, and parses the recipes, the `ujust` commands, the Python scripts and the udev rules. It also checks that the links in the docs point to files and headings that exist. Finally it runs [habit-hooks](https://github.com/habit-hooks/homebrew-tap), which looks for code smells such as duplicated code, long files and functions with too many parameters. Run `scripts/check-doc-links.py` and `habit-hooks --all` to check the same things yourself.

The images themselves aren't built for pull requests. I build them after merging, and CI checks every published image with `bootc container lint`. Before you open a pull request:

- check your scripts with `bash -n`, and with `shellcheck --external-sources --source-path=SCRIPTDIR --source-path=files/system` if you have it;
- format your scripts with `shfmt --write --indent 4 --case-indent`;
- run your scripts on a BC-250. You can copy a script to `/tmp` on the board and run it from there, without building an image;
- for a change to the recipes, build the image with [BlueBuild](https://blue-build.org/) and rebase a board to it, if you can.

## Commits and pull requests

Commit subjects are short, lowercase and start with a type:

- `feat:` a new fix or command
- `fix:` a correction to an existing fix
- `docs:` documentation only
- `ci:` the build and release workflows
- `chore:` anything else that doesn't change the images

For example: `feat: add a fan curve that follows the hotter of the cpu and gpu`.

Use the commit subject as the pull request title. In the description, say what changed, why, and what you tested on which board.

You never need a signing key. Images are signed by CI after I merge.

## Security

If you find a security problem, for example with image signing, don't open a public issue. Report it privately through the repository's **Security** tab.

## Licence

By contributing, you agree that your contribution is licensed under the [MIT License](LICENSE). Third-party code keeps its own licence and needs a `NOTICE` entry.
