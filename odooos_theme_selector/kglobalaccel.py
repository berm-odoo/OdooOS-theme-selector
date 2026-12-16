"""Talk to Plasma's global shortcut service (kglobalaccel, inside KWin on Wayland) over D-Bus with busctl.

busctl ships with systemd, so no Python D-Bus binding has to be installed.
"""
import json
from dataclasses import dataclass, field

from .errors import SelectorError
from .shortcut_schemes import ShortcutAssignment
from .user_session import UserSession

KGLOBALACCEL_SERVICE = "org.kde.kglobalaccel"
KGLOBALACCEL_OBJECT_PATH = "/kglobalaccel"
KGLOBALACCEL_INTERFACE = "org.kde.KGlobalAccel"
KGLOBALACCEL_COMPONENT_INTERFACE = "org.kde.kglobalaccel.Component"

# kglobalaccel reads each QKeySequence as exactly 4 ints (one per chord) without checking the length:
# sending fewer makes KWin abort. Our shortcuts are single chords, padded with zeros.
QT_KEY_SEQUENCE_LENGTH = 4


class KGlobalAccelError(SelectorError):
    pass


@dataclass(frozen=True)
class FreedShortcutKey:
    component_name: str
    action_name: str
    key_sequence: str


@dataclass
class ShortcutApplyReport:
    applied_assignments: list[ShortcutAssignment] = field(default_factory=list)
    unregistered_assignments: list[ShortcutAssignment] = field(default_factory=list)
    failed_assignments: list[ShortcutAssignment] = field(default_factory=list)
    freed_keys: list[FreedShortcutKey] = field(default_factory=list)


class KGlobalAccelClient:
    def __init__(self, user_session: UserSession) -> None:
        self.user_session = user_session

    def call_method(self, object_path: str, interface: str, method: str, signature: str = "", arguments: list[object] | None = None) -> list:
        command = ["busctl", "--user", "--json=short", "call", KGLOBALACCEL_SERVICE, object_path, interface, method]
        if signature:
            command += [signature, *(str(argument) for argument in arguments or [])]
        busctl_call = self.user_session.run_command(command)
        if busctl_call.returncode != 0:
            raise KGlobalAccelError(f"{interface}.{method} failed: {busctl_call.stderr.strip()}")
        return json.loads(busctl_call.stdout)["data"] if busctl_call.stdout.strip() else []

    def find_registered_action_names(self, component_name: str) -> set[str]:
        """Actions of a component; empty when the component never registered (app not installed or never started)."""
        try:
            [component_object_path] = self.call_method(KGLOBALACCEL_OBJECT_PATH, KGLOBALACCEL_INTERFACE, "getComponent", "s", [component_name])
            [action_names] = self.call_method(component_object_path, KGLOBALACCEL_COMPONENT_INTERFACE, "shortcutNames")
        except KGlobalAccelError:
            return set()
        return set(action_names)

    @staticmethod
    def build_action_id_arguments(shortcut_assignment: ShortcutAssignment) -> list[object]:
        # An action id is [component, action, component friendly name, action friendly name]: names may stay empty.
        return [4, shortcut_assignment.component_name, shortcut_assignment.action_name, "", ""]

    def set_shortcut_key_codes(self, shortcut_assignment: ShortcutAssignment, qt_key_codes: list[int]) -> None:
        key_sequence_arguments: list[object] = [len(qt_key_codes)]
        for qt_key_code in qt_key_codes:
            key_sequence_arguments += [QT_KEY_SEQUENCE_LENGTH, qt_key_code, *[0] * (QT_KEY_SEQUENCE_LENGTH - 1)]
        self.call_method(
            KGLOBALACCEL_OBJECT_PATH,
            KGLOBALACCEL_INTERFACE,
            "setForeignShortcutKeys",
            "asa(ai)",
            [*self.build_action_id_arguments(shortcut_assignment), *key_sequence_arguments],
        )

    def find_actions_holding_key(self, qt_key_code: int) -> list[tuple[str, str, list[int]]]:
        """(component, action, all its keys) of every action that has this key."""
        [shortcut_descriptions] = self.call_method(KGLOBALACCEL_OBJECT_PATH, KGLOBALACCEL_INTERFACE, "getGlobalShortcutsByKey", "i", [qt_key_code])
        # Each description is (action, action friendly name, component, component friendly name, context, context friendly name, keys, default keys).
        return [(description[2], description[0], description[6]) for description in shortcut_descriptions]

    def free_keys_held_outside_the_scheme(self, shortcut_assignments: list[ShortcutAssignment]) -> list[FreedShortcutKey]:
        """The scheme's keys win, as when a key is reassigned in System Settings: take them from any other action."""
        scheme_action_ids = {(shortcut_assignment.component_name, shortcut_assignment.action_name) for shortcut_assignment in shortcut_assignments}
        freed_keys = []
        for shortcut_assignment in shortcut_assignments:
            for key_sequence, qt_key_code in zip(shortcut_assignment.key_sequences, shortcut_assignment.qt_key_codes):
                for component_name, action_name, holder_key_codes in self.find_actions_holding_key(qt_key_code):
                    if (component_name, action_name) in scheme_action_ids:
                        continue
                    key_holder = ShortcutAssignment(component_name, action_name, ())
                    self.set_shortcut_key_codes(key_holder, [holder_key_code for holder_key_code in holder_key_codes if holder_key_code != qt_key_code])
                    freed_keys.append(FreedShortcutKey(component_name, action_name, key_sequence))
        return freed_keys

    def read_shortcut_key_codes(self, shortcut_assignment: ShortcutAssignment) -> list[int]:
        [key_sequences] = self.call_method(KGLOBALACCEL_OBJECT_PATH, KGLOBALACCEL_INTERFACE, "shortcutKeys", "as", self.build_action_id_arguments(shortcut_assignment))
        return [chords[0] for [chords] in key_sequences]

    def apply_shortcut_assignments(self, shortcut_assignments: list[ShortcutAssignment]) -> ShortcutApplyReport:
        report = ShortcutApplyReport()
        registered_action_names_by_component: dict[str, set[str]] = {}
        for shortcut_assignment in shortcut_assignments:
            component_name = shortcut_assignment.component_name
            if component_name not in registered_action_names_by_component:
                registered_action_names_by_component[component_name] = self.find_registered_action_names(component_name)
            if shortcut_assignment.action_name in registered_action_names_by_component[component_name]:
                report.applied_assignments.append(shortcut_assignment)
            else:
                report.unregistered_assignments.append(shortcut_assignment)

        # kglobalaccel refuses a key another action still holds. Clearing every action first, then assigning,
        # lets keys move between actions of the scheme (Meta+Q from "close window" to "activities") in any order.
        for shortcut_assignment in report.applied_assignments:
            self.set_shortcut_key_codes(shortcut_assignment, [])
        report.freed_keys = self.free_keys_held_outside_the_scheme(report.applied_assignments)
        for shortcut_assignment in report.applied_assignments:
            self.set_shortcut_key_codes(shortcut_assignment, shortcut_assignment.qt_key_codes)

        for shortcut_assignment in report.applied_assignments:
            if self.read_shortcut_key_codes(shortcut_assignment) != shortcut_assignment.qt_key_codes:
                report.failed_assignments.append(shortcut_assignment)
        report.applied_assignments = [assignment for assignment in report.applied_assignments if assignment not in report.failed_assignments]
        return report
