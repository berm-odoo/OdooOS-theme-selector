# Odoo-OS

Custom desktop themes and look-and-feel for **Odoo-OS**, an operating system built on
**Ubuntu 26.04 Server** with a **KDE Plasma** desktop.

> 🚧 Work in progress: this repository is in its early stages.

## Goals

- A consistent, Odoo-branded visual identity across the desktop
- Several themes (e.g. light / dark and layout variants) that are easy to install and switch
- Reproducible setup on a minimal Ubuntu 26.04 Server base

## Repository layout

```
debian/                      # Debian packaging (built with make deb)
Makefile                     # make build-deps / deb / lint / pdf / clean
applications/                # Menu entry of the window (odooos-theme-selector.desktop)
assets/                      # Files referenced by the themes (wallpapers, icons)
├── backgrounds/odoo/        # Desktop wallpaper, light + dark (day/night cycle)
├── wallpapers/Odoo/         # Wallpaper package "Odoo"
└── pixmaps/                 # Application menu icon
docs/
├── MANUAL-INSTALL.md        # Installing every file by hand, system-wide or per user
├── SHORTCUTS.md             # Keyboard shortcut sets (Windows / macOS-Gnome)
├── shortcuts-import/        # PDF guide: importing a shortcut scheme by hand (HTML source + screenshots)
├── STATUS.md                # What is done, open issues and the plan
└── THEME-REQUIREMENTS.md    # Rules every global theme must follow
shortcuts/                   # Plasma shortcut schemes (Windows / macOS-Gnome)
systemd/                     # First-login service of the window (installed, not enabled)
odooos-theme-selector        # Installs (root) and applies (any user) the themes + shortcuts
odooos-theme-selector-gui    # The same choices in a window (Qt / Kirigami)
odooos_theme_selector/       # Their Python code (gui/: the window)
look-and-feel/
├── Windows/                 # Windows-style layout (bottom taskbar)
│   ├── odoo-windows-light/  # Global theme "Odoo Light (Windows)"
│   └── odoo-windows-dark/   # Global theme "Odoo Dark (Windows)"
└── Gnome/                   # macOS / Gnome-style layout (top bar + dock)
    ├── odoo-gnome-light/    # Global theme "Odoo Light (macOS / Gnome)"
    ├── odoo-gnome-dark/     # Global theme "Odoo Dark (macOS / Gnome)"
    └── Docs/
        └── Manual_Layout/   # Reference screenshots of the manually configured layout
```

More directories (KDE Plasma global themes, color schemes, icons, wallpapers, SDDM,
install scripts…) will be added as the work progresses.

## Base system

| Component | Choice                |
|-----------|-----------------------|
| Base      | Ubuntu 26.04 Server   |
| Desktop   | KDE Plasma            |

## Debian package

`debian/` builds `odooos-theme-selector_<version>_all.deb`, which installs the same files
as the script below, with `papirus-icon-theme` and the window's Qt packages as dependencies.
On Ubuntu, from the repository:

```sh
make build-deps                                  # once: debhelper, dpkg-dev, lintian (through sudo)
make deb                                         # writes dist/odooos-theme-selector_<version>_all.deb
make lint                                        # optional: check it with lintian
sudo apt install ./dist/odooos-theme-selector_*_all.deb
```

`make` alone lists the targets. To release a new version, add an entry to
`debian/changelog` (`dch -v X.Y.Z`) and set the same `__version__` in
`odooos_theme_selector/__init__.py`: `make deb` refuses to build when they differ.
Both commands print it with `--version`.

The first-login service is installed but not enabled, as with the script. The PDF
guide to import the shortcuts by hand is installed as
`/usr/share/doc/odooos-theme-selector/import-keyboard-shortcuts.pdf`.

## Getting started

Install from this repository on the Ubuntu machine, as root (the script installs
packages with apt):

```sh
sudo ./odooos-theme-selector                     # system-wide, for all users (/usr)
sudo ./odooos-theme-selector --prefix ~/staging  # into another directory, for packaging/tests
```

This installs the themes, their assets and the shortcut schemes into `/usr/share`,
and the selector itself: `odooos-theme-selector` and `odooos-theme-selector-gui`
in `/usr/bin` (the program in `/usr/lib/odooos-theme-selector/`), with an
*Odoo-OS Desktop* entry in the application menu. Run it again from the repository
to update; the installed copy cannot install.

Then apply a theme from your own Plasma session, as yourself: no root or sudo
rights needed. This sets the global theme with its panel layout and the matching
keyboard shortcuts:

```sh
odooos-theme-selector list                          # windows-/gnome- with -light, -dark or -autosync
odooos-theme-selector apply gnome-dark              # for yourself
odooos-theme-selector apply gnome-autosync          # light by day, dark by night
sudo odooos-theme-selector apply windows-light --user alice   # for another logged-in user
```

Or pick them in a window, with a preview of each layout: *Odoo-OS Desktop* in the
application menu, or `odooos-theme-selector-gui`. It needs `python3-pyqt6`,
`python3-pyqt6.qtquick` and `qml6-module-org-kde-kirigami`, already on Kubuntu and
installed by the script otherwise.

Both commands also run straight from the repository (`./odooos-theme-selector`,
`./odooos-theme-selector-gui`).

To open the window once for each user at their first Plasma login, turn on the
first-login service. It is installed but not enabled:

```sh
sudo systemctl --global enable odooos-theme-selector-first-login.service    # every user
sudo systemctl --global disable odooos-theme-selector-first-login.service   # off again
```

The window then welcomes the user. Once they close it, it writes
`~/.local/state/odooos-theme-selector/first-login-done` and does not open again
(delete that file to see it once more). If they log out with the window still
open, it opens again at the next login.

The `-autosync` choices turn on Plasma's automatic theme switching with the
layout's light and dark themes; it follows the day-night schedule set in *System
Settings → Colors & Themes → Global Theme*. Any other choice turns it off.

Installing, and applying for another user (`--user`), need root: started as a
normal user, the script then runs itself again through sudo. From a root shell
(`su -`, root SSH), `apply` targets the user logged in to the desktop.

The shortcut schemes can also be loaded by hand in *System Settings → Keyboard →
Shortcuts → Import…*, *Odoo (Windows)* or *Odoo (macOS / Gnome)*, then *Apply*.
Step by step, with screenshots:
[docs/shortcuts-import/import-keyboard-shortcuts.pdf](docs/shortcuts-import/import-keyboard-shortcuts.pdf)
(see also `docs/SHORTCUTS.md`).

The macOS / Gnome themes use the Papirus icons (`papirus-icon-theme`); the script
installs the package with apt when it is missing.

Then pick the theme in *System Settings → Colors & Themes → Global Theme*
(tick *Desktop and window layout* to get the panel layout).

To install or remove a single piece by hand, or to install for one user without
root, see [docs/MANUAL-INSTALL.md](docs/MANUAL-INSTALL.md).

## Contributing

1. Create a branch from `main`
2. Commit your changes with a clear message
3. Open a pull request
