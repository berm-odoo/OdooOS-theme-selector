import argparse
import os
import sys
from pathlib import Path

from .applier import apply_theme_choice
from .errors import SelectorError
from .installer import install_everything
from .theme_choices import THEME_CHOICES
from .user_session import UserSession

PROGRAM_NAME = "odooos-theme-selector"
SUBCOMMAND_NAMES = ("install", "apply", "list")
SYSTEM_SHARE_DIRECTORY = Path("/usr/share")


def parse_prefix_directory(prefix_argument: str) -> Path:
    # Path("") silently means the current directory: refuse it instead of installing there.
    if not prefix_argument.strip():
        raise argparse.ArgumentTypeError("needs a directory")
    return Path(prefix_argument).absolute()


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=PROGRAM_NAME, description="Install and apply the Odoo-OS global themes and keyboard shortcuts. Must run as root.")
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
    apply_parser.add_argument("--user", dest="user_name", metavar="NAME", help="user to apply it for (default: the user who ran sudo)")

    subcommands.add_parser("list", help="list the theme choices")
    return parser


def parse_command_line_arguments(command_line_arguments: list[str]) -> argparse.Namespace:
    # Running without a subcommand installs, as the old install.sh did.
    first_argument = command_line_arguments[0] if command_line_arguments else None
    if first_argument not in (*SUBCOMMAND_NAMES, "-h", "--help"):
        command_line_arguments = ["install", *command_line_arguments]
    return build_argument_parser().parse_args(command_line_arguments)


def ensure_running_as_root() -> None:
    if os.geteuid() != 0:
        raise SelectorError(f"must be run as root (it installs packages with apt and applies themes for other users): sudo {PROGRAM_NAME}")


def find_user_to_apply_for(requested_user_name: str | None) -> str:
    user_name = requested_user_name or os.environ.get("SUDO_USER")
    if not user_name:
        raise SelectorError("cannot tell which user to apply the theme for: run it with sudo from that user's session, or pass --user NAME")
    return user_name


def run_subcommand(arguments: argparse.Namespace) -> bool:
    if arguments.subcommand == "list":
        for theme_choice in THEME_CHOICES.values():
            print(f"{theme_choice.name:15} global theme {theme_choice.look_and_feel_package_name}, shortcuts {theme_choice.shortcut_scheme_file_name}")
        return True
    ensure_running_as_root()
    if arguments.subcommand == "install":
        install_everything(arguments.prefix)
        return True
    user_session = UserSession.find_running_session(find_user_to_apply_for(arguments.user_name))
    return apply_theme_choice(THEME_CHOICES[arguments.choice], user_session, SYSTEM_SHARE_DIRECTORY)


def main(command_line_arguments: list[str] | None = None) -> int:
    arguments = parse_command_line_arguments(sys.argv[1:] if command_line_arguments is None else command_line_arguments)
    try:
        succeeded = run_subcommand(arguments)
    except (SelectorError, OSError) as error:
        print(f"{PROGRAM_NAME}: {error}", file=sys.stderr)
        return 1
    return 0 if succeeded else 1
