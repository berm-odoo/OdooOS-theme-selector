"""Read Plasma shortcut schemes (.kksrc) and turn their key names into the Qt key codes kglobalaccel expects."""
import configparser
from dataclasses import dataclass
from pathlib import Path

from .errors import SelectorError

GLOBAL_SHORTCUTS_SECTION_SUFFIX = "][Global Shortcuts"
KEY_SEQUENCE_SEPARATOR = "; "

QT_MODIFIER_CODES = {"Meta": 0x10000000, "Ctrl": 0x04000000, "Alt": 0x08000000, "Shift": 0x02000000}
QT_KEY_CODES = {
    "Esc": 0x01000000, "Tab": 0x01000001, "Backspace": 0x01000003, "Return": 0x01000004,
    "Enter": 0x01000005, "Ins": 0x01000006, "Del": 0x01000007, "Print": 0x01000009,
    "Home": 0x01000010, "End": 0x01000011, "Left": 0x01000012, "Up": 0x01000013,
    "Right": 0x01000014, "Down": 0x01000015, "PgUp": 0x01000016, "PgDown": 0x01000017,
    "Meta": 0x01000022, "Space": 0x20, "Search": 0x01000092, "Screensaver": 0x010000BA,
    **{f"F{function_key_number}": 0x01000030 + function_key_number - 1 for function_key_number in range(1, 13)},
}


@dataclass(frozen=True)
class ShortcutAssignment:
    component_name: str
    action_name: str
    key_sequences: tuple[str, ...]

    @property
    def qt_key_codes(self) -> list[int]:
        return [convert_key_sequence_to_qt_key_code(key_sequence) for key_sequence in self.key_sequences]


def convert_key_sequence_to_qt_key_code(key_sequence: str) -> int:
    """'Meta+Shift+S' -> Qt key code with its modifier bits; 'Meta' alone is the Meta key itself."""
    *modifier_names, key_name = key_sequence.split("+")
    qt_key_code = 0
    for modifier_name in modifier_names:
        if modifier_name not in QT_MODIFIER_CODES:
            raise SelectorError(f"unknown modifier {modifier_name!r} in shortcut {key_sequence!r}")
        qt_key_code |= QT_MODIFIER_CODES[modifier_name]
    if key_name in QT_KEY_CODES:
        return qt_key_code | QT_KEY_CODES[key_name]
    if len(key_name) == 1 and key_name.isascii():
        return qt_key_code | ord(key_name.upper())
    raise SelectorError(f"unknown key {key_name!r} in shortcut {key_sequence!r}")


def read_shortcut_scheme(scheme_file: Path) -> list[ShortcutAssignment]:
    scheme = configparser.RawConfigParser(delimiters=("=",), comment_prefixes=("#",), interpolation=None, strict=False)
    scheme.optionxform = str  # action names are case-sensitive
    try:
        with scheme_file.open(encoding="utf-8") as scheme_stream:
            scheme.read_file(scheme_stream)
    except (OSError, configparser.Error) as error:
        raise SelectorError(f"cannot read shortcut scheme {scheme_file}: {error}") from error

    shortcut_assignments = []
    for section_name in scheme.sections():
        if not section_name.endswith(GLOBAL_SHORTCUTS_SECTION_SUFFIX):
            continue
        component_name = section_name.removesuffix(GLOBAL_SHORTCUTS_SECTION_SUFFIX)
        for action_name, key_sequences_text in scheme.items(section_name):
            key_sequences = tuple(key_sequence.strip() for key_sequence in key_sequences_text.split(KEY_SEQUENCE_SEPARATOR) if key_sequence.strip())
            shortcut_assignments.append(ShortcutAssignment(component_name, action_name, key_sequences))
    for shortcut_assignment in shortcut_assignments:
        shortcut_assignment.qt_key_codes  # fail on an unknown key name before anything is changed
    return shortcut_assignments
