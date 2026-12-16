"""Run commands as a logged-in user, inside their Plasma session (their D-Bus session bus)."""
import pwd
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .errors import SelectorError

SYSTEM_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"


@dataclass(frozen=True)
class UserSession:
    user_name: str
    user_id: int
    home_directory: Path
    runtime_directory: Path

    @property
    def session_bus_socket(self) -> Path:
        return self.runtime_directory / "bus"

    @classmethod
    def find_running_session(cls, user_name: str) -> "UserSession":
        try:
            user_entry = pwd.getpwnam(user_name)
        except KeyError:
            raise SelectorError(f"no such user: {user_name}") from None
        if user_entry.pw_uid == 0:
            raise SelectorError("themes are applied for a normal user, not root: run sudo from that user's session, or pass --user NAME")
        user_session = cls(user_name, user_entry.pw_uid, Path(user_entry.pw_dir), Path(f"/run/user/{user_entry.pw_uid}"))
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
            "DBUS_SESSION_BUS_ADDRESS": f"unix:path={self.session_bus_socket}",
            "XDG_CURRENT_DESKTOP": "KDE",
            "KDE_SESSION_VERSION": "6",
            # Qt command-line tools still open a display connection: there is none from sudo or SSH.
            "QT_QPA_PLATFORM": "offscreen",
        }

    def run_command(self, command: list[str]) -> subprocess.CompletedProcess[str]:
        environment_assignments = [f"{name}={value}" for name, value in self.build_environment().items()]
        return subprocess.run(["runuser", "-u", self.user_name, "--", "env", "-i", *environment_assignments, *command], capture_output=True, text=True)
