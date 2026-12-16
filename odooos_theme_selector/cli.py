import argparse
import os
import pwd
import sys
from pathlib import Path

from . import __version__
from .applier import apply_theme_choice
from .errors import SelectorError
from .installer import install_everything
from .theme_choices import THEME_CHOICES
from .user_session import UserSession, find_users_logged_in_to_a_desktop

PROGRAM_NAME = "odooos-theme-selector"
SUBCOMMAND_NAMES = ("install", "apply", "list")


def parse_prefix_directory(prefix_argument: str) -> Path:
    # Path("") silently means the current directory: refuse it instead of installing there.
    if not prefix_argument.strip():
        raise argparse.ArgumentTypeError("needs a directory")
    return Path(prefix_argument).absolute()


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=PROGRAM_NAME, description="Install and apply the Odoo-OS global themes and keyboard shortcuts. Installing, or applying for another user, needs root: started as a normal user, it runs itself again through sudo.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subcommands = parser.add_subparsers(dest="subcommand", metavar="{install,apply,list}")

    install_parser = subcommands.add_parser("install", help="install themes, assets and shortcut schemes (the default)")
    install_parser.add_argument(
        "--prefix",
        type=parse_prefix_directory,
        default=Path("/usr"),
        metavar="DIR",
        help="install into DIR/share instead of /usr/share (the themes keep pointing at /usr/share)",
    )

    apply_parser = subcommands.add_parser("apply", help="apply a global theme, its layout and its shortcuts for a logged-in user")
    apply_parser.add_argument("choice", choices=list(THEME_CHOICES), help="theme to apply")
    apply_parser.add_argument("--user", dest="user_name", metavar="NAME", help="user to apply it for, needs root (default: yourself; from a root shell, the user logged in to the desktop)")

    subcommands.add_parser("list", help="list the theme choices")
    return parser


def parse_command_line_arguments(command_line_arguments: list[str]) -> argparse.Namespace:
    # Running without a subcommand installs, as the old install.sh did.
    first_argument = command_line_arguments[0] if command_line_arguments else None
    if first_argument not in (*SUBCOMMAND_NAMES, "-h", "--help", "--version"):
        command_line_arguments = ["install", *command_line_arguments]
    return build_argument_parser().parse_args(command_line_arguments)


def run_again_with_sudo(command_line_arguments: list[str]) -> None:
    """Replace this process with the same command under sudo, which asks for the password."""
    entry_script = Path(sys.argv[0]).resolve()
    print(f"{PROGRAM_NAME}: root is needed (to install packages, or to apply for another user): running it again with sudo", file=sys.stderr)
    try:
        os.execvp("sudo", ["sudo", "--", sys.executable, str(entry_script), *command_line_arguments])
    except FileNotFoundError:
        raise SelectorError("sudo not found: run it as root") from None


def find_current_process_user_name() -> str:
    return pwd.getpwuid(os.geteuid()).pw_name


def needs_root(arguments: argparse.Namespace) -> bool:
    """Installing writes to /usr/share and runs apt. Applying for yourself only touches your own session and settings."""
    if arguments.subcommand == "list":
        return False
    if arguments.subcommand == "apply":
        return arguments.user_name not in (None, find_current_process_user_name())
    return True


def find_user_to_apply_for(requested_user_name: str | None) -> str:
    if os.geteuid() != 0:
        return find_current_process_user_name()
    if requested_user_name:
        return requested_user_name
    sudo_user_name = os.environ.get("SUDO_USER")
    if sudo_user_name and sudo_user_name != "root":
        return sudo_user_name

    # Run from a root shell (su -, root SSH, sudo from root): apply for whoever is at the desktop.
    desktop_user_names = find_users_logged_in_to_a_desktop()
    if len(desktop_user_names) == 1:
        print(f"Applying for {desktop_user_names[0]}, the user logged in to the desktop")
        return desktop_user_names[0]
    if not desktop_user_names:
        raise SelectorError("nobody is logged in to the desktop: log in to Plasma first, or pass --user NAME")
    raise SelectorError(f"several users are logged in to the desktop ({', '.join(desktop_user_names)}): pass --user NAME")


def run_subcommand(arguments: argparse.Namespace) -> bool:
    if arguments.subcommand == "list":
        for theme_choice in THEME_CHOICES.values():
            print(f"{theme_choice.name:17} {theme_choice.describe()}")
        return True
    if arguments.subcommand == "install":
        install_everything(arguments.prefix)
        return True
    user_session = UserSession.find_running_session(find_user_to_apply_for(arguments.user_name))
    shortcut_report = apply_theme_choice(THEME_CHOICES[arguments.choice], user_session)
    return not shortcut_report.failed_assignments


def main(command_line_arguments: list[str] | None = None) -> int:
    command_line_arguments = sys.argv[1:] if command_line_arguments is None else command_line_arguments
    arguments = parse_command_line_arguments(command_line_arguments)
    try:
        if os.geteuid() != 0 and needs_root(arguments):
            run_again_with_sudo(command_line_arguments)
        succeeded = run_subcommand(arguments)
    except (SelectorError, OSError) as error:
        print(f"{PROGRAM_NAME}: {error}", file=sys.stderr)
        return 1
    return 0 if succeeded else 1
