"""Apply a theme choice for a logged-in user: global theme with its layout, then the matching shortcut scheme."""
import sys
from pathlib import Path

from .errors import SelectorError
from .installer import REPOSITORY_ROOT
from .kglobalaccel import KGlobalAccelClient, ShortcutApplyReport
from .shortcut_schemes import read_shortcut_scheme
from .theme_choices import THEME_CHOICES, ThemeChoice
from .user_session import UserSession

REPOSITORY_SHORTCUTS_DIRECTORY = REPOSITORY_ROOT / "shortcuts"
INSTALL_HINT = "install first with sudo odooos-theme-selector, or for yourself only as in docs/MANUAL-INSTALL.md"


def apply_global_theme_with_layout(user_session: UserSession, look_and_feel_package_name: str) -> None:
    theme_apply = user_session.run_command(["plasma-apply-lookandfeel", "--apply", look_and_feel_package_name, "--resetLayout"])
    if theme_apply.returncode != 0:
        raise SelectorError(f"could not apply global theme {look_and_feel_package_name}: {(theme_apply.stderr or theme_apply.stdout).strip()}")
    print(f"Applied global theme {look_and_feel_package_name} with its layout for {user_session.user_name}")


def read_user_kdeglobals_entry(user_session: UserSession, key: str) -> str:
    """A [KDE] entry of the user's kdeglobals, with Plasma's defaults applied; empty when unset."""
    config_read = user_session.run_command(["kreadconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", key])
    return config_read.stdout.strip() if config_read.returncode == 0 else ""


def find_current_theme_choice(user_session: UserSession) -> ThemeChoice | None:
    """The choice matching what the user has now; None for a theme that is not one of ours."""
    if read_user_kdeglobals_entry(user_session, "AutomaticLookAndFeel") == "true":
        light_and_dark_pair = (read_user_kdeglobals_entry(user_session, "DefaultLightLookAndFeel"), read_user_kdeglobals_entry(user_session, "DefaultDarkLookAndFeel"))
        return next((theme_choice for theme_choice in THEME_CHOICES.values() if theme_choice.follows_time_of_day and (theme_choice.light_look_and_feel_package_name, theme_choice.dark_look_and_feel_package_name) == light_and_dark_pair), None)
    current_look_and_feel_package_name = read_user_kdeglobals_entry(user_session, "LookAndFeelPackage")
    return next((theme_choice for theme_choice in THEME_CHOICES.values() if not theme_choice.follows_time_of_day and theme_choice.look_and_feel_package_name_to_apply == current_look_and_feel_package_name), None)


def write_user_kdeglobals_entry(user_session: UserSession, key: str, value: str, notify_running_applications: bool = False) -> None:
    command = ["kwriteconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", key, value]
    if notify_running_applications:
        command.insert(1, "--notify")
    config_write = user_session.run_command(command)
    if config_write.returncode != 0:
        raise SelectorError(f"could not write {key} to {user_session.user_name}'s kdeglobals: {config_write.stderr.strip()}")


def configure_light_dark_switching(user_session: UserSession, theme_choice: ThemeChoice) -> None:
    """Point Plasma's automatic theme switching (the lookandfeelautoswitcher kded module) at the choice's light / dark pair.

    The pair is written for every choice, so turning automatic switching on later in System Settings keeps the layout.
    For autosync, the module is then notified: it applies the variant for the current time of day straight away,
    and switches at each sunrise / sunset of the day-night schedule.
    """
    write_user_kdeglobals_entry(user_session, "DefaultLightLookAndFeel", theme_choice.light_look_and_feel_package_name)
    write_user_kdeglobals_entry(user_session, "DefaultDarkLookAndFeel", theme_choice.dark_look_and_feel_package_name)
    if theme_choice.follows_time_of_day:
        write_user_kdeglobals_entry(user_session, "AutomaticLookAndFeel", "true", notify_running_applications=True)
        print(f"Enabled automatic switching: {theme_choice.light_look_and_feel_package_name} by day, {theme_choice.dark_look_and_feel_package_name} by night")


