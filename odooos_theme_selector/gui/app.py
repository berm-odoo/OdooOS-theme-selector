"""Start the Qt window: needs PyQt6 (python3-pyqt6, python3-pyqt6.qtquick) and Kirigami (qml6-module-org-kde-kirigami)."""
import os
import pwd
import sys
from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtWidgets import QApplication, QMessageBox

from ..errors import SelectorError
from ..user_session import UserSession
from .backend import ThemeSelectorBackend

MAIN_QML_FILE = Path(__file__).resolve().parent / "qml/Main.qml"


def find_own_session() -> UserSession:
    if os.geteuid() == 0:
        raise SelectorError("run it as yourself, not as root: it applies the theme to your own session")
    return UserSession.find_running_session(pwd.getpwuid(os.geteuid()).pw_name)


def main() -> int:
    # QApplication, not QGuiApplication: Plasma's Qt Quick style draws controls through the widget style.
    application = QApplication(sys.argv)
    application.setApplicationName("odooos-theme-selector")
    application.setOrganizationDomain("odoo.com")
    application.setApplicationDisplayName("Odoo-OS Desktop")
    application.setWindowIcon(QIcon.fromTheme("preferences-desktop-theme-global"))
    # The Wayland app id: lets the task manager match the window to its menu entry (name and icon).
    application.setDesktopFileName("odooos-theme-selector")
    try:
        backend = ThemeSelectorBackend(find_own_session())
    except SelectorError as error:
        QMessageBox.critical(None, "Odoo-OS Desktop", str(error))
        return 1

    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", backend)
    engine.load(QUrl.fromLocalFile(str(MAIN_QML_FILE)))
    if not engine.rootObjects():
        print(f"odooos-theme-selector-gui: could not load {MAIN_QML_FILE}", file=sys.stderr)
        return 1
    return application.exec()
