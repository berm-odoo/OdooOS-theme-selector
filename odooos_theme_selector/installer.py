"""Copy the themes, their assets, the shortcut schemes and the selector itself into a prefix (/usr by default)."""
import os
import shutil
import subprocess
from pathlib import Path

from .errors import SelectorError

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent

# Packages the themes and the window depend on but the repository does not ship.
#   papirus-icon-theme: Papirus-Light / Papirus-Dark icons of the macOS / Gnome themes
#   python3-pyqt6, python3-pyqt6.qtquick, qml6-module-org-kde-kirigami: odooos-theme-selector-gui (already on Kubuntu)
REQUIRED_APT_PACKAGES = ["papirus-icon-theme", "python3-pyqt6", "python3-pyqt6.qtquick", "qml6-module-org-kde-kirigami"]

# The selector is installed as PREFIX/lib/odooos-theme-selector/, with its commands linked into PREFIX/bin.
PROGRAM_DIRECTORY_NAME = "odooos-theme-selector"
COMMAND_NAMES = ("odooos-theme-selector", "odooos-theme-selector-gui")
DESKTOP_FILE_NAME = "odooos-theme-selector.desktop"
# Installed, never enabled here: an administrator turns it on with systemctl --global enable.
FIRST_LOGIN_SERVICE_FILE_NAME = "odooos-theme-selector-first-login.service"
# Ubuntu's default user preset is "enable": this one keeps the service off when presets are applied.
FIRST_LOGIN_PRESET_FILE_NAME = "90-odooos-theme-selector.preset"

DIRECTORY_MODE = 0o755
FILE_MODE = 0o644
EXECUTABLE_MODE = 0o755


def ensure_running_from_the_repository() -> None:
    # The installed copy has no themes to copy, and installing from it would delete it while copying it.
    if not (REPOSITORY_ROOT / "look-and-feel").is_dir():
        raise SelectorError(f"{REPOSITORY_ROOT} is not the Odoo-OS repository: run install from a checkout of it")


def ensure_running_on_a_debian_based_system() -> None:
    if shutil.which("apt-get") is None or shutil.which("dpkg-query") is None:
        raise SelectorError("apt-get / dpkg-query not found: Odoo-OS is installed on Ubuntu")


def is_apt_package_installed(package_name: str) -> bool:
    query = subprocess.run(["dpkg-query", "--show", "--showformat=${Status}", package_name], capture_output=True, text=True)
    return query.returncode == 0 and "ok installed" in query.stdout


def install_missing_apt_packages(package_names: list[str]) -> None:
    missing_package_names = [package_name for package_name in package_names if not is_apt_package_installed(package_name)]
    if not missing_package_names:
        return
    print(f"Installing packages: {' '.join(missing_package_names)}")
    apt_environment = {**os.environ, "DEBIAN_FRONTEND": "noninteractive"}
    apt_install = subprocess.run(
        ["apt-get", "install", "--yes", "--quiet", *missing_package_names],
        env=apt_environment,
        capture_output=True,
        text=True,
    )
    if apt_install.returncode != 0:
        apt_error_output = (apt_install.stderr or apt_install.stdout).strip()
        raise SelectorError(f"could not install {' '.join(missing_package_names)} (run apt-get update, then retry)\n{apt_error_output}")


def make_world_readable(path: Path) -> None:
    """Same as chmod -R u=rwX,go=rX: directories 755, files 644, executables keep 755."""
    paths_to_fix = [path, *path.rglob("*")] if path.is_dir() else [path]
    for current_path in paths_to_fix:
        if current_path.is_symlink():
            continue
        is_executable = current_path.is_dir() or current_path.stat().st_mode & 0o111
        current_path.chmod(DIRECTORY_MODE if is_executable else FILE_MODE)


def replace_directory_with_copy(source_directory: Path, destination_directory: Path) -> None:
    if destination_directory.is_symlink() or destination_directory.is_file():
        destination_directory.unlink()
    elif destination_directory.exists():
        shutil.rmtree(destination_directory)
    destination_directory.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_directory, destination_directory, symlinks=True)
    make_world_readable(destination_directory)


def copy_file(source_file: Path, destination_file: Path, mode: int = FILE_MODE) -> None:
    destination_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_file, destination_file)
    destination_file.chmod(mode)


def install_theme_assets(share_directory: Path) -> None:
    # The themes hard-code these /usr/share paths: keep both in sync.
    replace_directory_with_copy(REPOSITORY_ROOT / "assets/backgrounds/odoo", share_directory / "backgrounds/odoo")
    replace_directory_with_copy(REPOSITORY_ROOT / "assets/wallpapers/Odoo", share_directory / "wallpapers/Odoo")
    copy_file(REPOSITORY_ROOT / "assets/pixmaps/taskbar-menu-icon.png", share_directory / "pixmaps/taskbar-menu-icon.png")


