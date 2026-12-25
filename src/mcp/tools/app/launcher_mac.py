"""macOS launch helpers; observe open's result without waiting for the GUI.

安全边界：
- 严禁直接 ``subprocess.Popen([raw_name])`` 执行任意脚本或二进制路径；
- 仅允许通过 ``open`` 启动已验证的 ``.app`` 包路径或安全的应用名（无路径分隔符、无选项注入）。
"""

import os
import subprocess

from src.logging import get_logger

logger = get_logger()


def _open(arguments: list[str]) -> bool:
    try:
        result = subprocess.run(
            ["open", *arguments],
            capture_output=True,
            text=True,
            timeout=5,
            start_new_session=True,
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError) as error:
        logger.debug("[MacLauncher] open failed: %s", error)
        return False


def _is_safe_app_name(name: str) -> bool:
    """仅允许不包含路径分隔符、控制字符或前导 '-' 的应用名称。"""
    if not name or name.startswith("-") or "\x00" in name:
        return False
    if "/" in name or "\\" in name or ".." in name:
        return False
    return True


def launch_application(app_name: str) -> bool:
    """仅通过 LaunchServices (open) 启动 .app 包或受信任应用名，不做裸 Popen 兜底。"""
    if not isinstance(app_name, str) or not app_name.strip() or "\x00" in app_name:
        return False

    target = app_name.strip()

    # 1. 已扫描出的 .app 包绝对路径（如 /Applications/Safari.app）
    if target.endswith(".app") and os.path.isabs(target):
        if target.startswith("-") or ".." in target.split(os.sep):
            logger.warning("[MacLauncher] 拒绝非法 .app 路径: %r", target)
            return False
        if os.path.exists(target):
            return _open([target])
        return False

    # 2. 仅允许纯应用名（防止传入 /tmp/evil.sh 或 --args 等参数注入）
    if not _is_safe_app_name(target):
        logger.warning("[MacLauncher] 拒绝不安全的应用名称: %r", target)
        return False

    if _open(["-a", target]):
        return True

    app_path = f"/Applications/{target}.app"
    if os.path.exists(app_path) and _open([app_path]):
        return True

    return _open(["-a", target, "--background"])
