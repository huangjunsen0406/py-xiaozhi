"""统一的应用程序启动器.

根据系统自动选择对应的启动器实现。
安全边界：只允许启动经由已安装应用扫描器解析出的受信任条目，
绝不把未匹配的原始用户输入直接传给系统启动器、PowerShell 或 Popen。
"""

import asyncio
import platform
from typing import Any

from src.logging import get_logger

from .utils import find_best_matching_app

logger = get_logger()


async def launch_application(args: dict[str, Any]) -> bool:
    try:
        raw_name = args["app_name"]
        if not isinstance(raw_name, str) or not raw_name.strip():
            logger.warning("[AppLauncher] 无效的 app_name 参数")
            return False

        app_name = raw_name.strip()
        logger.info(f"[AppLauncher] 尝试启动应用程序: {app_name}")

        matched_app = await _find_matching_application(app_name)
        if not matched_app:
            logger.warning(
                f"[AppLauncher] 未在已安装应用列表中找到匹配项，拒绝启动: {app_name}"
            )
            return False

        logger.info(
            f"[AppLauncher] 找到匹配的应用程序: "
            f"{matched_app.get('display_name', matched_app.get('name', ''))}"
        )
        success = await _launch_matched_app(matched_app)

        if success:
            logger.info(f"[AppLauncher] 成功启动应用程序: {app_name}")
        else:
            logger.warning(f"[AppLauncher] 启动应用程序失败: {app_name}")

        return success

    except KeyError:
        logger.error("[AppLauncher] 缺少app_name参数")
        return False
    except Exception as e:
        logger.error(f"[AppLauncher] 启动应用程序失败: {e}", exc_info=True)
        return False


async def _find_matching_application(app_name: str) -> dict[str, Any] | None:
    try:
        return await find_best_matching_app(app_name, "installed")
    except Exception as e:
        logger.warning(f"[AppLauncher] 查找匹配应用程序时出错: {e}", exc_info=True)
        return None


async def _launch_matched_app(matched_app: dict[str, Any]) -> bool:
    try:
        app_type = str(matched_app.get("type", "unknown"))
        app_path = matched_app.get("path") or matched_app.get("name") or ""
        if not isinstance(app_path, str) or not app_path.strip():
            logger.warning("[AppLauncher] 匹配应用缺少有效路径")
            return False

        system = platform.system()

        if system == "Windows":
            from . import launcher_windows

            if app_type == "uwp":
                return await asyncio.to_thread(
                    launcher_windows.launch_uwp_app_by_path, app_path
                )
            if app_type == "shortcut" and app_path.lower().endswith(".lnk"):
                return await asyncio.to_thread(
                    launcher_windows.launch_shortcut, app_path
                )
            if app_type == "system":
                return await asyncio.to_thread(
                    launcher_windows.launch_system_app, app_path
                )
            return await asyncio.to_thread(
                launcher_windows.launch_executable, app_path
            )

        if system == "Darwin":
            from . import launcher_mac

            return await asyncio.to_thread(launcher_mac.launch_application, app_path)

        if system == "Linux":
            from . import launcher_linux

            if app_type == "desktop":
                return await asyncio.to_thread(
                    launcher_linux.launch_desktop_file, app_path
                )
            if app_type == "system":
                return await asyncio.to_thread(
                    launcher_linux.launch_system_app, app_path
                )
            logger.warning(f"[AppLauncher] 不支持的 Linux 应用类型: {app_type}")
            return False

        logger.error(f"[AppLauncher] 不支持的操作系统: {system}")
        return False

    except Exception as e:
        logger.error(f"[AppLauncher] 启动匹配应用失败: {e}", exc_info=True)
        return False
