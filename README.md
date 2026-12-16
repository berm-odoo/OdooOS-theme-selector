# Odoo-OS desktop

Desktop themes for **Odoo-OS** (Ubuntu 26.04 with KDE Plasma 6): two layouts,
Windows (bottom taskbar) and macOS / Gnome (top bar and dock), each in light and
dark, with their wallpapers and keyboard shortcuts. A command and a window,
*Odoo-OS Desktop*, apply them.

## Install

```sh
sudo apt install ./odooos-theme-selector_<version>_all.deb
```

This installs the four global themes, the wallpapers, the two shortcut schemes,
the `odooos-theme-selector` and `odooos-theme-selector-gui` commands with an
*Odoo-OS Desktop* menu entry, and the first-login service (not enabled). apt pulls
in `papirus-icon-theme` and the window's Qt packages. To build the package, see
[Build the package](#build-the-package).

## Choose a theme

Each choice sets the global theme with its panel layout and the matching keyboard
shortcuts. Open *Odoo-OS Desktop* from the application menu
(`odooos-theme-selector-gui`), or use the command:

```sh
odooos-theme-selector list                                    # the six choices
odooos-theme-selector apply gnome-dark                        # for yourself, no root needed
odooos-theme-selector apply windows-autosync                  # light by day, dark by night
sudo odooos-theme-selector apply windows-light --user alice   # for another logged-in user
```

Choices are `windows-` or `gnome-` followed by `light`, `dark` or `autosync`.
`autosync` turns on Plasma's automatic theme switching, which follows the day-night
schedule of *System Settings → Colors & Themes → Global Theme*; the other choices
turn it off. `--user` needs root: run as a normal user, the command runs itself
again through sudo. From a root shell, `apply` targets the user logged in to the
desktop.

By hand, in System Settings:
- theme: *Colors & Themes → Global Theme*, ticking *Desktop and window layout*;
- shortcuts: *Keyboard → Shortcuts → Import…*, *Odoo (Windows)* or
  *Odoo (macOS / Gnome)*, then *Apply*. Step by step, with screenshots:
  [import-keyboard-shortcuts.pdf](docs/shortcuts-import/import-keyboard-shortcuts.pdf),
  also installed in `/usr/share/doc/odooos-theme-selector/`.

## First-login window

To open *Odoo-OS Desktop* at each user's first Plasma login:

```sh
sudo systemctl --global enable odooos-theme-selector-first-login.service    # on, for every user
sudo systemctl --global disable odooos-theme-selector-first-login.service   # off again
```

When the user closes the window, it writes
`~/.local/state/odooos-theme-selector/first-login-done` and does not open again
(delete the file to see it once more). Logging out with the window open leaves no
marker, so it opens at the next login.

## Build the package

On Ubuntu, from the repository:

```sh
make build-deps   # once: debhelper, dpkg-dev and lintian, through sudo
make deb          # dist/odooos-theme-selector_<version>_all.deb
make lint         # optional: lintian
```

`make` alone lists all targets. To release a version, add a `debian/changelog`
entry (`dch -v X.Y.Z`) and set the same `__version__` in
`odooos_theme_selector/__init__.py`; `make deb` refuses to build when they differ.
Both commands print it with `--version`.

## Without the package

The commands also run straight from the repository (`./odooos-theme-selector`,
`./odooos-theme-selector-gui`). To install from it, as root:

```sh
sudo ./odooos-theme-selector                     # into /usr, and apt-installs the dependencies
sudo ./odooos-theme-selector --prefix ~/staging  # into another directory, for tests
```

It installs the same files as the package; run it again from the repository to
update (the installed copy cannot install). To install a single piece, or for one
user without root, see [docs/MANUAL-INSTALL.md](docs/MANUAL-INSTALL.md).

## Repository layout

```
look-and-feel/
├── Windows/                 # Windows layout: odoo-windows-light, odoo-windows-dark
└── Gnome/                   # macOS / Gnome layout: odoo-gnome-light, odoo-gnome-dark
    └── Docs/Manual_Layout/  # Screenshots of the layout as first configured by hand
assets/                      # Wallpapers (backgrounds/, wallpapers/) and launcher icon (pixmaps/)
shortcuts/                   # Plasma shortcut schemes, one per layout
odooos-theme-selector        # The command: installs (root) and applies the themes
odooos-theme-selector-gui    # The window
odooos_theme_selector/       # Their Python code (gui/: the window)
applications/                # Menu entry of the window
systemd/                     # First-login service and its preset (off by default)
debian/                      # Debian packaging
Makefile                     # make build-deps / deb / lint / pdf / clean
docs/
├── STATUS.md                # What is done, open issues, the plan
├── SHORTCUTS.md             # Every shortcut of both schemes
├── THEME-REQUIREMENTS.md    # Rules every global theme must follow
├── MANUAL-INSTALL.md        # Installing each file by hand
├── shortcuts-import/        # PDF guide to import the shortcuts (HTML source + screenshots)
└── new-menu-video/          # Screen recording of the new menu
```

## Contributing

1. Create a branch from `main`
2. Commit your changes with a clear message
3. Open a pull request
