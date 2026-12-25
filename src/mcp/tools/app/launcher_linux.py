"""Linux系统应用程序启动器.

提供Linux平台下的应用程序启动功能。
安全边界：
- 所有 subprocess 调用均使用列表形式，不使用 shell=True；
- 仅允许启动已验证的 ``.desktop`` 文件（经由 ``gio launch``）或白名单内的系统 GUI 应用，
  严禁直接 ``Popen([raw_name])`` 或 ``xdg-open`` 兜底执行任意路径。
"""

import os
import shutil
import subprocess

from src.logging import get_logger

logger = get_logger()

# 与 scanner_linux.py 对齐的内置系统应用白名单
_ALLOWED_LINUX_SYSTEM_APPS = frozenset(
    {
        "gedit",
        "firefox",
        "gnome-calculator",
        "nautilus",
        "gnome-terminal",
        "gnome-control-center",
    }
)


def launch_desktop_file(desktop_path: str) -> bool:
    """Let GIO interpret the entry's Exec argv/field codes, without a shell.

    The full file path also preserves identity outside standard desktop dirs.
    Wait only for the short-lived launcher; never wait for the GUI process.
    Missing GIO or rejected entries are failures, not raw-Exec fallbacks.
    """
    if (
        not isinstance(desktop_path, str)
        or not desktop_path.endswith(".desktop")
        or desktop_path.startswith("-")
        or "\x00" in desktop_path
        or ".." in desktop_path.split(os.sep)
    ):
        logger.warning("[LinuxLauncher] 拒绝无效的 .desktop 路径: %r", desktop_path)
        return False

    try:
        result = subprocess.run(
            ["gio", "launch", desktop_path],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as error:
        logger.warning("[LinuxLauncher] Desktop launch failed: %s", error)
        return False


def launch_system_app(cmd_name: str) -> bool:
    """启动白名单内的 Linux 系统 GUI 应用."""
    if not isinstance(cmd_name, str):
        return False
    target = cmd_name.strip()
    if target not in _ALLOWED_LINUX_SYSTEM_APPS:
        logger.warning("[LinuxLauncher] 拒绝未在白名单的系统应用: %r", cmd_name)
        return False

    resolved = shutil.which(target)
    if not resolved:
        logger.warning("[LinuxLauncher] 未找到系统应用可执行文件: %s", target)
        return False

    try:
        subprocess.Popen(
            [resolved],
            start_new_session=True,
        )
        logger.info("[LinuxLauncher] 系统应用启动成功: %s (%s)", target, resolved)
        return True
    except (OSError, subprocess.SubprocessError) as error:
        logger.warning("[LinuxLauncher] 系统应用启动失败: %s", error)
        return False


def launch_application(app_target: str) -> bool:
    """安全兼容入口：仅允许 .desktop 文件或白名单系统应用，禁止裸 Popen / xdg-open."""
    if not isinstance(app_target, str) or not app_target.strip():
        return False

    target = app_target.strip()
    if target.endswith(".desktop"):
        return launch_desktop_file(target)
    if target in _ALLOWED_LINUX_SYSTEM_APPS:
        return launch_system_app(target)

    logger.warning("[LinuxLauncher] 拒绝未受信任的启动目标: %r", target)
    return False
