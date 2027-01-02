<!-- SPDX-FileCopyrightText: 2026-2027 VectorFrost contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# VectorFrost GNOME Terminal

[![Verification](https://github.com/obriante/VectorFrost-GNOME-Terminal/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/obriante/VectorFrost-GNOME-Terminal/actions/workflows/verify.yml) [![License GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-147D72)](LICENSE)

Apply the VectorFrost terminal palette to a separate profile.

![GNOME Terminal with the VectorFrost palette and a Zsh session.](screenshots/gnome-terminal.png)

This profile changes colors only. It keeps the system font and your selected shell. The Zsh prompt in the screenshot is separate. Captured in an Arch Linux VM running GNOME Classic 51.2 with the full VectorFrost profile.

## Installation

Choose one installation method. Use the source instructions below for a per-user installation.

### Arch package

If you installed `vectorfrost-gnome-terminal`, skip the per-user installation and removal steps.

Run `vectorfrost-gnome-terminal` in your desktop session to import the profile. Use `vectorfrost-gnome-terminal --verify` to check it. Run `vectorfrost-gnome-terminal --uninstall` before removing the package.

Remove the package with `sudo pacman -R vectorfrost-gnome-terminal`.

### Source prerequisites

Use an up-to-date Arch system and Git with SHA-256 repository support. `git clone` downloads the project and `cd` opens its directory. Skip those two steps if you already have the checkout open. Run `pacman` to install the required packages. The `--needed` flag skips up-to-date packages. Only package installation needs sudo.

```bash
git clone --depth 1 https://github.com/obriante/VectorFrost-GNOME-Terminal.git
cd VectorFrost-GNOME-Terminal
sudo pacman -S --needed gnome-terminal glib2 dconf bash coreutils diffutils
```

### Run the installer

Imports a new VectorFrost profile into GNOME Terminal and preserves your default profile. Run this in your GNOME session. Run the Bash installer from the checkout as your desktop user. It uses Bash and `sha256sum` from GNU coreutils. The record stores the profile UUID and the SHA-256 digest of its dconf settings. Removal stops if the profile was edited, is the default or is the only profile. Run the commands below to check for conflicts, install the component and verify the result.

```bash
./install.sh --check
./install.sh
./install.sh --verify
```

Keep the checkout for removal. Running the installer again verifies the existing installation. The installation record is stored in `~/.local/state/vectorfrost-gnome-terminal/install.sha256`. If a target already exists, resolve the conflict before retrying.

### Verification

Follow [Activate](#activate). Open a window using the VectorFrost profile and check the palette.

## Palette contrast

ANSI black (0) uses blue-gray `#708399` on `#101720`. This is the lowest text contrast among the 16 ANSI foregrounds at 4.63:1. Bright black (8) remains `#899bae`. Programs that set their own backgrounds can produce different contrast ratios.

## Dependencies

The source installation command includes the runtime and setup tools. You can skip the Git clone if you already have the sources. Install the extra test tools if you run the checks below.

| Role | Arch packages |
|---|---|
| Runtime | `gnome-terminal`, `glib2`, `dconf`, `bash`, `coreutils`, `diffutils` |
| Source setup | None |
| Additional test packages | `python`, `dbus` |

## Activate

Select VectorFrost in GNOME Terminal. Switch to another profile before uninstalling. If VectorFrost is your default, choose another default first.

## Uninstall

Close the component and undo any activation changes or shortcuts you added. Run `./install.sh --uninstall` from the checkout. Removal stops if managed content has changed. Keep your edits separately and restore the installed version before retrying. System packages stay installed.

## Testing

From the project root, run these checks with the listed dependencies installed.

```bash
python3 -IB tests/test_gnome_terminal.py
```

GitHub Actions tests installation, verification and removal in an isolated home. Check desktop activation in your GNOME session.

## Author and license

[Orazio Briante](AUTHOR)

Copyright © 2026–2027 VectorFrost contributors.

Original VectorFrost GNOME Terminal material is available under the GNU General Public License, version 3 or any later version, without warranty. See [LICENSE](LICENSE) for the full terms. External applications, libraries, plugins and third-party elements visible in the screenshot retain their respective licenses.