def print_shortcut_apply_report(shortcut_scheme_file: Path, report: ShortcutApplyReport) -> None:
    print(f"Applied {len(report.applied_assignments)} shortcuts from {shortcut_scheme_file}")
    for freed_key in report.freed_keys:
        print(f"freed {freed_key.key_sequence} from {freed_key.component_name} / {freed_key.action_name}")
    for shortcut_assignment in report.unregistered_assignments:
        print(f"skipped {shortcut_assignment.component_name} / {shortcut_assignment.action_name}: not registered (app not installed or never started)", file=sys.stderr)
    for shortcut_assignment in report.failed_assignments:
        print(f"could not set {shortcut_assignment.component_name} / {shortcut_assignment.action_name}", file=sys.stderr)


def find_installed_path(user_session: UserSession, relative_path: str) -> Path | None:
    """First copy in the user's data directories, in Plasma's order: per-user install first, then system-wide."""
    return next((data_directory / relative_path for data_directory in user_session.data_directories if (data_directory / relative_path).exists()), None)


def find_global_theme_preview(user_session: UserSession, look_and_feel_package_name: str) -> Path | None:
    """The installed theme's screenshot (the one System Settings shows), full size if it has one."""
    for preview_file_name in ("fullscreenpreview.jpg", "preview.png"):
        preview_file = find_installed_path(user_session, f"plasma/look-and-feel/{look_and_feel_package_name}/contents/previews/{preview_file_name}")
        if preview_file is not None:
            return preview_file
    return None


def ensure_global_themes_are_installed(user_session: UserSession, look_and_feel_package_names: tuple[str, ...]) -> None:
    for package_name in look_and_feel_package_names:
        if find_installed_path(user_session, f"plasma/look-and-feel/{package_name}/metadata.json") is None:
            searched_directories = ", ".join(str(data_directory / "plasma/look-and-feel") for data_directory in user_session.data_directories)
            raise SelectorError(f"global theme {package_name} not found in {searched_directories}: {INSTALL_HINT}")


def find_shortcut_scheme_file(user_session: UserSession, shortcut_scheme_file_name: str) -> Path:
    """An installed scheme (kcmkeys), else the repository's copy: a per-user install does not copy the schemes."""
    installed_scheme_file = find_installed_path(user_session, f"kcmkeys/{shortcut_scheme_file_name}")
    if installed_scheme_file is not None:
        return installed_scheme_file
    repository_scheme_file = REPOSITORY_SHORTCUTS_DIRECTORY / shortcut_scheme_file_name
    if repository_scheme_file.is_file():
        return repository_scheme_file
    raise SelectorError(f"shortcut scheme {shortcut_scheme_file_name} not found in kcmkeys/ nor in {REPOSITORY_SHORTCUTS_DIRECTORY}: {INSTALL_HINT}")


def apply_theme_choice(theme_choice: ThemeChoice, user_session: UserSession) -> ShortcutApplyReport:
    """Raises SelectorError when the theme cannot be applied. The report lists the shortcuts that could not be set."""
    ensure_global_themes_are_installed(user_session, (theme_choice.light_look_and_feel_package_name, theme_choice.dark_look_and_feel_package_name))
    shortcut_scheme_file = find_shortcut_scheme_file(user_session, theme_choice.shortcut_scheme_file_name)

    # Read the scheme before changing anything, so a broken scheme leaves the session untouched.
    shortcut_assignments = read_shortcut_scheme(shortcut_scheme_file)
    # Applying a global theme turns automatic switching off: re-enable it afterwards for the -autosync choices.
    apply_global_theme_with_layout(user_session, theme_choice.look_and_feel_package_name_to_apply)
    configure_light_dark_switching(user_session, theme_choice)
    report = KGlobalAccelClient(user_session).apply_shortcut_assignments(shortcut_assignments)
    print_shortcut_apply_report(shortcut_scheme_file, report)
    return report
