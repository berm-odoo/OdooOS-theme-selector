var plasma = getApiVersion(1);

var layout = {
    "desktops": [
        {
            "applets": [
            ],
            "config": {
                "/": {
                    "ItemGeometries-1280x800": "",
                    "ItemGeometries-1920x1080": "",
                    "ItemGeometries-2048x1152": "",
                    "ItemGeometriesHorizontal": "",
                    "formfactor": "0",
                    "immutability": "1",
                    "lastScreen": "0",
                    "wallpaperplugin": "org.kde.image"
                },
                "/ConfigDialog": {
                    "DialogHeight": "630",
                    "DialogWidth": "810"
                },
                "/Wallpaper/org.kde.image/General": {
                    "DarkLightScheduleState": "AAAAAQAAAAgAAAGejUjr+AAAAAAAAAGei2OpaAAAAZ6Li+YwAAAAAQAAAZ6PBfWoAAABno8uMnAAAAGekm9vCAAAAAAAAAGekIlN0AAAAZ6Qsa3AAAAAAQAAAZ6ULTBQAAABnpRVlCgAAAGel5X2AAAAAAAAAAGela798AAAAZ6V14TwAAAAAQAAAZ6ZVGcQAAABnpl87hAAAAGenLx8+AAAAAAAAAGemtS5yAAAAZ6a/WPwAAAAAQAAAZ6ee5IYAAABnp6kPEAAAAGeoeMD8AAAAAAAAAGen/qFQAAAAZ6gI1KQAAAAAQAAAZ6jorVQAAABnqPLgqAAAAGepwmK6AAAAAAAAAGepSBccAAAAZ6lSUkAAAAAAQAAAZ6oydC4AAABnqjyuWAAAAGerDAVyAAAAAAAAAGeqkZDQAAAAZ6qb0soAAAAAQAAAZ6t8OBoAAABnq4Z6FAAAAGesVagqAAAAAAAAAGer2w1yAAAAZ6vlVkIAAAAAQAAAZ6zF+hIAAABnrNBC4g=",
                    "DynamicMode": "",
                    "FillMode": "0",
                    "Image": "file:///usr/share/backgrounds/odoo/",
                    "SlidePaths": "/usr/share/wallpapers/"
                }
            },
            "wallpaperPlugin": "org.kde.image"
        }
    ],
    "panels": [
        {
            "alignment": "center",
            "applets": [
                {
                    "config": {
                        "/": {
                            "popupHeight": "509",
                            "popupWidth": "647"
                        },
                        "/General": {
                            "favoritesPortedToKAstats": "true",
                            "icon": "/usr/share/pixmaps/taskbar-menu-icon.png",
                            "showAppsByName": "true"
                        },
                        "/Shortcuts": {
                            "global": "Alt+F1"
                        }
                    },
                    "plugin": "org.kde.plasma.kickoff"
                },
                {
                    "config": {
                        "/General": {
                            "displayedText": "Name",
                            "wrapPage": "true"
                        }
                    },
                    "plugin": "org.kde.plasma.pager"
                },
                {
                    "config": {
                        "/": {
                            "launchers": "applications:systemsettings.desktop,applications:org.kubuntu.manage-software.desktop,applications:org.kde.dolphin.desktop,applications:org.kde.konsole.desktop,preferred://browser"
                        },
                        "/General": {
                            "launchers": "applications:org.kde.dolphin.desktop,applications:org.kde.konsole.desktop,file:///var/lib/flatpak/app/com.discordapp.Discord/current/active/export/share/applications/com.discordapp.Discord.desktop,applications:google-chrome.desktop,file:///var/lib/flatpak/app/org.onlyoffice.desktopeditors/current/active/export/share/applications/org.onlyoffice.desktopeditors.desktop,applications:org.kde.discover.desktop,file:///var/lib/flatpak/app/com.spotify.Client/current/active/export/share/applications/com.spotify.Client.desktop,file:///var/lib/flatpak/app/net.cozic.joplin_desktop/current/active/export/share/applications/net.cozic.joplin_desktop.desktop,file:///var/lib/flatpak/app/io.github.seadve.Kooha/current/active/export/share/applications/io.github.seadve.Kooha.desktop,applications:rustdesk.desktop"
                        }
                    },
                    "plugin": "org.kde.plasma.icontasks"
                },
                {
                    "config": {
                    },
                    "plugin": "org.kde.plasma.marginsseparator"
                },
                {
                    "config": {
                    },
                    "plugin": "org.kde.plasma.systemtray"
                },
                {
                    "config": {
                        "/": {
                            "popupHeight": "451",
                            "popupWidth": "560"
                        },
                        "/Appearance": {
                            "fontWeight": "400",
                            "showDate": "true",
                            "showSeconds": "false"
                        }
                    },
                    "plugin": "org.kde.plasma.digitalclock"
                },
                {
                    "config": {
                    },
                    "plugin": "org.kde.plasma.showdesktop"
                }
            ],
            "config": {
                "/": {
                    "formfactor": "2",
                    "immutability": "1",
                    "lastScreen": "0",
                    "wallpaperplugin": "org.kde.image"
                }
            },
            "height": 2.888888888888889,
            "hiding": "normal",
            "location": "bottom",
            "maximumLength": 106.66666666666667,
            "minimumLength": 106.66666666666667,
            "offset": 0
        }
    ],
    "serializationFormatVersion": "1"
}
;

plasma.loadSerializedLayout(layout);
