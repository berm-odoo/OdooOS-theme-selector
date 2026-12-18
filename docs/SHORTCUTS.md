# Keyboard shortcuts

> The source of truth is `shortcuts/odoo-windows.kksrc` and
> `shortcuts/odoo-gnome.kksrc`; keep these tables in sync when a key changes. Key choices are still open for review.

Decisions so far:
- **Different sets per layout**: Windows themes get Windows-style keys, macOS / Gnome
  themes get Gnome / macOS-style keys. A shared base (section 1) is identical in
  both scheme files.
- **Screenshots: keep both tools**: Flameshot on `Print`, Spectacle on `Meta+Shift+S`.
- **Delivery: Plasma shortcut schemes**: `odooos-theme-selector` installs one
  scheme per layout. `odooos-theme-selector apply <choice>` loads the matching
  one together with the theme; it can also be loaded by hand in System Settings.
  A user's other shortcuts are always kept.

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
| Switch desktop left / right | `Meta+Ctrl+Left/Right` | ✅ Windows "virtual desktops"           |
| Move window to desktop left / right | `Meta+Ctrl+Shift+Left/Right` | ✅                        |
| First desktop              | `Meta+F1`, `Ctrl+F1`     | ✅                                      |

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
| Switch workspace left / right   | `Meta+PgUp/PgDown`, `Meta+Alt+Left/Right`, `Ctrl+Alt+Left/Right` | Gnome; `Meta+PgUp/PgDown` replace maximise / minimise |
| Move window to workspace left / right | `Meta+Shift+PgUp/PgDown`, `Meta+Alt+Shift+Left/Right`, `Ctrl+Alt+Shift+Left/Right` | Gnome |
| First workspace / move window there | `Meta+Home` / `Meta+Shift+Home` | Gnome (no "last workspace" action in KWin) |
| Open dock app N                 | `Meta+1` … `Meta+9`     | ✅                                            |
| Show desktop                    | `Meta+D`                | ✅                                            |

## 4. Not shipped

- The easter-egg shortcut on the test machine (`Meta+Ctrl+Alt+Shift+O`) is a
  personal shortcut and stays out of the repo.

## 5. Delivery

The goal is a first-login greeter where users choose their theme, layout and
shortcut set. Until then, `odooos-theme-selector apply` or System Settings.

- `shortcuts/odoo-windows.kksrc` and `shortcuts/odoo-gnome.kksrc` are Plasma
  shortcut schemes (the format of *Export Scheme* in System Settings), named
  "Odoo (Windows)" and "Odoo (macOS / Gnome)" by their `[Settings] Name=` line.
- They list only the actions Odoo-OS changes. Both files must list the same
  actions, so loading one fully replaces the other; an empty value clears a
  shortcut.
- `odooos-theme-selector` installs them into `/usr/share/kcmkeys/`, next to
  Plasma's own schemes, so they show up in the scheme list.

### Loading a scheme

- **With the theme**: `odooos-theme-selector apply gnome-dark` (or another
  choice) applies the global theme, then loads the matching scheme into the
  user's session: the user who ran it (through sudo), the user logged in to the
  desktop when run from a root shell, or `--user NAME`.
  Plasma has no command-line way to load a scheme, so the selector reads the
  `.kksrc` file and sends each shortcut to kglobalaccel over D-Bus (with
  `busctl`). The scheme's keys win: a key held by an action outside the scheme
  is taken from it and reported ("freed Alt+F1 from …"), as System Settings does
  when a key is reassigned. It also reports actions it skipped (app not installed
  or never started) or could not set; the latter makes it exit with status 1.
- **By hand**: *System Settings → Keyboard → Shortcuts → Import…*, pick
  *Odoo (Windows)* or *Odoo (macOS / Gnome)*, then *Import* and *Apply*. Step by step,
  with screenshots, for end users: [shortcuts-import/import-keyboard-shortcuts.pdf](shortcuts-import/import-keyboard-shortcuts.pdf).

Either way, only the actions in the scheme change.

## 6. Conflicts found on the test machine

- `Meta+Q` opens the Activity switcher and `Meta+A` cycles activities: the Gnome
  scheme clears both, the Windows scheme restores them.
- Konsole `Ctrl+Alt+T`, Dolphin `Meta+E`, System Settings `Meta+I` and Spectacle
  `Meta+Shift+S` are already defaults; both schemes pin them anyway.
- `Meta+Alt+Left/Right` focus the window to the left / right in KWin: the Gnome
  scheme clears them for the workspace keys, the Windows scheme restores them.
  The Gnome scheme also drops Plasma's `Meta+Ctrl+Left/Right`,
  `Meta+Ctrl+Shift+Left/Right` and `Meta+F1`, `Ctrl+F1` for desktops, which GNOME does not have.
- `Meta+R` is Spectacle's region recording by default: the Windows scheme
  leaves it `Meta+Shift+R` only, the Gnome scheme restores both.
- `Meta` alone is a normal shortcut key in Plasma 6 (`Meta` in the shortcut list,
  as in Plasma's own `Meta, Alt+F1` for the launcher). The Plasma 5 setting
  `kwinrc [ModifierOnlyShortcuts]` is ignored.
- Spectacle also takes `Print` by default: both schemes set its launcher to
  `Meta+Shift+S` only, so `Print` goes to Flameshot.
