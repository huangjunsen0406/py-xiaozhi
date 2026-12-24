"""WebSocket OTA 动态令牌适配与 401/403 自动刷新测试."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.activation.ota import OtaConfigClient
from src.protocols.websocket_protocol import (
    WebsocketProtocol,
    _extract_handshake_status_code,
)
from src.utils.config_manager import ConfigManager


class _DummyIdentity:
    def get_mac_address(self) -> str:
        return "aa:bb:cc:dd:ee:ff"

    def get_serial_number(self) -> str:
        return "SN-TEST-aabbccddeeff"

    def load_efuse_data(self) -> dict:
        return {"hmac_key": "0" * 64}


def test_ota_response_saves_dynamic_token_and_never_falls_back_to_test_token() -> None:
    cfg = ConfigManager.from_dict(
        {
            "SYSTEM_OPTIONS": {
                "CLIENT_ID": "cid-1",
                "DEVICE_ID": "aa:bb:cc:dd:ee:ff",
                "NETWORK": {
                    "WEBSOCKET_URL": "wss://old.example/v1/",
                    "WEBSOCKET_ACCESS_TOKEN": "existing-valid-token",
                },
            }
        }
    )
    ota = OtaConfigClient(cfg, _DummyIdentity())

    # 1. OTA 下发新动态 token 时正常更新
    ota._process_ota_response(
        {
            "websocket": {
                "url": "wss://api.tenclass.net/xiaozhi/v1/",
                "token": "dynamic-ota-token-2027",
            }
        }
    )
    assert (
        cfg.get_config("SYSTEM_OPTIONS.NETWORK.WEBSOCKET_ACCESS_TOKEN")
        == "dynamic-ota-token-2027"
    )

    # 2. OTA 响应缺少或为空 token 时，不应覆盖为硬编码 test-token
    ota._process_ota_response(
        {"websocket": {"url": "wss://api.tenclass.net/xiaozhi/v1/", "token": ""}}
    )
    assert (
        cfg.get_config("SYSTEM_OPTIONS.NETWORK.WEBSOCKET_ACCESS_TOKEN")
        == "dynamic-ota-token-2027"
    )


def test_websocket_headers_omit_authorization_when_token_missing() -> None:
    cfg = ConfigManager.from_dict(
        {
            "SYSTEM_OPTIONS": {
                "CLIENT_ID": "cid-1",
                "DEVICE_ID": "aa:bb:cc:dd:ee:ff",
                "NETWORK": {
                    "WEBSOCKET_URL": "wss://api.tenclass.net/xiaozhi/v1/",
                    "WEBSOCKET_ACCESS_TOKEN": None,
                },
            }
        }
    )
    proto = WebsocketProtocol(config=cfg)
    assert "Authorization" not in proto.HEADERS
    assert proto.HEADERS["Device-Id"] == "aa:bb:cc:dd:ee:ff"
    assert proto.HEADERS["Client-Id"] == "cid-1"


def test_extract_handshake_status_code_supports_modern_and_legacy_exceptions() -> None:
    class ModernInvalidStatus(Exception):
        def __init__(self, code: int):
            self.response = SimpleNamespace(status_code=code)

    class LegacyInvalidStatusCode(Exception):
        def __init__(self, code: int):
            self.status_code = code

    assert _extract_handshake_status_code(ModernInvalidStatus(401)) == 401
    assert _extract_handshake_status_code(LegacyInvalidStatusCode(403)) == 403
    assert _extract_handshake_status_code(OSError("network down")) is None


@pytest.mark.asyncio
async def test_websocket_refreshes_token_from_ota_on_401_and_retries() -> None:
    cfg = ConfigManager.from_dict(
        {
            "SYSTEM_OPTIONS": {
                "CLIENT_ID": "cid-1",
                "DEVICE_ID": "aa:bb:cc:dd:ee:ff",
                "NETWORK": {
                    "WEBSOCKET_URL": "wss://api.tenclass.net/xiaozhi/v1/",
                    "WEBSOCKET_ACCESS_TOKEN": "expired-token",
                },
            }
        }
    )
    proto = WebsocketProtocol(config=cfg)
    seen_auth_headers: list[str | None] = []

    class UnauthorizedHandshake(Exception):
        def __init__(self):
            self.response = SimpleNamespace(status_code=401)

    class FakeWebSocket:
        close_code = None

        async def send(self, _data):
            proto.hello_received.set()

        async def close(self):
            self.close_code = 1000

        def __aiter__(self):
            return self

        async def __anext__(self):
            raise StopAsyncIteration

    async def fake_open(_ssl_ctx):
        seen_auth_headers.append(proto.HEADERS.get("Authorization"))
        if len(seen_auth_headers) == 1:
            raise UnauthorizedHandshake()
        return FakeWebSocket()

    async def fake_refresh() -> bool:
        cfg.update_config(
            "SYSTEM_OPTIONS.NETWORK.WEBSOCKET_ACCESS_TOKEN",
            "fresh-ota-token",
            save=False,
        )
        return True

    proto._open_websocket = fake_open
    proto._refresh_token_from_ota = AsyncMock(side_effect=fake_refresh)
    proto._start_connection_monitor = lambda: None
    proto._message_handler = AsyncMock()

    ok = await proto.connect()
    assert ok is True
    assert seen_auth_headers == ["Bearer expired-token", "Bearer fresh-ota-token"]
    proto._refresh_token_from_ota.assert_awaited_once()
    await proto.close_audio_channel()
