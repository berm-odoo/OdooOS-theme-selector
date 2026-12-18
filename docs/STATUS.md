# Project status

Where Odoo-OS stands (2026-12-16) and what comes next. Target: Kubuntu / Ubuntu
26.04, KDE Plasma 6.6, Wayland.

## Done

### Global themes

Four Plasma global themes (look-and-feel packages), two layouts × light/dark:

| Theme ID             | Name                          | Colours     | Icons           |
|----------------------|-------------------------------|-------------|-----------------|
| `odoo-windows-light` | Odoo Light (Windows)          | BreezeLight | `breeze`        |
| `odoo-windows-dark`  | Odoo Dark (Windows)           | BreezeDark  | `breeze-dark`   |
| `odoo-gnome-light`   | Odoo Light (macOS / Gnome)    | BreezeLight | `Papirus-Light` |
| `odoo-gnome-dark`    | Odoo Dark (macOS / Gnome)     | BreezeDark  | `Papirus-Dark`  |

- **Windows layout**: the two original Odoo themes, copied from the reference
  machine and harmonized: light and dark identical except colours and icons, Breeze
  Plasma style everywhere, day/night wallpaper kept, saved popup sizes and other
  machine-specific state removed.
- **macOS / Gnome layout**: floating top bar (full-screen Application Dashboard,
  tray, clock, show desktop) and a floating bottom dock (pinned apps, dodges
  windows).
- Both layouts pin the same 10 applications.
- Every file a theme references (wallpapers, menu icon) is in `assets/`.
- Icons: GNOME's Adwaita and Ubuntu's Yaru were tested on the machine and rejected;
  Papirus is the most complete set for Plasma (see
  [THEME-REQUIREMENTS.md](THEME-REQUIREMENTS.md)).

Rules every theme must follow: [THEME-REQUIREMENTS.md](THEME-REQUIREMENTS.md).

### Keyboard shortcuts

- One Plasma shortcut scheme per layout (`shortcuts/odoo-windows.kksrc`,
  `shortcuts/odoo-gnome.kksrc`), listing only the actions Odoo-OS changes; full
  tables in [SHORTCUTS.md](SHORTCUTS.md).
- Gnome set: Meta alone or Meta+W opens the Overview, Meta+A the app launcher,
  Meta+Space KRunner, Meta+Q closes the window.
- Installed into `/usr/share/kcmkeys/`, they show up in *System Settings → Keyboard
  → Shortcuts → Import…*. `odooos-theme-selector apply` loads the matching one
  with the theme. This replaces the `odoo-os-shortcuts` import tool and its own
  `.conf` format.
- Plasma 6 notes learned the hard way: Meta alone is a normal kglobalaccel key (the
  Plasma 5 `kwinrc [ModifierOnlyShortcuts]` setting is ignored), and key sequences
  must be sent to kglobalaccel as 4 ints or KWin aborts.

### Install script (`odooos-theme-selector`)

Ported from `install.sh` to Python (standard library only). Installing runs only as
root, since it installs packages with apt; the `--user` mode of `install.sh` is gone.

- `sudo ./odooos-theme-selector`: system-wide into `/usr/share`, and itself
  into `/usr/lib/odooos-theme-selector/` with `odooos-theme-selector` and
  `odooos-theme-selector-gui` in `/usr/bin` and a menu entry; also apt-installs
  the packages the themes and the window need (`papirus-icon-theme`, PyQt6,
  Kirigami). Runs only from the repository: the installed copy refuses.
- `sudo ./odooos-theme-selector --prefix DIR`: staging / packaging (also installs the packages).
- Installs the themes, assets and shortcut schemes; applies nothing. Removes the
  `odoo-os-shortcuts` tool and its sets left by older versions.
- `./odooos-theme-selector apply <choice>`: applies a global theme with its
  layout (`plasma-apply-lookandfeel --resetLayout`) and the matching shortcut
  scheme, in the Plasma session of the user who ran it (or `--user NAME`).
- `apply` for yourself needs no root and no sudo rights: it only touches your
  own session and settings. Installing and `apply --user NAME` for someone else
  need root: started as a normal user, the script runs itself again through sudo.
  From a root shell, `apply` targets the user logged in to the desktop (and asks
  for `--user` if there are several).
