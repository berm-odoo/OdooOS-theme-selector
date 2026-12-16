# Installing by hand

`sudo ./odooos-theme-selector` installs everything system-wide and
`odooos-theme-selector apply <choice>` applies it. This page lists the same steps
done by hand, so you can install, check or remove a single piece, and install for
one user only without root. `apply` also works after a per-user install.

Run the commands from the root of this repository, on the Ubuntu machine.

## What goes where

| Piece                       | Repo source                            | System-wide (all users)                      | One user (no root)                                  |
|-----------------------------|----------------------------------------|----------------------------------------------|-----------------------------------------------------|
| Global themes (4)           | `look-and-feel/<Layout>/odoo-*/`       | `/usr/share/plasma/look-and-feel/odoo-*/`    | `~/.local/share/plasma/look-and-feel/odoo-*/`       |
| Desktop wallpaper (day/night) | `assets/backgrounds/odoo/`           | `/usr/share/backgrounds/odoo/`               | `~/.local/share/backgrounds/odoo/`                  |
| Wallpaper package "Odoo"    | `assets/wallpapers/Odoo/`              | `/usr/share/wallpapers/Odoo/`                | `~/.local/share/wallpapers/Odoo/`                   |
| Launcher icon               | `assets/pixmaps/taskbar-menu-icon.png` | `/usr/share/pixmaps/taskbar-menu-icon.png`   | `~/.local/share/pixmaps/taskbar-menu-icon.png`      |
| Papirus icons (macOS / Gnome themes) | Ubuntu package `papirus-icon-theme` | `/usr/share/icons/Papirus*/` (apt)      | `~/.local/share/icons/Papirus*/`                    |
| Shortcut schemes (2)        | `shortcuts/odoo-*.kksrc`               | `/usr/share/kcmkeys/odoo-*.kksrc`            | none needed (see below), or `~/.local/share/kcmkeys/` |
| Selector and window         | `odooos-theme-selector`, `odooos-theme-selector-gui`, `odooos_theme_selector/` | `/usr/lib/odooos-theme-selector/`, linked from `/usr/bin/` | none needed: run them from the repository |
| Window's menu entry         | `applications/odooos-theme-selector.desktop` | `/usr/share/applications/`             | none needed                                         |
| First-login service (not enabled) | `systemd/odooos-theme-selector-first-login.service` | `/usr/lib/systemd/user/`  | not covered: start the window yourself              |
| Its preset (keeps it off)   | `systemd/90-odooos-theme-selector.preset` | `/usr/lib/systemd/user-preset/`            | none needed                                         |
| Window's Qt packages        | Ubuntu packages `python3-pyqt6`, `python3-pyqt6.qtquick`, `qml6-module-org-kde-kirigami` | apt (already on Kubuntu) | must be installed system-wide |

`~/.local/share` is the default user data directory; if `XDG_DATA_HOME` is set,
use that instead.

The layout scripts of the themes hard-code `/usr/share/backgrounds/odoo/` and
`/usr/share/pixmaps/taskbar-menu-icon.png`. A system-wide install needs nothing
else. A per-user install must rewrite these two paths in the copied themes (step 2
of the per-user install). A per-user theme takes precedence over the system-wide
one with the same name.

Files are world-readable: directories `755`, files `644`, the two commands `755`.

## System-wide install (root)

