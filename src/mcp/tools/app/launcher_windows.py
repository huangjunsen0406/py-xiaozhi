"""Windows系统应用程序启动器.

提供Windows平台下的应用程序启动功能。
安全边界：
- 严禁通过 ``powershell -Command`` 或任何脚本解释器拼接/执行应用名；
- 仅支持启动已验证的本地 ``.exe``、``.lnk`` 快捷方式、UWP ``shell:AppsFolder\\`` 路径
  或内置白名单中的系统应用。
"""

import os
import re
import shutil
import subprocess

from src.logging import get_logger

logger = get_logger()

# Windows 进程创建标志（仅在 Windows 上可用）
_DETACHED_PROCESS = 0x00000008

# 与 scanner_windows.py 对齐的内置系统应用白名单
_ALLOWED_WINDOWS_SYSTEM_APPS = frozenset(
    {
        "calc",
        "notepad",
        "mspaint",
        "explorer",
        "taskmgr",
        "control",
        "ms-settings:",
    }
)

# UWP shell:AppsFolder\<PackageFamilyName>!<AppId> 允许的字符集
_UWP_PATH_RE = re.compile(r"^shell:AppsFolder\\[A-Za-z0-9._\-!]+$")


def launch_uwp_app_by_path(uwp_path: str) -> bool:
    """通过已校验的 UWP AppsFolder 路径启动应用程序."""
    try:
        if not isinstance(uwp_path, str) or not _UWP_PATH_RE.fullmatch(uwp_path):
            logger.warning(f"[WindowsLauncher] 拒绝无效的 UWP 路径: {uwp_path!r}")
            return False

        subprocess.Popen(
            ["explorer.exe", uwp_path],
            creationflags=_DETACHED_PROCESS,
        )
        logger.info(f"[WindowsLauncher] UWP应用启动成功: {uwp_path}")
        return True
    except Exception as e:
        logger.error(f"[WindowsLauncher] UWP应用启动失败: {e}", exc_info=True)
        return False


def launch_shortcut(shortcut_path: str) -> bool:
    """启动已存在的 .lnk 快捷方式文件."""
    try:
        if (
            not isinstance(shortcut_path, str)
            or "\x00" in shortcut_path
            or not shortcut_path.lower().endswith(".lnk")
            or not os.path.isfile(shortcut_path)
        ):
            logger.warning(f"[WindowsLauncher] 拒绝无效快捷方式: {shortcut_path!r}")
            return False

        os.startfile(shortcut_path)
        logger.info(f"[WindowsLauncher] 快捷方式启动成功: {shortcut_path}")
        return True
    except Exception as e:
        logger.error(f"[WindowsLauncher] 快捷方式启动失败: {e}", exc_info=True)
        return False


def launch_executable(exe_path: str) -> bool:
    """直接启动已存在的本地 .exe 可执行文件（不经由 PowerShell / shell）."""
    try:
        if (
            not isinstance(exe_path, str)
            or "\x00" in exe_path
            or not exe_path.lower().endswith(".exe")
            or not os.path.isfile(exe_path)
        ):
            logger.warning(f"[WindowsLauncher] 拒绝无效可执行文件: {exe_path!r}")
            return False

        subprocess.Popen(
            [exe_path],
            creationflags=_DETACHED_PROCESS,
        )
        logger.info(f"[WindowsLauncher] 可执行文件启动成功: {exe_path}")
        return True
    except Exception as e:
        logger.error(f"[WindowsLauncher] 可执行文件启动失败: {e}", exc_info=True)
        return False


def launch_system_app(system_target: str) -> bool:
    """启动白名单内的 Windows 系统内置应用."""
    try:
        if not isinstance(system_target, str):
            return False
        target = system_target.strip().lower()
        if target not in _ALLOWED_WINDOWS_SYSTEM_APPS:
            logger.warning(f"[WindowsLauncher] 拒绝未在白名单的系统应用: {system_target!r}")
            return False

        if target == "ms-settings:":
            os.startfile("ms-settings:")
            logger.info("[WindowsLauncher] 已打开系统设置")
            return True

        resolved = shutil.which(f"{target}.exe") or shutil.which(target)
        if not resolved:
            logger.warning(f"[WindowsLauncher] 未找到系统应用可执行文件: {target}")
            return False

        subprocess.Popen(
            [resolved],
            creationflags=_DETACHED_PROCESS,
        )
        logger.info(f"[WindowsLauncher] 系统应用启动成功: {target} ({resolved})")
        return True
    except Exception as e:
        logger.error(f"[WindowsLauncher] 系统应用启动失败: {e}", exc_info=True)
        return False


def launch_application(app_target: str) -> bool:
    """安全兼容入口：仅分发到已校验的目标类型，不执行任意字符串或 PowerShell 命令."""
    if not isinstance(app_target, str) or not app_target.strip():
        return False

    target = app_target.strip()
    if target.startswith("shell:AppsFolder\\"):
        return launch_uwp_app_by_path(target)
    if target.lower().endswith(".lnk"):
        return launch_shortcut(target)
    if target.lower().endswith(".exe"):
        return launch_executable(target)
    if target.lower() in _ALLOWED_WINDOWS_SYSTEM_APPS:
        return launch_system_app(target)

    logger.warning(f"[WindowsLauncher] 拒绝未受信任的启动目标: {target!r}")
    return False
