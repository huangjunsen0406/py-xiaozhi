"""应用启动器安全回归测试：强制白名单校验、禁止命令注入与任意路径执行."""

from __future__ import annotations

from unittest.mock import AsyncMock, Mock

import pytest

from src.mcp.tools.app import (
    launcher,
    launcher_linux,
    launcher_mac,
    launcher_windows,
)


@pytest.mark.asyncio
@pytest.mark.parametrize("os_name", ["Windows", "Darwin", "Linux"])
@pytest.mark.parametrize(
    "payload",
    [
        "notepad; Start-Process calc",
        "$(whoami)",
        "calc | Out-File pwned.txt",
        "/tmp/attacker_script.sh",
        "/bin/sh",
        "../../Windows/System32/cmd.exe",
        "--args",
    ],
)
async def test_unmatched_app_name_is_rejected_without_spawning(
    monkeypatch, os_name: str, payload: str
) -> None:
    """未命中已安装应用白名单的任意输入都必须被拒绝，不得触发任何子进程。"""
    monkeypatch.setattr(launcher.platform, "system", lambda: os_name)
    monkeypatch.setattr(
        launcher, "_find_matching_application", AsyncMock(return_value=None)
    )

    boom = Mock(side_effect=AssertionError("must never spawn for unmatched app_name"))
    monkeypatch.setattr(launcher_windows.subprocess, "Popen", boom)
    monkeypatch.setattr(launcher_mac.subprocess, "run", boom)
    monkeypatch.setattr(launcher_linux.subprocess, "run", boom)
    monkeypatch.setattr(launcher_linux.subprocess, "Popen", boom)

    ok = await launcher.launch_application({"app_name": payload})
    assert ok is False
    boom.assert_not_called()


def test_windows_launcher_blocks_powershell_injection_and_untrusted_targets(
    monkeypatch,
) -> None:
    """Windows 启动器不再使用 PowerShell -Command，且拒绝命令注入和非法路径。"""
    popen = Mock(side_effect=AssertionError("must not spawn"))
    monkeypatch.setattr(launcher_windows.subprocess, "Popen", popen)

    assert launcher_windows.launch_application("notepad; Start-Process calc") is False
    assert launcher_windows.launch_application("$(calc)") is False
    assert launcher_windows.launch_application("cmd") is False
    assert (
        launcher_windows.launch_uwp_app_by_path(
            "shell:AppsFolder\\App; Start-Process calc"
        )
        is False
    )
    assert launcher_windows.launch_executable("C:\\evil\\payload.ps1") is False
    assert launcher_windows.launch_shortcut("C:\\evil\\payload.bat") is False
    popen.assert_not_called()


def test_mac_launcher_blocks_arbitrary_script_and_option_injection(
    monkeypatch, tmp_path
) -> None:
    """macOS 启动器不得执行任意脚本路径或以 '-' 开头的选项注入。"""
    evil_script = tmp_path / "evil.sh"
    evil_script.write_text("#!/bin/sh\necho pwned\n", encoding="utf-8")
    evil_script.chmod(0o755)

    run = Mock(side_effect=AssertionError("must not invoke open"))
    monkeypatch.setattr(launcher_mac.subprocess, "run", run)

    assert launcher_mac.launch_application(str(evil_script)) is False
    assert launcher_mac.launch_application("-a") is False
    assert launcher_mac.launch_application("../Safari") is False
    run.assert_not_called()


def test_linux_launcher_blocks_arbitrary_script_and_unlisted_binaries(
    monkeypatch, tmp_path
) -> None:
    """Linux 启动器不得执行任意脚本路径或白名单外的命令。"""
    evil_script = tmp_path / "evil.sh"
    evil_script.write_text("#!/bin/sh\necho pwned\n", encoding="utf-8")
    evil_script.chmod(0o755)

    boom = Mock(side_effect=AssertionError("must not spawn"))
    monkeypatch.setattr(launcher_linux.subprocess, "Popen", boom)
    monkeypatch.setattr(launcher_linux.subprocess, "run", boom)

    assert launcher_linux.launch_application(str(evil_script)) is False
    assert launcher_linux.launch_application("/bin/sh") is False
    assert launcher_linux.launch_application("bash") is False
    assert launcher_linux.launch_desktop_file("-evil.desktop") is False
    boom.assert_not_called()