- `apply` finds the themes and schemes where Plasma does: the user's data
  directory (`$XDG_DATA_HOME`, default `~/.local/share`), then `/usr/local/share`
  and `/usr/share`; schemes fall back to the repository's `shortcuts/`. So it
  also works after a per-user install (docs/MANUAL-INSTALL.md).
- The launcher widgets no longer set their own `Alt+F1`: each layout reset left a
  dead widget entry holding the key, so the scheme could not set it.

### Tested on the test machine

On a freshly installed machine: system-wide install, Odoo Dark (macOS / Gnome)
applied with its layout, Gnome shortcuts imported, Papirus installed by the script.

`apply` without root: as `odoo` with no cached sudo credentials, and as a new user
who is not in the sudo group (headless Plasma session: virtual KWin + plasmashell).
Theme, layout, autosync and shortcuts applied; `--user` for someone else falls
back to sudo and is refused.

`apply` after a per-user install (system-wide Odoo themes and schemes moved away,
user not in the sudo group): themes from `~/.local/share` with the rewritten
wallpaper and icon paths, schemes from the repository or `~/.local/share/kcmkeys`,
autosync, a custom `XDG_DATA_HOME`, and root applying with `--user`.

### Open issues

Desktop:
- The launcher's Favorites are empty on a fresh install: both layouts set
  `favoritesPortedToKAstats=true` with no favorites, so Plasma imports none
  (plan step 6).
- The wallpapers only exist in 1920x1080 and are drawn with `FillMode=0`
  (stretch): distorted on 16:10 screens, blurry on HiDPI ones (plan step 5).
- The pinned apps assume software the package does not depend on: five system-wide
  Flatpaks (Discord, ONLYOFFICE, Spotify, Joplin, Kooha, by their
  `/var/lib/flatpak/...` path), Google Chrome and RustDesk. A missing one leaves a
  dead launcher; a per-user Flatpak (`~/.local/share/flatpak`) is not matched.
- Papirus folders are blue, not Odoo purple (`papirus-folders` is not in the Ubuntu
  archive).
- The old provisioning themes `odoo-light` / `odoo-dark` stay installed next to
  the new ones.

Selector and window:
- Applying resets the user's panels (`--resetLayout`): their own widgets are lost.
  The window says so; the command does not.
- Shortcuts of an app that is not installed or has never been started (Flameshot,
  for example, which is not a dependency) are skipped. They are reported, but
  applying again after starting the app is the only fix.
- There is no undo: applying a theme does not keep the previous shortcuts, and
  removing the package leaves the user's settings pointing at themes and
  wallpapers that no longer exist.
- The window is in English only.

Not tested yet:
- The GNOME workspace keys of the Gnome scheme (switch, move the window along,
  first workspace) and their Plasma defaults restored by the Windows scheme:
  KWin's action names (`Switch Window Left`, `Window One Desktop to the Left`,
  `Window to Desktop 1`…) are from KWin 6, not read on the test machine yet.
- Automatic switching at sunset (only daytime so far).
- The first-login window at a real graphical login of a *new* user (tested:
  existing user with the marker removed, and a new user in a headless session).
- Several screens (the layouts are built for one), X11 sessions (the target is
  Wayland), HiDPI scaling.

Package:
- lintian: no man pages for the two commands; the PDF is not registered with
  doc-base.
- Not in an apt repository and not signed: every update is a manual
  `apt install ./….deb`.
- The `install` subcommand is now a developer tool; its error hints still say
  `sudo odooos-theme-selector` instead of the package.
- `docs/THEME-REQUIREMENTS.md` still says `odooos-theme-selector` installs Papirus
  (the package depends on it now).

## Plan

1. **Port the install script to Python.** Done.
   - Done: `odooos-theme-selector` installs the same files as `install.sh`
     (checked file by file on the test machine). It runs only as root, so the
     `--user` mode is dropped.
   - Done: the `odoo-os-shortcuts` script is replaced by two Plasma shortcut
     schemes (`.kksrc`), installed by `odooos-theme-selector`.
