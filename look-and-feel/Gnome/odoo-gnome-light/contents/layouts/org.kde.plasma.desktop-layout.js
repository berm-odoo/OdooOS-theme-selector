// Odoo-OS — macOS / Gnome-style layout: top bar + bottom dock.
// Shared by odoo-gnome-light and odoo-gnome-dark: keep both files identical.
// Requirements: docs/THEME-REQUIREMENTS.md

var plasma = getApiVersion(1);

// Same pinned apps as the Windows themes (requirement 2).
var launchers = [
    "applications:org.kde.dolphin.desktop",
    "applications:org.kde.konsole.desktop",
    "file:///var/lib/flatpak/app/com.discordapp.Discord/current/active/export/share/applications/com.discordapp.Discord.desktop",
    "applications:google-chrome.desktop",
    "file:///var/lib/flatpak/app/org.onlyoffice.desktopeditors/current/active/export/share/applications/org.onlyoffice.desktopeditors.desktop",
    "applications:org.kde.discover.desktop",
    "file:///var/lib/flatpak/app/com.spotify.Client/current/active/export/share/applications/com.spotify.Client.desktop",
    "file:///var/lib/flatpak/app/net.cozic.joplin_desktop/current/active/export/share/applications/net.cozic.joplin_desktop.desktop",
    "file:///var/lib/flatpak/app/io.github.seadve.Kooha/current/active/export/share/applications/io.github.seadve.Kooha.desktop",
    "applications:rustdesk.desktop"
];
var legacyLaunchers = [
    "applications:systemsettings.desktop",
    "applications:org.kubuntu.manage-software.desktop",
    "applications:org.kde.dolphin.desktop",
    "applications:org.kde.konsole.desktop",
    "preferred://browser"
];

// --- Desktop: Odoo wallpaper with day/night cycle (requirement 4) ---
desktops().forEach(function (desktop) {
    desktop.wallpaperPlugin = "org.kde.image";
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktop.writeConfig("Image", "file:///usr/share/backgrounds/odoo/#day-night");
    desktop.writeConfig("DynamicMode", "1");
    desktop.writeConfig("FillMode", "0");
    desktop.writeConfig("SlidePaths", "/usr/share/wallpapers/");
});

// --- Top bar: full-screen launcher | global menu | spacer | tray, clock, show desktop ---
var top = new Panel;
top.location = "top";
top.height = 40;
top.alignment = "center";
top.lengthMode = "fill";
top.hiding = "none";        // always visible
top.floating = true;

// Full-screen app launcher (Application Dashboard), Gnome-overview style.
var launcher = top.addWidget("org.kde.plasma.kickerdash");
launcher.currentConfigGroup = ["General"];
launcher.writeConfig("icon", "/usr/share/pixmaps/taskbar-menu-icon.png");
launcher.writeConfig("showAppsByName", "true");
launcher.writeConfig("favoritesPortedToKAstats", "true");
launcher.writeConfig("systemFavorites", "suspend,hibernate,reboot,shutdown");

// Global menu: the menu bar of the active window, macOS style.
top.addWidget("org.kde.plasma.appmenu");

var spacer = top.addWidget("org.kde.plasma.panelspacer");
spacer.currentConfigGroup = ["General"];
spacer.writeConfig("expanding", "true");

top.addWidget("org.kde.plasma.marginsseparator");
top.addWidget("org.kde.plasma.systemtray");

var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");
clock.writeConfig("showSeconds", "false");
clock.writeConfig("fontWeight", "400");

top.addWidget("org.kde.plasma.showdesktop");

// --- Bottom dock: pinned apps, centred, fits its content, dodges windows ---
var dock = new Panel;
dock.location = "bottom";
dock.height = 70;
dock.alignment = "center";
dock.lengthMode = "fit";
dock.hiding = "dodgewindows";
dock.floating = true;

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = [];
tasks.writeConfig("launchers", legacyLaunchers.join(","));
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", launchers.join(","));
