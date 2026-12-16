# Keyboard shortcuts — proposal

> **Status: draft for review.** Nothing below is implemented yet. Mark changes
> directly in this file, then we build it.

Decisions so far:
- **Different sets per layout**: Windows themes get Windows-style keys, macOS / Gnome
  themes get Gnome / macOS-style keys. A shared base is identical in both.
- **Screenshots: keep both tools**: Flameshot on `Print`, Spectacle on `Meta+Shift+S`.
- **Delivery: system default**: installed for every user; a user's own changes
  are kept.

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
| Run dialog (KRunner)       | `Meta+R`                 |                                         |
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

## 5. How it will be delivered (to build after review)

Plasma global themes cannot carry shortcuts, so each layout gets a shortcut file
(`shortcuts/windows.conf`, `shortcuts/gnome.conf`, plus `shortcuts/base.conf`):

- `install.sh` installs them; new users get the base + Windows set by default.
- A small helper (`odoo-os-shortcuts <layout>`) applies a set for the current
  user. It only touches the shortcuts listed in the files and keeps everything
  else the user changed.
- Switching from a Windows theme to a Gnome theme should also switch the keys.
  Plasma has no "theme applied" hook, so a user systemd unit watches
  `~/.config/kdeglobals` (where Plasma records `LookAndFeelPackage`) and runs the
  helper when the Odoo layout changes. To be validated on the test machine.
- Changing these shortcuts goes through `kglobalacceld`, Plasma's shortcut
  service, which keeps its own copy in memory: the helper stops it, writes the
  keys, then starts it again (about a second without global shortcuts).
