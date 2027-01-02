#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2027 VectorFrost contributors
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
shopt -s inherit_errexit
umask 077

die() { printf '%s\n' "$*" >&2; exit 1; }
mode=${1:-install}
(( $# <= 1 )) || die "Choose one action"
case $mode in
    --help|-h) echo 'Usage: ./install.sh [--check | --verify | --uninstall]'; exit 0 ;;
    install|--check|--verify|--uninstall) ;;
    *) die "Unknown option: $mode" ;;
esac
(( EUID != 0 )) || die "Run as your desktop user without sudo"
[[ $HOME == /* && $HOME != / ]] || die "Invalid home directory"
root=$(cd -- "$(dirname -- "$0")" && pwd -P)
command -v cmp >/dev/null || die "Install diffutils first"
command -v sha256sum >/dev/null || die "Install GNU coreutils first"
command -v gsettings >/dev/null || die "Install glib2 first"
command -v dconf >/dev/null || die "Install dconf first"

validate() {
    local resolved
    resolved=$(realpath -m -- "$1")
    [[ $resolved == "$1" && ! -L $1 ]] || die "Unsafe or linked path: $1"
}

schema=org.gnome.Terminal.ProfilesList
state="$HOME/.local/state/vectorfrost-gnome-terminal/install.sha256"
source_file="$root/src/terminal.dconf"
validate "$state"

# Accept only the GVariant string array of UUIDs printed by GSettings.
uuid='[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
raw=$(gsettings get "$schema" list)
items=${raw#@as }
list_pattern="^\\[('$uuid'(, '$uuid')*)?\\]$"
[[ $items =~ $list_pattern ]] || die "Invalid profile list"

manifest() {
    local digest
    digest=$(printf '%s' "$1" | sha256sum)
    printf '%s  %s\n' "${digest%% *}" "$key"
}

if [[ -e $state ]]; then
    [[ -f $state ]] || die "Invalid installation record"
    IFS= read -r record < "$state" || die "Missing installation record"
    pattern="^[0-9a-f]{64}  ($uuid)$"
    [[ $record =~ $pattern ]] || die "Invalid installation record"
    key=${BASH_REMATCH[1]}
else
    [[ $mode == install || $mode == --check ]] || die "No recorded installation"
    key=$(cat /proc/sys/kernel/random/uuid)
fi
[[ $key =~ ^$uuid$ ]] || die "Invalid profile ID"
folder="/org/gnome/terminal/legacy/profiles:/:$key/"
current=$(dconf dump "$folder")

# Rebuild the list in its original order, excluding only our exact UUID.
remaining=''
count=0
ids=${items:1:${#items}-2}
IFS=, read -ra profiles <<< "$ids"
for profile in "${profiles[@]}"; do
    profile=${profile# }
    if [[ $profile == "'$key'" ]]; then
        ((count+=1))
    else
        remaining+="${remaining:+, }$profile"
    fi
done
if [[ -f $state ]]; then
    error="Missing or modified profile or invalid record. No changes made."
    [[ $count == 1 && $current == *"palette="* ]] || die "$error"
    cmp -s "$state" <(manifest "$current") || die "$error"
    if [[ $mode == --uninstall ]]; then
        default=$(gsettings get "$schema" default)
        [[ $default != "'$key'" && -n $remaining ]] || die "Choose another default profile before removal"
        gsettings set "$schema" list "[$remaining]"
        if ! dconf reset -f "$folder"; then
            gsettings set "$schema" list "$raw"
            die "Unable to remove profile"
        fi
        rm -- "$state"
        echo "Removed VectorFrost"
    else
        echo "Verified VectorFrost $key"
    fi
    exit 0
fi
[[ -z $current && $count == 0 ]] || die "Profile already exists"
[[ -r $source_file ]] || die "Missing profile source"
if [[ $mode == --check ]]; then echo "Ready to create a separate profile"; exit 0; fi

mkdir -p -- "${state%/*}"
(set -C; : > "$state")
rollback() {
    dconf reset -f "$folder"
    rm -f -- "$state"
}
trap rollback EXIT
trap 'exit 1' HUP INT TERM
{ cat "$source_file"; printf "\nvisible-name='VectorFrost'\n"; } | dconf load "$folder"
saved=$(dconf dump "$folder")
[[ $saved == *"visible-name='VectorFrost'"* && $saved == *"palette="* ]] || die "Incomplete profile import"
manifest "$saved" > "$state"
gsettings set "$schema" list "[${remaining:+$remaining, }'$key']"
trap - EXIT
echo "Installed VectorFrost $key"
