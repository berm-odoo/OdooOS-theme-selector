# Global theme requirements

Rules every Odoo-OS global theme must follow. Two layouts exist, each as a
light and a dark theme:

| Layout        | Folder                    | Themes                                    |
|---------------|---------------------------|-------------------------------------------|
| Windows       | `look-and-feel/Windows/`  | `odoo-windows-light`, `odoo-windows-dark` |
| macOS / Gnome | `look-and-feel/Gnome/`    | `odoo-gnome-light`, `odoo-gnome-dark`     |

Both layouts carry the same content (shortcuts, menu, wallpaper, styles); only
the panel arrangement differs.

## 0. Layouts

**Windows**: a single bottom taskbar, height 52, full width: app menu, pager,
pinned apps, tray, clock, show desktop.

**macOS / Gnome** (reference: `look-and-feel/Gnome/Docs/Manual_Layout/`):
- Top bar: floating, full width, always visible, height 40.
  Full-screen launcher (Application Dashboard) | global menu
  (`org.kde.plasma.appmenu`, the active window's menu bar) | flexible spacer |
  margins separator, tray, clock, show desktop.
  No pager.
- Bottom dock: floating, centred, fit content, *dodge windows*, height 70.
  Pinned apps only (icon task manager).

## 1. Light / dark pairs are identical except for colours and icons

Each layout ships as a light and a dark theme. Their `contents/defaults` and
`contents/layouts/*.js` must be the same, except for:

| Key                                 | Light           | Dark           |
|-------------------------------------|-----------------|----------------|
| `[kdeglobals][General] ColorScheme` | `BreezeLight`   | `BreezeDark`   |
| `[kdeglobals][Icons] Theme` Windows | `breeze`        | `breeze-dark`  |
| `[kdeglobals][Icons] Theme` Gnome   | `Papirus-Light` | `Papirus-Dark` |

The icon theme is the one thing that also differs between layouts: the macOS /
Gnome themes use Papirus (package `papirus-icon-theme`, installed by `odooos-theme-selector`).
Measured on the icons a Kubuntu 26.04 machine actually asks for, Papirus covers
173/181 app icons, 19/21 System Settings pages and 70/75 tray icons (Breeze:
131, 20, 65). Rejected:
- GNOME's Adwaita: Plasma does not recolour its symbolic-only icons, which vanish
  on dark backgrounds (e.g. the launcher's Log Out / Restart / Shut Down), and it
  lacks icons KDE apps use.
- Ubuntu's Yaru: GNOME-only coverage, it misses most tray and System Settings
  icons (30/75 tray, 9/21 settings pages).

Everything else is shared:

| Key                                             | Value                     |
|-------------------------------------------------|---------------------------|
| `[kdeglobals][KDE] widgetStyle`                   | `Breeze`                  |
| `[kcminputrc][Mouse] cursorTheme`                 | `breeze_cursors`          |
| `[plasmarc][Theme] name` (Plasma style)           | `default` (= Breeze)      |
| `[kwinrc][org.kde.kdecoration2]`                  | `org.kde.breeze` / `Breeze` |
| `[kwinrc][DesktopSwitcher]` / `[WindowSwitcher]`  | `org.kde.breeze.desktop`  |
| `[Wallpaper] Image`                               | `Odoo`                    |

Naming: ID `odoo-<layout>-<light|dark>`, display name `Odoo <Light|Dark> (<Layout>)`
(`windows` → `Windows`, `gnome` → `macOS / Gnome`).

## 2. Taskbar / dock shortcuts

The pinned applications must be the same, in this order, in every layout
(icontasks `/General` → `launchers`):

1. Dolphin — `applications:org.kde.dolphin.desktop`
2. Konsole — `applications:org.kde.konsole.desktop`
3. Discord (Flatpak) — `file:///var/lib/flatpak/app/com.discordapp.Discord/current/active/export/share/applications/com.discordapp.Discord.desktop`
4. Google Chrome — `applications:google-chrome.desktop`
5. ONLYOFFICE (Flatpak) — `file:///var/lib/flatpak/app/org.onlyoffice.desktopeditors/current/active/export/share/applications/org.onlyoffice.desktopeditors.desktop`
6. Discover — `applications:org.kde.discover.desktop`
7. Spotify (Flatpak) — `file:///var/lib/flatpak/app/com.spotify.Client/current/active/export/share/applications/com.spotify.Client.desktop`
8. Joplin (Flatpak) — `file:///var/lib/flatpak/app/net.cozic.joplin_desktop/current/active/export/share/applications/net.cozic.joplin_desktop.desktop`
9. Kooha (Flatpak) — `file:///var/lib/flatpak/app/io.github.seadve.Kooha/current/active/export/share/applications/io.github.seadve.Kooha.desktop`
10. RustDesk — `applications:rustdesk.desktop`

The Windows themes also carry the older `/` → `launchers` list (System Settings,
Manage Software, Dolphin, Konsole, preferred browser); it is kept as-is.

These apps must be installed on the target system (system-wide Flatpaks for the
`/var/lib/flatpak` entries), otherwise the shortcut does not show.

## 3. Application menu

- Widget: Application Launcher (`org.kde.plasma.kickoff`) in the Windows layout,
  full-screen Application Dashboard (`org.kde.plasma.kickerdash`) in the
  macOS / Gnome layout
- Launcher icon: `/usr/share/pixmaps/taskbar-menu-icon.png` (`assets/pixmaps/`)
- Shortcut: none on the widget itself. `Meta` / `Meta+A` and `Alt+F1` come from
  Plasma's *Activate Application Launcher* action, set by the shortcut schemes.
  A widget shortcut would compete with it: every layout reset creates a new widget
  entry in kglobalaccel, and the old ones keep their key.
- Apps shown by name (`showAppsByName=true`)

## 4. Wallpaper

- Desktop: KPackage `/usr/share/backgrounds/odoo/` (`assets/backgrounds/odoo/`),
  which has `images/` (light) and `images_dark/` (dark).
- Sizes: every image exists as `1920x1080.png` (16:9) and `1920x1200.png` (16:10),
  in both wallpaper packages, light and dark. Plasma picks the one closest to the
  screen. The desktop images carry the "Prevent Croissantage" message, the lock
  screen ones do not.
- **Day/night cycle on**: `Image=file:///usr/share/backgrounds/odoo/#day-night`
  and `DynamicMode=1` (switch at sunrise / sunset).
- Do not ship `DarkLightScheduleState`: Plasma computes it at runtime.
- `[Wallpaper] Image=Odoo` → `/usr/share/wallpapers/Odoo/` (`assets/wallpapers/Odoo/`).

## 5. No machine-specific state

Layout scripts must not contain values saved from one particular desktop:
popup sizes (`popupWidth` / `popupHeight`), config dialog sizes (`/ConfigDialog`),
desktop icon positions (`ItemGeometries*`), saved schedules.

## 6. Everything in the repo

Every file a theme references must live in this repository and be installed
by `odooos-theme-selector` (a new hard-coded asset path must be added to
`install_theme_assets` in `odooos_theme_selector/installer.py`, and to the
per-user path rewrite in [MANUAL-INSTALL.md](MANUAL-INSTALL.md)). Hard-coded paths and where they come from:

| Installed path                              | Repo source                     |
|---------------------------------------------|---------------------------------|
| `/usr/share/backgrounds/odoo/`              | `assets/backgrounds/odoo/`      |
| `/usr/share/wallpapers/Odoo/`               | `assets/wallpapers/Odoo/`       |
| `/usr/share/pixmaps/taskbar-menu-icon.png`  | `assets/pixmaps/`               |
| `/usr/share/plasma/look-and-feel/odoo-*`    | `look-and-feel/<Layout>/odoo-*` |