```sh
# 1. Papirus icons, used by the macOS / Gnome themes, and the window's Qt packages
sudo apt install papirus-icon-theme python3-pyqt6 python3-pyqt6.qtquick qml6-module-org-kde-kirigami

# 2. Wallpapers and launcher icon (the themes point at these exact paths)
sudo install -d -m 755 /usr/share/backgrounds /usr/share/wallpapers /usr/share/pixmaps
sudo rm -rf /usr/share/backgrounds/odoo /usr/share/wallpapers/Odoo
sudo cp -R assets/backgrounds/odoo /usr/share/backgrounds/odoo
sudo cp -R assets/wallpapers/Odoo  /usr/share/wallpapers/Odoo
sudo install -m 644 assets/pixmaps/taskbar-menu-icon.png /usr/share/pixmaps/

# 3. Global themes
sudo install -d -m 755 /usr/share/plasma/look-and-feel
for theme in look-and-feel/*/odoo-*/; do
    sudo rm -rf "/usr/share/plasma/look-and-feel/$(basename "$theme")"
    sudo cp -R "$theme" /usr/share/plasma/look-and-feel/
done

# 4. Keyboard shortcut schemes (listed in System Settings > Shortcuts > Load Scheme)
sudo install -d -m 755 /usr/share/kcmkeys
sudo install -m 644 shortcuts/odoo-*.kksrc /usr/share/kcmkeys/

# 5. The selector and its window, with the window's menu entry
sudo rm -rf /usr/lib/odooos-theme-selector
sudo install -d -m 755 /usr/lib/odooos-theme-selector /usr/share/applications
sudo cp -R odooos_theme_selector /usr/lib/odooos-theme-selector/
sudo find /usr/lib/odooos-theme-selector -name __pycache__ -prune -exec rm -rf {} +
sudo install -m 755 odooos-theme-selector odooos-theme-selector-gui /usr/lib/odooos-theme-selector/
sudo ln -sf ../lib/odooos-theme-selector/odooos-theme-selector /usr/bin/odooos-theme-selector
sudo ln -sf ../lib/odooos-theme-selector/odooos-theme-selector-gui /usr/bin/odooos-theme-selector-gui
sudo install -m 644 applications/odooos-theme-selector.desktop /usr/share/applications/
sudo install -D -m 644 systemd/odooos-theme-selector-first-login.service \
    /usr/lib/systemd/user/odooos-theme-selector-first-login.service
sudo install -D -m 644 systemd/90-odooos-theme-selector.preset \
    /usr/lib/systemd/user-preset/90-odooos-theme-selector.preset

# 6. Permissions: directories 755, files 644 (the two commands keep 755)
sudo chmod -R u=rwX,go=rX /usr/share/backgrounds/odoo /usr/share/wallpapers/Odoo \
    /usr/share/plasma/look-and-feel/odoo-* /usr/lib/odooos-theme-selector
```

Check: `plasma-apply-lookandfeel --list` shows the four `odoo-*` themes, and
*Odoo-OS Desktop* is in the application menu.

The first-login service is installed but not enabled. To open the window at each
user's first login: `sudo systemctl --global enable
odooos-theme-selector-first-login.service` (see the README).

## Per-user install (no root)

```sh
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"

# 1. Wallpapers and launcher icon
mkdir -p "$DATA/backgrounds" "$DATA/wallpapers" "$DATA/pixmaps" "$DATA/plasma/look-and-feel"
rm -rf "$DATA/backgrounds/odoo" "$DATA/wallpapers/Odoo"
cp -R assets/backgrounds/odoo "$DATA/backgrounds/odoo"
cp -R assets/wallpapers/Odoo  "$DATA/wallpapers/Odoo"
cp assets/pixmaps/taskbar-menu-icon.png "$DATA/pixmaps/"

