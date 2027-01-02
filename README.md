<!-- SPDX-FileCopyrightText: 2026-2027 VectorFrost contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# VectorFrost GNOME Terminal

[![Version v1.0.0](https://img.shields.io/badge/version-v1.0.0-126E78)](https://github.com/obriante/VectorFrost-GNOME-Terminal/tree/v1.0.0) [![Verification](https://github.com/obriante/VectorFrost-GNOME-Terminal/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/obriante/VectorFrost-GNOME-Terminal/actions/workflows/verify.yml) [![License GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-147D72)](LICENSE)

Apply the VectorFrost terminal palette to a separate profile.

![GNOME Terminal with the VectorFrost palette and a Zsh session.](screenshots/gnome-terminal.png)

GNOME Terminal with the VectorFrost palette and a Zsh session. Captured in an Arch Linux VM running GNOME Classic 51.2 with the full VectorFrost profile.

## Installation

Use the included installer with a regular account and the default home directory layout. For the full desktop, use [VectorFrost Arch](https://github.com/obriante/VectorFrost-Arch). Both projects use the same paths. Choose one method per component.

### Prerequisites

Use an up-to-date Arch system and Git with SHA-256 repository support. `git clone` downloads the project and `cd` opens its directory. Skip those two steps if you already have the checkout open. Run `pacman` to install the required packages. The `--needed` flag skips up-to-date packages. Only package installation needs sudo.

```bash
git clone --branch v1.0.0 --single-branch https://github.com/obriante/VectorFrost-GNOME-Terminal.git
cd VectorFrost-GNOME-Terminal
sudo pacman -S --needed bash coreutils diffutils gnome-terminal dconf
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

## Dependencies

The install command combines build and runtime requirements. Use the test packages when running checks locally.

| Role | Packages |
|---|---|
| Runtime | gnome-terminal, dconf |
| Build | bash, coreutils, diffutils |
| Additional test packages | python, dbus |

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
