"""#359 非阻塞控制台日志与 #358 NormalCamera explain_url 校验回归测试."""

from __future__ import annotations

import json
import logging
import threading
import time
from unittest.mock import Mock

import pytest

from src.logging.log_handlers import NonBlockingConsoleHandler
from src.mcp.tools.camera.normal_camera import NormalCamera, validate_explain_url
from src.utils.config_manager import ConfigManager


class _BlockingSink(logging.Handler):
    """模拟 Windows CMD 快速编辑选中时无限阻塞的 stdout StreamHandler。"""

    def __init__(self, started: threading.Event, release: threading.Event) -> None:
        super().__init__(level=logging.DEBUG)
        self._started = started
        self._release = release
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self._started.set()
        self._release.wait(timeout=5.0)
        self.messages.append(record.getMessage())


def test_nonblocking_console_handler_never_blocks_caller_when_stdout_stalls() -> None:
    """即使底层控制台流被 CMD 快速编辑挂起，主线程打日志和关闭也绝不卡死。"""
    started = threading.Event()
    release = threading.Event()
    sink = _BlockingSink(started, release)
    handler = NonBlockingConsoleHandler(sink, queue_size=2, close_timeout=0.1)

    logger = logging.getLogger("test.nonblocking.console")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.addHandler(handler)

    try:
        t0 = time.monotonic()
        logger.info("first-record")
        assert started.wait(timeout=1.0)
        # 继续写超过 queue_size 的日志，主线程必须立即返回不阻塞
        for i in range(10):
            logger.info("burst-%d", i)
        elapsed_emit = time.monotonic() - t0
        assert elapsed_emit < 0.5
        assert handler.dropped_records > 0

        # 即使控制台仍被挂起，close() 也必须在限时内返回，不能卡死进程退出
        t_close = time.monotonic()
        handler.close()
        assert (time.monotonic() - t_close) < 0.5
    finally:
        release.set()
        logger.removeHandler(handler)


@pytest.mark.parametrize(
    "bad_url",
    [
        "file:///etc/passwd",
        "ftp://example.com/upload",
        "http://127.0.0.1:8080/ingest",
        "http://localhost:9000/vision",
        "http://192.168.1.10:8003/vision",
        "http://10.0.0.5/vision",
        "http://169.254.169.254/latest/meta-data/",
        "http://[::1]:8080/vision",
        "http://0.0.0.0:8080/vision",
    ],
)
def test_normal_camera_blocks_unsafe_explain_urls_by_default(
    monkeypatch, bad_url: str
) -> None:
    """默认连接公网服务时，应拒绝非 http(s)、回环、内网和元数据地址。"""
    cfg = ConfigManager.from_dict(
        {
            "SYSTEM_OPTIONS": {
                "DEVICE_ID": "aa:bb:cc:dd:ee:ff",
                "CLIENT_ID": "cid-1",
                "NETWORK": {
                    "OTA_VERSION_URL": "https://api.tenclass.net/xiaozhi/ota/",
                    "WEBSOCKET_URL": "wss://api.tenclass.net/xiaozhi/v1/",
                },
            }
        }
    )
    cam = NormalCamera(cfg)
    cam.set_explain_url(bad_url)

    post = Mock(side_effect=AssertionError("must not POST to blocked URL"))
    monkeypatch.setattr("src.mcp.tools.camera.normal_camera.requests.post", post)

    raw = cam.analyze("what is this?", image_data=b"\xff\xd8\xff")
    payload = json.loads(raw)
    assert payload["success"] is False
    post.assert_not_called()


def test_normal_camera_allows_private_explain_url_for_self_hosted_lan_backend() -> None:
    """自建局域网后端（OTA/WS 在内网）应放行内网 explain_url，但仍拦截 link-local 元数据。"""
    cfg = ConfigManager.from_dict(
        {
            "SYSTEM_OPTIONS": {
                "NETWORK": {
                    "OTA_VERSION_URL": "http://192.168.1.50:8003/xiaozhi/ota/",
                    "WEBSOCKET_URL": "ws://192.168.1.50:8000/xiaozhi/v1/",
                }
            }
        }
    )
    cam = NormalCamera(cfg)
    assert cam._allow_private_explain_targets() is True
    assert (
        validate_explain_url(
            "http://192.168.1.50:8003/vision/explain",
            allow_private_targets=True,
        )
        is None
    )
    # 即使自建内网，云元数据 169.254.169.254 仍必须被拒绝
    assert (
        validate_explain_url(
            "http://169.254.169.254/latest/meta-data/",
            allow_private_targets=True,
        )
        is not None
    )
