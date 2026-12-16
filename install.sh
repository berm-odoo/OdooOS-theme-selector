#!/bin/sh
# Install Odoo-OS global themes and the assets they reference.
# Usage: sudo ./install.sh [--prefix /usr]
set -eu

PREFIX=/usr
[ "${1:-}" = "--prefix" ] && PREFIX="$2"
SHARE="$PREFIX/share"
REPO="$(cd "$(dirname "$0")" && pwd)"

install_dir() { # <src> <dest>: replace dest with a copy of src
    rm -rf "$2"
    mkdir -p "$(dirname "$2")"
    cp -r "$1" "$2"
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