2. **Make the script a selector.** Done: `apply` works for all six choices
   (tested on the test machine). Besides installing, it applies a choice for the
   current user:

   | Choice              | Theme applied                                        | Shortcuts |
   |---------------------|------------------------------------------------------|-----------|
   | `windows-light`     | `odoo-windows-light`                                 | Windows   |
   | `windows-dark`      | `odoo-windows-dark`                                  | Windows   |
   | `windows-autosync`  | light/dark following the time of day (Plasma's automatic theme switching) | Windows   |
   | `gnome-light`       | `odoo-gnome-light`                                   | Gnome     |
   | `gnome-dark`        | `odoo-gnome-dark`                                    | Gnome     |
   | `gnome-autosync`    | light/dark following the time of day                 | Gnome     |

   Applying a choice sets the global theme with its layout and loads the
   matching shortcut scheme. Plasma has no command-line way to load a scheme, so
   the selector reads the `.kksrc` file and sends its shortcuts to kglobalaccel
   over D-Bus.

   `-autosync` applies the light theme with its layout, then sets
   `DefaultLightLookAndFeel` / `DefaultDarkLookAndFeel` and
   `AutomaticLookAndFeel=true` in the user's `kdeglobals`. Plasma's
   `lookandfeelautoswitcher` module picks up the change, applies the variant for
   the current time of day right away and switches at sunrise / sunset. The other
   choices also write their layout's light / dark pair, so turning automatic
   switching on later in System Settings keeps the layout; applying them turns
   automatic switching off. The switch at sunset itself is not tested yet (only
   daytime so far).
3. **Qt front end.** A small Qt app over the selector: preview of each choice, one
   click to apply. Meant to become the first-login greeter, where each user picks
   their theme, layout and shortcuts. In progress on branch `qt-app`.
   - Done: `odooos-theme-selector-gui` (PyQt6 + Kirigami, both already on
     Kubuntu). Two layout cards with the theme's own preview (light or dark,
     following the appearance), Light / Dark / Automatic, Apply. It starts on the
     user's current choice, applies in the background, and reports success, unset
     shortcuts or errors in the window. Runs as the user, no root.
   - Tested on the test machine, driven over AT-SPI: Windows Light, macOS / Gnome
     Automatic and Dark applied from the window; a missing theme shows the error.
     The accessibility "Press" and "Toggle" actions both select a choice.
   - Done: installed by `sudo ./odooos-theme-selector` with the selector itself:
     the program in `/usr/lib/odooos-theme-selector/`, both commands linked into
     `/usr/bin`, an *Odoo-OS Desktop* menu entry
     (`applications/odooos-theme-selector.desktop`, the window's Wayland app id
     matches it), and its Qt packages through apt. Tested on the test machine:
     staging and system-wide installs, the installed command and window as a
     normal user, the menu entry indexed by Plasma, and MANUAL-INSTALL's steps
     giving the same files.
   - Done: first-login service, `systemd/odooos-theme-selector-first-login.service`,
     installed into `/usr/lib/systemd/user/` but not enabled (a preset keeps it
     off when presets are applied). `sudo systemctl --global enable …` turns it
     on for every user: at each Plasma login it runs
     `odooos-theme-selector-gui --first-login` unless
     `~/.local/state/odooos-theme-selector/first-login-done` exists. The window
     then welcomes the user and writes that marker when they close it; logging
     out with it open leaves no marker, so it opens again next time.
   - Tested on the test machine: installed and disabled, a real login does not
     open it, the preset keeps it disabled. Enabled globally, in a headless Plasma
     session of a new user: it is pulled in by `graphical-session.target`, opens
     the welcome window, closing writes the marker, the next start is skipped,
     stopping it (logout) writes none, and it is skipped outside Plasma.
     Not tested yet: a real graphical login of a new user with it enabled.
