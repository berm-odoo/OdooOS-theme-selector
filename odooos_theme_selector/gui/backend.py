"""The QML window's view of the selector: the choices, their previews, and applying one without freezing the window."""
import threading
from dataclasses import dataclass

from PyQt6.QtCore import QObject, QUrl, pyqtProperty, pyqtSignal, pyqtSlot

from ..applier import apply_theme_choice, find_current_theme_choice, find_global_theme_preview
from ..errors import SelectorError
from ..kglobalaccel import ShortcutApplyReport
from ..theme_choices import THEME_CHOICES, Appearance
from ..user_session import UserSession


@dataclass(frozen=True)
class LayoutDescription:
    name: str
    title: str
    description: str


LAYOUT_DESCRIPTIONS = [
    LayoutDescription(
        "windows",
        "Windows",
        "A taskbar at the bottom with the application menu, your apps, the system tray and the clock. Windows keyboard shortcuts.",
    ),
    LayoutDescription(
        "gnome",
        "macOS / Gnome",
        "A top bar with the application launcher, the active window's menu and the clock, and a dock for your apps at the bottom. Gnome keyboard shortcuts: the Meta key opens the overview.",
    ),
]

APPEARANCE_DESCRIPTIONS = [
    {"name": Appearance.LIGHT.value, "title": "Light", "description": "Light colours all day", "iconName": "weather-clear"},
    {"name": Appearance.DARK.value, "title": "Dark", "description": "Dark colours all day", "iconName": "weather-clear-night"},
    {"name": Appearance.AUTOSYNC.value, "title": "Automatic", "description": "Light by day, dark by night", "iconName": "chronometer"},
]


def describe_unset_shortcuts(report: ShortcutApplyReport) -> str:
    unset_action_names = [f"{assignment.component_name} / {assignment.action_name}" for assignment in (*report.unregistered_assignments, *report.failed_assignments)]
    return "Not set (app not installed or not running): " + ", ".join(unset_action_names) if unset_action_names else ""


class ThemeSelectorBackend(QObject):
    busyChanged = pyqtSignal()
    # succeeded, one-line message, details (may be empty)
    applyFinished = pyqtSignal(bool, str, str)
    # Emitted from the worker thread: Qt queues it to the window's thread.
    applyOutcomeReady = pyqtSignal(bool, str, str)

    def __init__(self, user_session: UserSession, is_first_login: bool = False) -> None:
        super().__init__()
        self.user_session = user_session
        self.is_first_login = is_first_login
        self.is_busy = False
        self.applyOutcomeReady.connect(self.finish_apply)
        current_theme_choice = find_current_theme_choice(user_session)
        self.initial_layout_name = current_theme_choice.layout_name if current_theme_choice else ""
        self.initial_appearance_name = current_theme_choice.appearance.value if current_theme_choice else ""
        self.layout_entries = [self.build_layout_entry(layout_description) for layout_description in LAYOUT_DESCRIPTIONS]

    def build_layout_entry(self, layout_description: LayoutDescription) -> dict[str, str]:
        layout_entry = {"name": layout_description.name, "title": layout_description.title, "description": layout_description.description}
        for appearance in (Appearance.LIGHT, Appearance.DARK):
            preview_file = find_global_theme_preview(self.user_session, f"odoo-{layout_description.name}-{appearance.value}")
            layout_entry[f"{appearance.value}Preview"] = QUrl.fromLocalFile(str(preview_file)).toString() if preview_file else ""
        return layout_entry

    @pyqtProperty("QVariantList", constant=True)
    def layouts(self) -> list[dict[str, str]]:
        return self.layout_entries

    @pyqtProperty("QVariantList", constant=True)
    def appearances(self) -> list[dict[str, str]]:
        return APPEARANCE_DESCRIPTIONS

    @pyqtProperty(str, constant=True)
    def initialLayout(self) -> str:
        return self.initial_layout_name

    @pyqtProperty(str, constant=True)
    def initialAppearance(self) -> str:
        return self.initial_appearance_name

    @pyqtProperty(bool, constant=True)
    def firstLogin(self) -> bool:
        return self.is_first_login

    @pyqtProperty(bool, notify=busyChanged)
    def busy(self) -> bool:
        return self.is_busy

    def set_busy(self, is_busy: bool) -> None:
        self.is_busy = is_busy
        self.busyChanged.emit()

    @pyqtSlot(str, str)
    def apply(self, layout_name: str, appearance_name: str) -> None:
        theme_choice = THEME_CHOICES.get(f"{layout_name}-{appearance_name}")
        if self.is_busy or theme_choice is None:
            return
        self.set_busy(True)
        # Applying takes a second or more (the layout reset waits for plasmashell): keep the window responsive.
        threading.Thread(target=self.run_apply, args=(theme_choice,), daemon=True).start()

    def run_apply(self, theme_choice) -> None:
        layout_title = next(layout_description.title for layout_description in LAYOUT_DESCRIPTIONS if layout_description.name == theme_choice.layout_name)
        appearance_title = next(appearance["title"] for appearance in APPEARANCE_DESCRIPTIONS if appearance["name"] == theme_choice.appearance.value)
        try:
            report = apply_theme_choice(theme_choice, self.user_session)
        except SelectorError as error:
            self.applyOutcomeReady.emit(False, f"Could not apply the {layout_title} layout.", str(error))
            return
        except Exception as error:  # noqa: BLE001 - shown in the window rather than lost in a thread
            self.applyOutcomeReady.emit(False, f"Could not apply the {layout_title} layout.", f"{type(error).__name__}: {error}")
            return
        shortcut_count = len(report.applied_assignments)
        self.applyOutcomeReady.emit(True, f"{layout_title} layout, {appearance_title.lower()} appearance and {shortcut_count} keyboard shortcuts applied.", describe_unset_shortcuts(report))

    @pyqtSlot(bool, str, str)
    def finish_apply(self, succeeded: bool, message: str, details: str) -> None:
        self.set_busy(False)
        self.applyFinished.emit(succeeded, message, details)
