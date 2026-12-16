"""Apply a theme choice for a logged-in user: global theme with its layout, then the matching shortcut scheme."""
import sys
from pathlib import Path

from .errors import SelectorError
from .kglobalaccel import KGlobalAccelClient, ShortcutApplyReport
from .shortcut_schemes import read_shortcut_scheme
from .theme_choices import ThemeChoice
from .user_session import UserSession


def apply_global_theme_with_layout(user_session: UserSession, look_and_feel_package_name: str) -> None:
    theme_apply = user_session.run_command(["plasma-apply-lookandfeel", "--apply", look_and_feel_package_name, "--resetLayout"])
    if theme_apply.returncode != 0:
        raise SelectorError(f"could not apply global theme {look_and_feel_package_name}: {(theme_apply.stderr or theme_apply.stdout).strip()}")
    print(f"Applied global theme {look_and_feel_package_name} with its layout for {user_session.user_name}")


def print_shortcut_apply_report(shortcut_scheme_file: Path, report: ShortcutApplyReport) -> None:
    print(f"Applied {len(report.applied_assignments)} shortcuts from {shortcut_scheme_file.name}")
    for freed_key in report.freed_keys:
        print(f"freed {freed_key.key_sequence} from {freed_key.component_name} / {freed_key.action_name}")
    for shortcut_assignment in report.unregistered_assignments:
        print(f"skipped {shortcut_assignment.component_name} / {shortcut_assignment.action_name}: not registered (app not installed or never started)", file=sys.stderr)
    for shortcut_assignment in report.failed_assignments:
        print(f"could not set {shortcut_assignment.component_name} / {shortcut_assignment.action_name}", file=sys.stderr)


def apply_theme_choice(theme_choice: ThemeChoice, user_session: UserSession, share_directory: Path) -> bool:
    """Returns False when some shortcuts could not be set; the theme itself is applied either way."""
    look_and_feel_directory = share_directory / "plasma/look-and-feel" / theme_choice.look_and_feel_package_name
    shortcut_scheme_file = share_directory / "kcmkeys" / theme_choice.shortcut_scheme_file_name
    for required_path in (look_and_feel_directory, shortcut_scheme_file):
        if not required_path.exists():
            raise SelectorError(f"{required_path} is missing: install first with sudo odooos-theme-selector")

    # Read the scheme before changing anything, so a broken scheme leaves the session untouched.
    shortcut_assignments = read_shortcut_scheme(shortcut_scheme_file)
    apply_global_theme_with_layout(user_session, theme_choice.look_and_feel_package_name)
    report = KGlobalAccelClient(user_session).apply_shortcut_assignments(shortcut_assignments)
    print_shortcut_apply_report(shortcut_scheme_file, report)
    return not report.failed_assignments
