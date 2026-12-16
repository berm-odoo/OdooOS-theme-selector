# Keyboard shortcuts

> The source of truth is `shortcuts/*.conf`; keep these tables in sync when a
> key changes. Key choices are still open for review.

Decisions so far:
- **Different sets per layout**: Windows themes get Windows-style keys, macOS / Gnome
  themes get Gnome / macOS-style keys. A shared base is identical in both.
- **Screenshots: keep both tools**: Flameshot on `Print`, Spectacle on `Meta+Shift+S`.
- **Delivery: manual import**: `odooos-theme-selector` installs the sets, nothing is applied
  automatically. Sysadmins import a set per user; a first-login greeter will let
  users choose later. A user's other shortcuts are always kept.

`Meta` = the Windows / Super key. ✅ = already the Plasma default, nothing to do.

## 1. Shared base (all themes)

| Action                          | Keys                  | Notes                                         |
|---------------------------------|-----------------------|-----------------------------------------------|
| Lock screen                     | `Meta+L`              | ✅ Matches the wallpaper ("Windows Key + L")  |
| Log out / session menu          | `Ctrl+Alt+Del`        | ✅                                            |
| Switch windows                  | `Alt+Tab`             | ✅                                            |
| Close window                    | `Alt+F4`              | ✅                                            |
| Screenshot (Flameshot capture)  | `Print`               | From the test machine                         |
| Screenshot (Spectacle)          | `Meta+Shift+S`        | From the test machine                         |
| Terminal (Konsole)              | `Ctrl+Alt+T`          | Ubuntu habit                                  |
| Files (Dolphin)                 | `Meta+E`              |                                               |
| System Settings                 | `Meta+I`              |                                               |
| Search / run (KRunner)          | `Alt+Space`, `Alt+F2` | ✅                                            |
| Switch virtual desktop          | `Meta+Ctrl+Left/Right`| ✅                                            |

## 2. Windows layout (`odoo-windows-*`)

| Action                     | Keys                     | Notes                                   |
|----------------------------|--------------------------|-----------------------------------------|
| App menu (Kickoff)         | `Meta` (alone), `Alt+F1` | ✅ Start menu                           |
| Show desktop               | `Meta+D`                 | ✅                                      |
| Task view (Overview)       | `Meta+Tab`               | Windows "Task view"; replaces the Plasma default (window switcher) |
| Run dialog (KRunner)       | `Meta+R`                 | Spectacle region recording keeps `Meta+Shift+R` |
| Maximise                   | `Meta+Up`                | Windows; replaces "tile to top"         |
| Minimise                   | `Meta+Down`              | Windows; replaces "tile to bottom"      |
| Snap left / right          | `Meta+Left/Right`        | ✅                                      |
| Open pinned app N          | `Meta+1` … `Meta+9`      | ✅ Taskbar entries                      |
| Task manager (System Monitor) | `Ctrl+Shift+Esc`      |                                         |

## 3. macOS / Gnome layout (`odoo-gnome-*`)

| Action                          | Keys                    | Notes                                         |
|---------------------------------|-------------------------|-----------------------------------------------|
| Overview (all windows)          | `Meta` (alone)          | Gnome "Activities"; replaces "open app menu"  |
| App grid (full-screen launcher) | `Meta+A`, `Alt+F1`      | Gnome "Show apps"; `Alt+F1` kept from today   |
| Search (KRunner)                | `Meta+Space`            | macOS Spotlight                               |
| Switch apps                     | `Meta+Tab`              | Gnome / macOS habit                           |
| Close window                    | `Meta+Q`                | macOS habit (in addition to `Alt+F4`)         |
| Hide (minimise)                 | `Meta+H`                | Gnome / macOS                                 |
| Maximise / restore              | `Meta+Up`               | Gnome; replaces "tile to top"                 |
| Restore / minimise              | `Meta+Down`             | Gnome; replaces "tile to bottom"              |
| Tile left / right               | `Meta+Left/Right`       | ✅                                            |
| Switch desktop                  | `Meta+PgUp/PgDown`      | Gnome; replaces maximise / minimise           |
| Open dock app N                 | `Meta+1` … `Meta+9`     | ✅                                            |
| Show desktop                    | `Meta+D`                | ✅                                            |

## 4. Not shipped

- The easter-egg shortcut on the test machine (`Meta+Ctrl+Alt+Shift+O`) is a
  personal shortcut and stays out of the repo.

## 5. Delivery

No automatic switching. The goal is a first-login greeter where users choose
their theme, layout and shortcut set; until then, sysadmins import a set by hand.

- `shortcuts/base.conf`, `shortcuts/windows.conf`, `shortcuts/gnome.conf`: the sets.
  Every action changed by one layout file must also be listed in the other, so
  importing a set fully replaces the previous one.
- `shortcuts/odoo-os-shortcuts <windows|gnome>` imports *base + layout* (installed
  by `odooos-theme-selector` as `odoo-os-shortcuts`). Only the listed actions are touched;
  everything else the user changed is kept.
  - **Live** (default, run as the logged-in user): changed through Plasma's
    shortcut service over D-Bus, active immediately. On Plasma 6 Wayland that
    service lives inside KWin, so it cannot be restarted and its file cannot be
    edited while the session runs.
  - **Offline** (`--config-dir DIR`): writes the config files of a user who is not
    logged in, or of `/etc/skel/.config` for new accounts. Active at next login.

### Usage

```sh
odoo-os-shortcuts --list                                  # available sets
odoo-os-shortcuts gnome                                   # logged-in user, applies now
sudo odoo-os-shortcuts windows --config-dir /home/alice/.config   # alice, next login
sudo odoo-os-shortcuts windows --config-dir /etc/skel/.config     # new accounts
```

Run as root for another user's `~/.config`, the files are given back to that
user. Live mode reports actions it could not set (for example an app that is not
installed) and exits with status 1.

## 6. Conflicts found on the test machine

- `Meta+Q` opens the Activity switcher and `Meta+A` cycles activities: the Gnome
  set clears both, the Windows set restores them.
- Konsole `Ctrl+Alt+T`, Dolphin `Meta+E`, System Settings `Meta+I` and Spectacle
  `Meta+Shift+S` are already defaults; the base set pins them anyway.
- `Meta+R` is Spectacle's region recording by default: the Windows set leaves it
  `Meta+Shift+R` only, the Gnome set restores both.
- `Meta` alone is a normal shortcut key in Plasma 6 (`Meta` in the shortcut list,
  as in Plasma's own `Meta, Alt+F1` for the launcher). The Plasma 5 setting
  `kwinrc [ModifierOnlyShortcuts]` is ignored; the sets delete it if present.
- Spectacle also takes `Print` by default: the base set removes it, so `Print`
  goes to Flameshot.
