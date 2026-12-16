#!/bin/sh
# Install Odoo-OS global themes and the assets they reference.
# Usage: sudo ./install.sh [--prefix /usr]
set -eu

usage() { echo "Usage: sudo $0 [--prefix DIR]   (default prefix: /usr)"; }
die() { echo "install.sh: $*" >&2; exit 1; }

PREFIX=/usr
while [ $# -gt 0 ]; do
    case "$1" in
        --prefix)   [ $# -ge 2 ] && [ -n "$2" ] || { usage >&2; die "--prefix needs a directory"; }
                    PREFIX="$2"; shift 2 ;;
        --prefix=*) PREFIX="${1#--prefix=}"; [ -n "$PREFIX" ] || die "--prefix needs a directory"; shift ;;
        -h|--help)  usage; exit 0 ;;
        *)          usage >&2; die "unknown argument: $1" ;;
    esac
done
SHARE="$PREFIX/share"
REPO="$(cd "$(dirname "$0")" && pwd)"

# Fail early with a clear message instead of halfway through the copy.
probe="$PREFIX"
while [ ! -e "$probe" ]; do probe="$(dirname "$probe")"; done
[ -w "$probe" ] || die "cannot write to $probe (run with sudo?)"

install_dir() { # <src> <dest>: replace dest with a copy of src
    rm -rf "$2"
    mkdir -p "$(dirname "$2")"
    cp -R "$1" "$2"
    chmod -R u=rwX,go=rX "$2"
}

# Assets (paths are hard-coded in the themes; keep them in sync)
install_dir "$REPO/assets/backgrounds/odoo" "$SHARE/backgrounds/odoo"   # desktop wallpaper (light/dark)
install_dir "$REPO/assets/wallpapers/Odoo"  "$SHARE/wallpapers/Odoo"    # [Wallpaper] Image=Odoo
install -D -m 644 "$REPO/assets/pixmaps/taskbar-menu-icon.png" "$SHARE/pixmaps/taskbar-menu-icon.png"

# Global themes
for theme in "$REPO"/look-and-feel/*/odoo-*/; do
    [ -f "$theme/metadata.json" ] || continue
    name="$(basename "$theme")"
    install_dir "$theme" "$SHARE/plasma/look-and-feel/$name"
    echo "Installed global theme: $name"
done
