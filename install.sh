#!/bin/sh
# Install Odoo-OS global themes and the assets they reference.
#
#   sudo ./install.sh            system-wide, into /usr/share (all users)
#   ./install.sh --user          current user only, into ~/.local/share (no sudo)
#   ./install.sh --prefix DIR    into DIR/share, paths in the themes unchanged
#                                (staging / packaging / tests)
#
# Also installs the keyboard shortcut sets and the odoo-os-shortcuts tool
# (into /usr/bin, ~/.local/bin or DIR/bin). Shortcuts are not applied.
# A system-wide install also apt-installs the packages the themes need
# (papirus-icon-theme); --user and --prefix only warn if they are missing.
set -eu

usage() {
    cat <<EOF
Usage: sudo $0              install system-wide (/usr/share)
       $0 --user            install for the current user only (~/.local/share)
       $0 --prefix DIR      install into DIR/share (themes keep /usr/share paths)
EOF
}
die() { echo "install.sh: $*" >&2; exit 1; }

PREFIX=/usr
USER_MODE=0
while [ $# -gt 0 ]; do
    case "$1" in
        --user)     USER_MODE=1; shift ;;
        --prefix)   [ $# -ge 2 ] && [ -n "$2" ] || { usage >&2; die "--prefix needs a directory"; }
                    PREFIX="$2"; shift 2 ;;
        --prefix=*) PREFIX="${1#--prefix=}"; [ -n "$PREFIX" ] || die "--prefix needs a directory"; shift ;;
        -h|--help)  usage; exit 0 ;;
        *)          usage >&2; die "unknown argument: $1" ;;
    esac
done

# Where the themes look for their assets once installed.
SYSTEM_SHARE=/usr/share
if [ "$USER_MODE" = 1 ]; then
    [ "$PREFIX" = /usr ] || die "--user and --prefix cannot be combined"
    [ "$(id -u)" != 0 ] || die "--user installs for the user running it: do not use sudo"
    SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
    BIN="$HOME/.local/bin"
    TARGET_SHARE="$SHARE"            # rewrite /usr/share paths to the user's data dir
else
    SHARE="$PREFIX/share"
    BIN="$PREFIX/bin"
    TARGET_SHARE="$SYSTEM_SHARE"     # themes keep pointing at /usr/share
fi
REPO="$(cd "$(dirname "$0")" && pwd)"

# Fail early with a clear message instead of halfway through the copy.
probe="$SHARE"
while [ ! -e "$probe" ]; do probe="$(dirname "$probe")"; done
[ -w "$probe" ] || die "cannot write to $probe (run with sudo, or use --user)"

install_dir() { # <src> <dest>: replace dest with a copy of src
    rm -rf "$2"
    mkdir -p "$(dirname "$2")"
    cp -R "$1" "$2"
    chmod -R u=rwX,go=rX "$2"
}

# Point an installed theme at assets under $TARGET_SHARE instead of /usr/share.
relocate_theme() { # <installed theme dir>
    [ "$TARGET_SHARE" != "$SYSTEM_SHARE" ] || return 0
    esc=$(printf '%s' "$TARGET_SHARE" | sed 's/[\\|&]/\\&/g')
    for f in "$1"/contents/layouts/*.js; do
        [ -f "$f" ] || continue
        sed -i \
            -e "s|$SYSTEM_SHARE/backgrounds/odoo/|$esc/backgrounds/odoo/|g" \
            -e "s|$SYSTEM_SHARE/pixmaps/taskbar-menu-icon.png|$esc/pixmaps/taskbar-menu-icon.png|g" \
            "$f"
    done
}

# Assets (paths are hard-coded in the themes; keep them in sync with relocate_theme)
install_dir "$REPO/assets/backgrounds/odoo" "$SHARE/backgrounds/odoo"   # desktop wallpaper (light/dark)
install_dir "$REPO/assets/wallpapers/Odoo"  "$SHARE/wallpapers/Odoo"    # [Wallpaper] Image=Odoo
mkdir -p "$SHARE/pixmaps"
cp "$REPO/assets/pixmaps/taskbar-menu-icon.png" "$SHARE/pixmaps/taskbar-menu-icon.png"
chmod 644 "$SHARE/pixmaps/taskbar-menu-icon.png"

# Packages the themes depend on (not shipped in the repo). Only a system-wide
# install can add them; the other modes just warn when one is missing.
#   papirus-icon-theme  Papirus-Light / Papirus-Dark icons of the macOS / Gnome themes
PACKAGES="papirus-icon-theme"
missing=""
for pkg in $PACKAGES; do
    dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q "ok installed" || missing="$missing $pkg"
done
if [ -n "$missing" ]; then
    if [ "$USER_MODE" = 0 ] && [ "$PREFIX" = /usr ] && [ "$(id -u)" = 0 ] && command -v apt-get >/dev/null; then
        echo "Installing packages:$missing"
        DEBIAN_FRONTEND=noninteractive apt-get install -y -q $missing >/dev/null 2>&1 \
            || die "could not install:$missing (run apt-get update, then retry)"
    else
        echo "install.sh: warning: missing packages:$missing (install with: sudo apt install$missing)" >&2
    fi
fi

# Global themes
for theme in "$REPO"/look-and-feel/*/odoo-*/; do
    [ -f "$theme/metadata.json" ] || continue
    name="$(basename "$theme")"
    install_dir "$theme" "$SHARE/plasma/look-and-feel/$name"
    relocate_theme "$SHARE/plasma/look-and-feel/$name"
    echo "Installed global theme: $name"
done
# Keyboard shortcut sets + import tool (not applied: run odoo-os-shortcuts <layout>)
rm -rf "$SHARE/odoo-os/shortcuts"
mkdir -p "$SHARE/odoo-os/shortcuts"
cp "$REPO"/shortcuts/*.conf "$SHARE/odoo-os/shortcuts/"
chmod 755 "$SHARE/odoo-os" "$SHARE/odoo-os/shortcuts"
chmod 644 "$SHARE/odoo-os/shortcuts/"*.conf
mkdir -p "$BIN"
cp "$REPO/shortcuts/odoo-os-shortcuts" "$BIN/odoo-os-shortcuts"
chmod 755 "$BIN/odoo-os-shortcuts"
echo "Installed shortcut sets: $(cd "$SHARE/odoo-os/shortcuts" && ls *.conf | sed 's/\.conf$//' | grep -v '^base$' | tr '\n' ' ')(import with: odoo-os-shortcuts <layout>)"

echo "Installed into $SHARE"
