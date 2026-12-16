from dataclasses import dataclass


@dataclass(frozen=True)
class ThemeChoice:
    name: str
    look_and_feel_package_name: str
    shortcut_scheme_file_name: str


THEME_CHOICES: dict[str, ThemeChoice] = {
    theme_choice.name: theme_choice
    for theme_choice in [
        ThemeChoice("windows-light", "odoo-windows-light", "odoo-windows.kksrc"),
        ThemeChoice("windows-dark", "odoo-windows-dark", "odoo-windows.kksrc"),
        ThemeChoice("gnome-light", "odoo-gnome-light", "odoo-gnome.kksrc"),
        ThemeChoice("gnome-dark", "odoo-gnome-dark", "odoo-gnome.kksrc"),
    ]
}
