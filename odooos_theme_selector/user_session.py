"""Run commands as a logged-in user, inside their Plasma session (their D-Bus session bus)."""
import json
import os
import pwd
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .errors import SelectorError

SYSTEM_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
# Default XDG_DATA_DIRS: where Plasma looks for system-wide themes and shortcut schemes, after the user's own data directory.
SYSTEM_DATA_DIRECTORIES = (Path("/usr/local/share"), Path("/usr/share"))
GRAPHICAL_SESSION_TYPES = {"wayland", "x11"}


def read_login_session_properties(session_id: str) -> dict[str, str]:
    show_session = subprocess.run(["loginctl", "show-session", session_id, "--property=Name", "--property=Type", "--property=State"], capture_output=True, text=True)
    return dict(line.split("=", 1) for line in show_session.stdout.splitlines() if "=" in line)


def find_users_logged_in_to_a_desktop() -> list[str]:
    """Users with a running graphical (Wayland or X11) session, root excluded: SSH and console logins do not count."""
    try:
        list_sessions = subprocess.run(["loginctl", "list-sessions", "--json=short"], capture_output=True, text=True)
    except FileNotFoundError:
        return []
    if list_sessions.returncode != 0 or not list_sessions.stdout.strip():
        return []
    desktop_user_names = []
    for login_session in json.loads(list_sessions.stdout):
        if login_session.get("uid") == 0 or login_session.get("class") != "user":
            continue
        session_properties = read_login_session_properties(str(login_session["session"]))
        is_running_desktop = session_properties.get("Type") in GRAPHICAL_SESSION_TYPES and session_properties.get("State") in ("active", "online")
        if is_running_desktop and session_properties.get("Name") not in desktop_user_names:
            desktop_user_names.append(session_properties["Name"])
    return desktop_user_names


def find_data_home_directory(user_id: int, home_directory: Path) -> Path:
    """The user's XDG_DATA_HOME. Only known for the user running us: for another user, the default ~/.local/share."""
    data_home_setting = os.environ.get("XDG_DATA_HOME", "")
    if user_id == os.geteuid() and Path(data_home_setting).is_absolute():
        return Path(data_home_setting)
    return home_directory / ".local/share"


@dataclass(frozen=True)
class UserSession:
    user_name: str
    user_id: int
    home_directory: Path
    runtime_directory: Path
    data_home_directory: Path

    @property
    def session_bus_socket(self) -> Path:
        return self.runtime_directory / "bus"

    @property
    def data_directories(self) -> list[Path]:
        """In Plasma's lookup order: a theme or scheme in the user's own data directory hides a system-wide one."""
        return [self.data_home_directory, *SYSTEM_DATA_DIRECTORIES]

    @classmethod
    def find_running_session(cls, user_name: str) -> "UserSession":
        try:
            user_entry = pwd.getpwnam(user_name)
        except KeyError:
            raise SelectorError(f"no such user: {user_name}") from None
        if user_entry.pw_uid == 0:
            raise SelectorError("themes are applied for a normal user, not root: pass --user NAME")
        home_directory = Path(user_entry.pw_dir)
        user_session = cls(user_name, user_entry.pw_uid, home_directory, Path(f"/run/user/{user_entry.pw_uid}"), find_data_home_directory(user_entry.pw_uid, home_directory))
        if not user_session.session_bus_socket.is_socket():
            raise SelectorError(f"{user_name} is not logged in (no session bus at {user_session.session_bus_socket}): log in to Plasma first")
        return user_session

    def build_environment(self) -> dict[str, str]:
        return {
            "HOME": str(self.home_directory),
            "USER": self.user_name,
            "LOGNAME": self.user_name,
            "PATH": SYSTEM_PATH,
            "XDG_RUNTIME_DIR": str(self.runtime_directory),
            # Passed on so Plasma tools find a per-user install where we found it.
            "XDG_DATA_HOME": str(self.data_home_directory),
            "DBUS_SESSION_BUS_ADDRESS": f"unix:path={self.session_bus_socket}",
            "XDG_CURRENT_DESKTOP": "KDE",
            "KDE_SESSION_VERSION": "6",
            # Qt command-line tools still open a display connection: there is none from sudo or SSH.
            "QT_QPA_PLATFORM": "offscreen",
        }

    @property
    def is_current_process_user(self) -> bool:
        return self.user_id == os.geteuid()

    def run_command(self, command: list[str]) -> subprocess.CompletedProcess[str]:
        """Runs as the user, with the same clean environment whether we are that user already or root."""
        if self.is_current_process_user:
            return subprocess.run(command, env=self.build_environment(), capture_output=True, text=True)
        environment_assignments = [f"{name}={value}" for name, value in self.build_environment().items()]
        return subprocess.run(["runuser", "-u", self.user_name, "--", "env", "-i", *environment_assignments, *command], capture_output=True, text=True)
