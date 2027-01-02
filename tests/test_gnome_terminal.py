# SPDX-FileCopyrightText: 2027 VectorFrost contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the actual installer in a temporary home on private D-Bus sessions."""

import ast
import configparser
import hashlib
import subprocess
import tempfile
from pathlib import Path


def check_contrast(background, colors):
    """Check every ANSI foreground against the default background."""

    def luminance(rgb):
        channels = bytes.fromhex(rgb.removeprefix("#"))
        assert len(channels) == 3
        red, green, blue = (
            v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
            for v in (channel / 255 for channel in channels)
        )
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue

    assert len(colors) == len(set(colors)) == 16
    assert luminance(colors[0]) < luminance(colors[8])
    for index, color in enumerate(colors):
        low, high = sorted((luminance(background), luminance(color)))
        assert (high + 0.05) / (low + 0.05) >= 4.5, (index, color)


def check_profile(state, env, run):
    """Check the profile digest and protect modified or active profiles."""

    def session(*args):
        return subprocess.check_output(
            ["/usr/bin/dbus-run-session", "--", *args], env=env, text=True
        ).strip()

    record = state.read_bytes()
    digest, key = record.decode().strip().split("  ")
    folder = f"/org/gnome/terminal/legacy/profiles:/:{key}/"
    content = session("dconf", "dump", folder)
    assert (
        "palette=" in content and hashlib.sha256(content.encode()).hexdigest() == digest
    )
    settings = configparser.ConfigParser(interpolation=None)
    settings.read_string(content)
    check_contrast(
        ast.literal_eval(settings["/"]["background-color"]),
        ast.literal_eval(settings["/"]["palette"]),
    )
    schema = "org.gnome.Terminal.ProfilesList"
    default = session("gsettings", "get", schema, "default")
    profiles = session("gsettings", "get", schema, "list")
    session("gsettings", "set", schema, "default", key)
    run("--uninstall", ok=False)
    session("gsettings", "set", schema, "default", default)
    session("gsettings", "set", schema, "list", f"['{key}']")
    run("--uninstall", ok=False)
    session("gsettings", "set", schema, "list", profiles)
    session("dconf", "write", folder + "visible-name", "'Edited'")
    run("--verify", ok=False)
    run("--uninstall", ok=False)
    assert session("gsettings", "get", schema, "list") == profiles
    session("dconf", "write", folder + "visible-name", "'VectorFrost'")
    run("--verify")


def check_installation(home):
    project = Path(__file__).resolve().parents[1]
    if not (project / "src/terminal.dconf").is_file():
        raise SystemExit("Run this test in the standalone GNOME Terminal checkout")
    tools = home / "bin"
    tools.mkdir()
    for tool in "bash dirname realpath sha256sum cut cmp chmod rm mkdir cat gsettings dconf dbus-daemon".split():
        (tools / tool).symlink_to(Path("/usr/bin") / tool)
    env = {
        "HOME": str(home),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "XDG_DATA_HOME": str(home / ".local/share"),
        "XDG_STATE_HOME": str(home / ".local/state"),
        "XDG_RUNTIME_DIR": str(home),
        "GIO_USE_VFS": "local",
        "PATH": str(tools),
        "LANG": "C.UTF-8",
    }
    bus = ["/usr/bin/dbus-run-session", "--"]

    def run(*options, ok=True):
        result = subprocess.run(
            [*bus, project / "install.sh", *options],
            env=env,
            cwd=home,
            check=False,
            capture_output=True,
            text=True,
        )
        assert (result.returncode == 0) == ok, (options, result.stdout, result.stderr)

    def profiles():
        return subprocess.check_output(
            [*bus, "gsettings", "get", "org.gnome.Terminal.ProfilesList", "list"],
            env=env,
        )

    previous = profiles()
    state = home / ".local/state/vectorfrost-gnome-terminal/install.sha256"
    run("--help")
    run("--verify", "--uninstall", ok=False)
    run("--check")
    assert not state.exists() and profiles() == previous
    run()
    record = state.read_bytes()
    run()
    run("--verify")
    assert record == state.read_bytes()
    for invalid in (
        b"",
        record + b"unexpected field\n",
        record.replace(b"  ", b" ", 1),
    ):
        state.write_bytes(invalid)
        run("--verify", ok=False)
        run("--uninstall", ok=False)
        assert state.read_bytes() == invalid
    state.write_bytes(record)
    run("--verify")
    check_profile(state, env, run)
    run("--uninstall")
    assert not state.exists() and profiles() == previous
    run("--verify", ok=False)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run the tests without Python optimization")
    with tempfile.TemporaryDirectory() as work:
        check_installation(Path(work))
