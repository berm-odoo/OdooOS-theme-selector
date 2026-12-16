from dataclasses import dataclass
from enum import Enum


class Appearance(Enum):
    LIGHT = "light"
    DARK = "dark"
    AUTOSYNC = "autosync"  # Plasma switches between the light and dark variants by time of day


@dataclass(frozen=True)
class ThemeChoice:
    layout_name: str
    appearance: Appearance
    light_look_and_feel_package_name: str
    dark_look_and_feel_package_name: str
    shortcut_scheme_file_name: str

    @property
    def name(self) -> str:
        return f"{self.layout_name}-{self.appearance.value}"

    @property
    def follows_time_of_day(self) -> bool:
        return self.appearance is Appearance.AUTOSYNC

    @property
    def look_and_feel_package_name_to_apply(self) -> str:
        """Applied first, with its layout. For autosync, Plasma then swaps in the dark variant at night."""
        return self.dark_look_and_feel_package_name if self.appearance is Appearance.DARK else self.light_look_and_feel_package_name

    def describe(self) -> str:
        if self.follows_time_of_day:
            global_theme_description = f"{self.light_look_and_feel_package_name} by day, {self.dark_look_and_feel_package_name} by night"
        else:
            global_theme_description = self.look_and_feel_package_name_to_apply
        return f"global theme {global_theme_description}, shortcuts {self.shortcut_scheme_file_name}"


def build_choices_for_layout(layout_name: str) -> list[ThemeChoice]:
    return [
        ThemeChoice(layout_name, appearance, f"odoo-{layout_name}-light", f"odoo-{layout_name}-dark", f"odoo-{layout_name}.kksrc")
        for appearance in Appearance
    ]


THEME_CHOICES: dict[str, ThemeChoice] = {
    theme_choice.name: theme_choice for layout_name in ("windows", "gnome") for theme_choice in build_choices_for_layout(layout_name)
}