4. **Debian package.** Ship everything as a `.deb`: themes, assets, shortcut sets,
   the selector and the Qt app, with `papirus-icon-theme` as a dependency instead
   of the script installing it. In progress on branch `debian-package`.
   - Done: `debian/` (debhelper 13, native, `Architecture: all`). It installs the
     same files, modes and `/usr/bin` links as `odooos-theme-selector install`
     (checked by staging both and comparing). The first-login service stays off
     (`dh_installsystemduser` overridden, preset shipped). On first install,
     `preinst` removes the copies the script made and the old `odoo-os-shortcuts`
     files, unless a package owns them.
   - Tested on the test machine (Ubuntu 26.04.1, Plasma 6.6.7): `dpkg-buildpackage
     -us -uc -b` builds `odooos-theme-selector_0.1.0_all.deb`. Every dependency
     exists in 26.04 (`kreadconfig6` / `kwriteconfig6` are in `libkf6config-bin`).
     apt pulls in `papirus-icon-theme`, and the service stays disabled (globally
     and per user). `apply gnome-dark` from `/usr/bin` works with 27 shortcuts. In
     the window, driven over AT-SPI, Windows Light and macOS / Gnome Automatic
     both apply. Remove and purge leave no files. Installing over a script install
     clears its stray files and the old `odoo-os-shortcuts` files; reinstalling
     works and `dpkg -V` is clean. With the service enabled, a real graphical
     login (reboot, SDDM autologin) opens the welcome window. Closing it writes
     the marker, and the next start is skipped.
   - Done: the PDF guide to import the shortcuts by hand ships as
     `/usr/share/doc/odooos-theme-selector/import-keyboard-shortcuts.pdf`,
     uncompressed so it opens with a double click.
   - Done: version 0.2.0, the same in `debian/changelog` and the app
     (`--version`). A top-level `Makefile` builds it on Ubuntu (`make build-deps`,
     `make deb` into `dist/`, `make lint`, `make clean`), tested on the test
     machine from a fresh install. `make deb` refuses to build when the two
     versions differ.
   - lintian: `no-manual-page` for both commands (warnings), and
     `possible-documentation-but-no-doc-base-registration` for the PDF (info). The missing
     copyright file is fixed: `debian/copyright`, MIT, BE SysAdmins Team.
   - To decide: what becomes of the `install` subcommand once the package exists
     (its error hints still say `sudo odooos-theme-selector`).

Next steps, in no particular order:

5. **Wallpapers for 16:10 screens.** Today both wallpaper packages
   (`assets/backgrounds/odoo/`: desktop, day/night; `assets/wallpapers/Odoo/`:
   lock screen) hold only `1920x1080.png` in `images/` and `images_dark/`, and
   the layouts stretch it (`FillMode=0`).
   - Get 1920x1200 light and dark versions from the original artwork, not
     stretched or cropped from 1920x1080: the logo and the "Prevent Croissantage"
     text must keep their place.
   - Add them as `contents/images/1920x1200.png` and
     `contents/images_dark/1920x1200.png` in both packages. Plasma picks the
     image whose size is closest to the screen's, so nothing else has to point at
     them, and `debian/odooos-theme-selector.install` already copies the whole
     directories.
   - Decide the fill mode for other ratios (ultrawide, 4:3): keep stretch, or
     switch to `FillMode=2` (scaled and cropped) in the four layout scripts and
     THEME-REQUIREMENTS.
   - Optional: larger sizes (2560x1600, 3840x2160) so HiDPI screens are sharp.
   - Test on the test machine at 1920x1080 and 1920x1200 (`kscreen-doctor`):
     desktop by day and by night, lock screen, both layouts. Users who already
     applied a theme pick up the new sizes with the package update, without
     applying again (the wallpaper setting points at the package directory).

6. **Favorites in the launcher.** Kickoff (Windows) and the Application
   Dashboard (macOS / Gnome) keep favorites in Plasma's activity database
   (KActivities stats), not in their config. They import their `favorites`
   setting into it once, on first load, unless `favoritesPortedToKAstats` is
   true. Both layouts set it to true without listing any, hence the empty
   Favorites.
   - Decide the list (for example System Settings, Dolphin, Konsole, Chrome,
     ONLYOFFICE, Discover) and its order. Use the same apps in both layouts
     (THEME-REQUIREMENTS requirement 2 does this for the pinned apps).
   - In the four layout scripts: write `favorites` (comma-separated
     `applications:…desktop` entries) and drop `favoritesPortedToKAstats=true`.
   - First check on the test machine that the import works from a layout script
     in Plasma 6.6, and what applying a theme again does to a user's favorites.
     The import may add the defaults back, or duplicate them, every time
     `--resetLayout` creates a new launcher. Favorites are shared by every
     launcher of the user, so switching layout should keep them.
   - The Flatpak apps need the same care as the pinned apps: their
     `.desktop` names, and what happens when they are not installed.
   - Add the list to THEME-REQUIREMENTS, and test a fresh user, applying again,
     and switching between the two layouts.