# 2. Global themes, pointed at the user's copies of the wallpaper and icon
for theme in look-and-feel/*/odoo-*/; do
    name="$(basename "$theme")"
    rm -rf "$DATA/plasma/look-and-feel/$name"
    cp -R "$theme" "$DATA/plasma/look-and-feel/$name"
    sed -i \
        -e "s|/usr/share/backgrounds/odoo/|$DATA/backgrounds/odoo/|g" \
        -e "s|/usr/share/pixmaps/taskbar-menu-icon.png|$DATA/pixmaps/taskbar-menu-icon.png|g" \
        "$DATA/plasma/look-and-feel/$name"/contents/layouts/*.js
done

# 3. Papirus icons, if the package is not installed system-wide: unpack it from
#    the Ubuntu archive without installing it
if [ ! -d /usr/share/icons/Papirus ]; then
    tmp="$(mktemp -d)"
    (cd "$tmp" && apt download papirus-icon-theme && dpkg-deb -x papirus-icon-theme_*.deb root)
    mkdir -p "$DATA/icons"
    cp -R "$tmp"/root/usr/share/icons/Papirus* "$DATA/icons/"
    rm -rf "$tmp"
fi
```

Step 2 rewrites the `/usr/share` paths, so `$DATA` must not contain a `|`. The
`[Wallpaper] Image=Odoo` line of the themes needs no change: Plasma looks the
"Odoo" wallpaper package up by name, in the user's data directory too.

The shortcut schemes need no copy for one user: `apply` falls back to the
repository's `shortcuts/` directory, and System Settings can import the file
directly (next section).

## Applying with the selector

After either install, as yourself, in your Plasma session:

```sh
./odooos-theme-selector apply gnome-dark   # or odooos-theme-selector, after a system-wide install
./odooos-theme-selector-gui                # the same choices in a window
```

It needs no root. It finds the themes and shortcut schemes where Plasma does: your
own data directory first (`$XDG_DATA_HOME`, default `~/.local/share`), then
`/usr/local/share` and `/usr/share`. A scheme found nowhere in a `kcmkeys/`
directory is read from the repository's `shortcuts/` directory. The output names
the scheme file used.

If you set `XDG_DATA_HOME`, set it for the whole Plasma session (e.g. in
`~/.config/environment.d/`), not only in the shell: plasmashell loads the layout
and must find the theme there too, or the reset leaves the desktop without panels.
Run as root with `--user NAME`, the selector cannot see that user's
`XDG_DATA_HOME` and uses `~NAME/.local/share`.

## Applying by hand

All of this runs as the user, in their Plasma session.

**Global theme with its layout** (panels, launcher, wallpaper):

```sh
plasma-apply-lookandfeel --apply odoo-gnome-dark --resetLayout
```

Or *System Settings → Colors & Themes → Global Theme*, pick the theme and tick
*Desktop and window layout*. `--resetLayout` replaces the user's panels with the
theme's layout.

**Keyboard shortcuts**: *System Settings → Keyboard → Shortcuts*, then

- after a system-wide install: *Load Scheme…*, pick *Odoo (Windows)* or
  *Odoo (macOS / Gnome)*, then *Apply*;
- with only the repository: *Import…*, pick `shortcuts/odoo-windows.kksrc` or
  `shortcuts/odoo-gnome.kksrc`, then *Apply*.

Use the scheme matching the layout: Windows for `odoo-windows-*`, macOS / Gnome
for `odoo-gnome-*`. Only the actions listed in the scheme change.

**Light by day, dark by night** (the `-autosync` choices): apply the light theme
with its layout as above, then hand over to Plasma's automatic theme switching:

```sh
kwriteconfig6 --file kdeglobals --group KDE --key DefaultLightLookAndFeel odoo-gnome-light
kwriteconfig6 --file kdeglobals --group KDE --key DefaultDarkLookAndFeel  odoo-gnome-dark
kwriteconfig6 --notify --file kdeglobals --group KDE --key AutomaticLookAndFeel true
```

Plasma applies the variant for the current time of day right away, then switches
at sunrise and sunset (schedule in *System Settings → Colors & Themes → Global
Theme*). Applying a theme with `plasma-apply-lookandfeel` turns automatic
switching off again.

## Removing

System-wide:

```sh
sudo rm -rf /usr/share/plasma/look-and-feel/odoo-{windows,gnome}-{light,dark} \
    /usr/share/backgrounds/odoo /usr/share/wallpapers/Odoo \
    /usr/share/pixmaps/taskbar-menu-icon.png /usr/share/kcmkeys/odoo-*.kksrc \
    /usr/lib/odooos-theme-selector /usr/bin/odooos-theme-selector{,-gui} \
    /usr/share/applications/odooos-theme-selector.desktop
sudo systemctl --global disable odooos-theme-selector-first-login.service
sudo rm -f /usr/lib/systemd/user/odooos-theme-selector-first-login.service \
    /usr/lib/systemd/user-preset/90-odooos-theme-selector.preset
sudo apt remove papirus-icon-theme    # only if nothing else uses it
```

Older versions also installed `/usr/bin/odoo-os-shortcuts` and
`/usr/share/odoo-os/`: remove them too (`odooos-theme-selector` does it when it
installs).

Per user: the same paths under `${XDG_DATA_HOME:-$HOME/.local/share}`, plus
`icons/Papirus*` if step 3 copied them. Pick another global theme and shortcut
scheme first: removing the files does not change what a user has applied.
