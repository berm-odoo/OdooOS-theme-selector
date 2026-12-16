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
assets/                      # Files referenced by the themes (wallpapers, icons)
├── backgrounds/odoo/        # Desktop wallpaper, light + dark (day/night cycle)
├── wallpapers/Odoo/         # Wallpaper package "Odoo"
└── pixmaps/                 # Application menu icon
docs/
├── SHORTCUTS.md             # Keyboard shortcut sets (Windows / macOS-Gnome)
├── STATUS.md                # What is done, open issues and the plan
└── THEME-REQUIREMENTS.md    # Rules every global theme must follow
shortcuts/                   # Shortcut sets + odoo-os-shortcuts import tool
install.sh                   # Installs themes + assets system-wide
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

## Getting started

```sh
sudo ./install.sh                 # system-wide, for all users (/usr/share)
./install.sh --user               # current user only, no sudo (~/.local/share)
./install.sh --prefix ~/staging   # into another directory, for packaging/tests
```

Keyboard shortcuts are installed but not applied; import a set with
`odoo-os-shortcuts windows` or `odoo-os-shortcuts gnome` (see `docs/SHORTCUTS.md`).

With `--user`, the wallpaper and menu icon are installed next to the themes and
the themes are rewritten to use them. A per-user theme takes precedence over the
system-wide one with the same name.

The macOS / Gnome themes use the Papirus icons (`papirus-icon-theme`). The
system-wide install adds the package with apt; `--user` and `--prefix` cannot, and
print a warning if it is missing (`sudo apt install papirus-icon-theme`).

Then pick the theme in *System Settings → Colors & Themes → Global Theme*
(tick *Desktop and window layout* to get the panel layout).

## Contributing

1. Create a branch from `main`
2. Commit your changes with a clear message
3. Open a pull request