def install_global_themes(share_directory: Path) -> None:
    for theme_metadata_file in sorted(REPOSITORY_ROOT.glob("look-and-feel/*/odoo-*/metadata.json")):
        theme_directory = theme_metadata_file.parent
        replace_directory_with_copy(theme_directory, share_directory / "plasma/look-and-feel" / theme_directory.name)
        print(f"Installed global theme: {theme_directory.name}")


def install_keyboard_shortcut_schemes(share_directory: Path) -> None:
    # Plasma lists every scheme in this directory under System Settings > Shortcuts > Load Scheme.
    shortcut_schemes_directory = share_directory / "kcmkeys"
    shortcut_scheme_files = sorted((REPOSITORY_ROOT / "shortcuts").glob("odoo-*.kksrc"))
    for shortcut_scheme_file in shortcut_scheme_files:
        copy_file(shortcut_scheme_file, shortcut_schemes_directory / shortcut_scheme_file.name)
    installed_scheme_names = " ".join(shortcut_scheme_file.stem for shortcut_scheme_file in shortcut_scheme_files)
    print(f"Installed shortcut schemes: {installed_scheme_names}")


def install_program(prefix_directory: Path) -> None:
    """The Python package and both commands, linked into PREFIX/bin, the window's menu entry and its first-login service."""
    program_directory = prefix_directory / "lib" / PROGRAM_DIRECTORY_NAME
    if program_directory.exists():
        shutil.rmtree(program_directory)
    shutil.copytree(REPOSITORY_ROOT / "odooos_theme_selector", program_directory / "odooos_theme_selector", ignore=shutil.ignore_patterns("__pycache__"))
    bin_directory = prefix_directory / "bin"
    bin_directory.mkdir(parents=True, exist_ok=True)
    for command_name in COMMAND_NAMES:
        copy_file(REPOSITORY_ROOT / command_name, program_directory / command_name, mode=EXECUTABLE_MODE)
        command_link = bin_directory / command_name
        if command_link.exists() or command_link.is_symlink():
            command_link.unlink()
        # Relative, so a staging prefix (--prefix) holds the same links a package would.
        command_link.symlink_to(Path("../lib") / PROGRAM_DIRECTORY_NAME / command_name)
    make_world_readable(program_directory)
    copy_file(REPOSITORY_ROOT / "applications" / DESKTOP_FILE_NAME, prefix_directory / "share/applications" / DESKTOP_FILE_NAME)
    print(f"Installed {' and '.join(COMMAND_NAMES)} into {bin_directory}")
    copy_file(REPOSITORY_ROOT / "systemd" / FIRST_LOGIN_SERVICE_FILE_NAME, prefix_directory / "lib/systemd/user" / FIRST_LOGIN_SERVICE_FILE_NAME)
    copy_file(REPOSITORY_ROOT / "systemd" / FIRST_LOGIN_PRESET_FILE_NAME, prefix_directory / "lib/systemd/user-preset" / FIRST_LOGIN_PRESET_FILE_NAME)
    print(f"Installed the first-login service, not enabled: sudo systemctl --global enable {FIRST_LOGIN_SERVICE_FILE_NAME} opens the window at each user's first login")


def remove_files_installed_by_older_versions(prefix_directory: Path) -> None:
    # Older versions shipped their own shortcut sets and import tool, replaced by the Plasma schemes above.
    obsolete_paths = [prefix_directory / "share/odoo-os/shortcuts", prefix_directory / "bin/odoo-os-shortcuts"]
    for obsolete_path in obsolete_paths:
        if obsolete_path.is_dir() and not obsolete_path.is_symlink():
            shutil.rmtree(obsolete_path)
        elif obsolete_path.exists() or obsolete_path.is_symlink():
            obsolete_path.unlink()
    odoo_os_share_directory = prefix_directory / "share/odoo-os"
    if odoo_os_share_directory.is_dir() and not any(odoo_os_share_directory.iterdir()):
        odoo_os_share_directory.rmdir()


def install_everything(prefix_directory: Path) -> None:
    share_directory = prefix_directory / "share"
    ensure_running_from_the_repository()
    ensure_running_on_a_debian_based_system()
    install_missing_apt_packages(REQUIRED_APT_PACKAGES)
    install_theme_assets(share_directory)
    install_global_themes(share_directory)
    install_keyboard_shortcut_schemes(share_directory)
    install_program(prefix_directory)
    remove_files_installed_by_older_versions(prefix_directory)
    print(f"Installed into {prefix_directory}")
