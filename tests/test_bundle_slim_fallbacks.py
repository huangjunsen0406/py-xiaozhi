"""安装包瘦身后的回退路径测试：ffmpeg 时长解析与 macOS osascript 音量控制."""

from __future__ import annotations

import builtins
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from src.audio_codecs.audio_decoder import AudioDecoder
from src.mcp.tools.volume.macos import MacosVolumeBackend
from src.mcp.tools.volume.volume_controller import VolumeController


@pytest.mark.asyncio
async def test_get_duration_falls_back_to_ffmpeg_when_ffprobe_missing(
    monkeypatch,
) -> None:
    """未内置 ffprobe 时，应自动回退使用 ffmpeg -i 从 stderr 解析时长。"""
    calls: list[tuple[str, ...]] = []

    class FakeFfmpegProcess:
        returncode = 1

        async def communicate(self):
            stderr = (
                b"Input #0, mp3, from 'song.mp3':\n"
                b"  Duration: 00:03:45.50, start: 0.000000, bitrate: 128 kb/s\n"
                b"At least one output file must be specified\n"
            )
            return b"", stderr

        async def wait(self):
            return 1

    async def fake_spawn(*args, **kwargs):
        calls.append(args)
        if args[0] == "missing-ffprobe":
            raise FileNotFoundError("no ffprobe")
        return FakeFfmpegProcess()

    monkeypatch.setattr(
        "src.audio_codecs.audio_decoder.get_ffprobe_path",
        lambda: "missing-ffprobe",
    )
    monkeypatch.setattr(
        "src.audio_codecs.audio_decoder.get_ffmpeg_path",
        lambda: "bundled-ffmpeg",
    )
    monkeypatch.setattr(AudioDecoder, "_spawn_process", staticmethod(fake_spawn))

    duration = await AudioDecoder.get_duration("song.mp3")

    assert duration == pytest.approx(225.5)
    assert calls[0][0] == "missing-ffprobe"
    assert calls[1][:4] == ("bundled-ffmpeg", "-hide_banner", "-i", "song.mp3")


def test_macos_volume_backend_falls_back_to_osascript(monkeypatch) -> None:
    """打包环境缺少 applescript 包时，MacosVolumeBackend 应回退系统 osascript。"""
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "applescript":
            raise ImportError("No module named 'applescript'")
        return real_import(name, *args, **kwargs)

    seen_cmds: list[list[str]] = []

    def fake_run(cmd, **kwargs):
        seen_cmds.append(cmd)
        script = cmd[-1]
        if "output volume of" in script:
            return SimpleNamespace(returncode=0, stdout="65\n", stderr="")
        return SimpleNamespace(returncode=0, stdout="output volume:65\n", stderr="")

    monkeypatch.setattr(builtins, "__import__", fake_import)
    with patch("src.mcp.tools.volume.macos.subprocess.run", side_effect=fake_run):
        backend = MacosVolumeBackend()
        assert backend.get_volume() == 65
        backend.set_volume(40)

    assert seen_cmds[0] == ["osascript", "-e", "get volume settings"]
    assert seen_cmds[1] == ["osascript", "-e", "output volume of (get volume settings)"]
    assert seen_cmds[2] == ["osascript", "-e", "set volume output volume 40"]


def test_macos_volume_dependency_check_accepts_system_osascript(monkeypatch) -> None:
    """macOS 存在系统 osascript 时，即使未安装 applescript 包也应判定依赖满足。"""
    monkeypatch.setattr("platform.system", lambda: "Darwin")
    monkeypatch.setattr("shutil.which", lambda tool: "/usr/bin/osascript" if tool == "osascript" else None)

    assert VolumeController.check_dependencies() is True
