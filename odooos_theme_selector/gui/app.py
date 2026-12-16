"""Start the Qt window: needs PyQt6 (python3-pyqt6, python3-pyqt6.qtquick) and Kirigami (qml6-module-org-kde-kirigami)."""
import argparse
import os
import pwd
import sys
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtWidgets import QApplication, QMessageBox

from .. import __version__
from ..errors import SelectorError
from ..user_session import UserSession
from .backend import ThemeSelectorBackend

MAIN_QML_FILE = Path(__file__).resolve().parent / "qml/Main.qml"
# Checked by the first-login service (systemd/odooos-theme-selector-first-login.service as %S/...): keep both in sync.
FIRST_LOGIN_MARKER_RELATIVE_PATH = Path("odooos-theme-selector/first-login-done")


def find_own_session() -> UserSession:
    if os.geteuid() == 0:
        raise SelectorError("run it as yourself, not as root: it applies the theme to your own session")
    return UserSession.find_running_session(pwd.getpwuid(os.geteuid()).pw_name)


def find_first_login_marker() -> Path:
    state_home_setting = os.environ.get("XDG_STATE_HOME", "")
    state_home_directory = Path(state_home_setting) if Path(state_home_setting).is_absolute() else Path.home() / ".local/state"
    return state_home_directory / FIRST_LOGIN_MARKER_RELATIVE_PATH


def write_first_login_marker() -> None:
    first_login_marker = find_first_login_marker()
    try:
        first_login_marker.parent.mkdir(parents=True, exist_ok=True)
        first_login_marker.touch()
    except OSError as error:
        print(f"odooos-theme-selector-gui: could not write {first_login_marker}, the window will open again at next login: {error}", file=sys.stderr)


def parse_command_line_arguments() -> tuple[argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(prog="odooos-theme-selector-gui", description="Pick and apply an Odoo-OS layout and appearance in a window.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--first-login", action="store_true", help="welcome the user, and once the window is closed, mark the first login as done so the first-login service does not open it again")
    # Qt's own options (-platform, -style...) are left for QApplication.
    return parser.parse_known_args()


def main() -> int:
    arguments, qt_arguments = parse_command_line_arguments()
    # QApplication, not QGuiApplication: Plasma's Qt Quick style draws controls through the widget style.
    application = QApplication([sys.argv[0], *qt_arguments])
    application.setApplicationName("odooos-theme-selector")
    application.setApplicationVersion(__version__)
    application.setOrganizationDomain("odoo.com")
    application.setApplicationDisplayName("Odoo-OS Desktop")
    application.setWindowIcon(QIcon.fromTheme("preferences-desktop-theme-global"))
    # The Wayland app id: lets the task manager match the window to its menu entry (name and icon).
    application.setDesktopFileName("odooos-theme-selector")
    try:
        backend = ThemeSelectorBackend(find_own_session(), arguments.first_login)
    except SelectorError as error:
        QMessageBox.critical(None, "Odoo-OS Desktop", str(error))
        return 1

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", backend)
    engine.load(QUrl.fromLocalFile(str(MAIN_QML_FILE)))
    if not engine.rootObjects():
        print(f"odooos-theme-selector-gui: could not load {MAIN_QML_FILE}", file=sys.stderr)
        return 1
    exit_code = application.exec()
    # Reached when the user closes the window, not when the session ends under it: then it opens again next time.
    if arguments.first_login:
        write_first_login_marker()
    return exit_code
