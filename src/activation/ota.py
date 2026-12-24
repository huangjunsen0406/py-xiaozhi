"""OTA 配置拉取与本地配置初始化."""

from __future__ import annotations

import asyncio
import socket
from typing import TYPE_CHECKING, Dict, Optional

import aiohttp

from src.constants.system import SystemConstants
from src.logging import get_logger
from src.protocols.protocol import build_client_protocol_features

if TYPE_CHECKING:
    from src.activation.identity import DeviceIdentity
    from src.utils.config_manager import ConfigManager

logger = get_logger()


class OtaConfigClient:
    """拉取 OTA 配置并写回 ConfigManager."""

    def __init__(
        self,
        config_manager: "ConfigManager",
        identity: "DeviceIdentity",
    ) -> None:
        self._config = config_manager
        self._identity = identity
        self._local_ip: Optional[str] = None
        # 解析结果
        self.activation_data: Optional[Dict] = None
        self.server_activated: bool = False

    async def ensure_local_ip(self) -> str:
        try:
            loop = asyncio.get_running_loop()
            self._local_ip = await loop.run_in_executor(None, self._sync_get_ip)
        except Exception:
            self._local_ip = "127.0.0.1"
        return self._local_ip

    def initialize_config(self) -> None:
        self._config.initialize_client_id()
        if not self._config.get_config("SYSTEM_OPTIONS.CLIENT_ID"):
            raise OSError("保存 CLIENT_ID 失败")
        device_id = self._config.get_config("SYSTEM_OPTIONS.DEVICE_ID")
        if not device_id:
            mac = self._identity.get_mac_address()
            if mac:
                if not self._config.update_config("SYSTEM_OPTIONS.DEVICE_ID", mac):
                    raise OSError("保存 DEVICE_ID 失败")
                logger.info(f"已设置DEVICE_ID: {mac}")
        logger.info(
            f"CLIENT_ID: {self._config.get_config('SYSTEM_OPTIONS.CLIENT_ID')}"
        )
        logger.info(
            f"DEVICE_ID: {self._config.get_config('SYSTEM_OPTIONS.DEVICE_ID')}"
        )

    async def fetch_ota_config(self) -> Dict:
        ota_url = self._config.get_config("SYSTEM_OPTIONS.NETWORK.OTA_VERSION_URL")
        device_id = self._config.get_config("SYSTEM_OPTIONS.DEVICE_ID")
        if not ota_url or not device_id:
            raise ValueError("OTA URL 或 DEVICE_ID 未配置")

        headers = self._build_ota_headers()
        payload = self._build_ota_payload()
        logger.debug(f"OTA请求: {ota_url}")

        timeout = aiohttp.ClientTimeout(total=10)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(ota_url, headers=headers, json=payload) as response:
                if response.status != 200:
                    raise ValueError(f"OTA服务器返回错误: {response.status}")
                data = await response.json()
                self._process_ota_response(data)
                return data

    def _build_ota_headers(self) -> Dict:
        headers = {
            "Device-Id": self._config.get_config("SYSTEM_OPTIONS.DEVICE_ID"),
            "Client-Id": self._config.get_config("SYSTEM_OPTIONS.CLIENT_ID"),
            "Content-Type": "application/json",
            "User-Agent": (
                f"{SystemConstants.BOARD_TYPE}/"
                f"{SystemConstants.APP_NAME}-{SystemConstants.APP_VERSION}"
            ),
            "Accept-Language": "zh-CN",
        }
        activation_version = self._config.get_config(
            "SYSTEM_OPTIONS.NETWORK.ACTIVATION_VERSION", "v1"
        )
        get_sn = getattr(self._identity, "get_serial_number", None)
        serial_number = get_sn() if callable(get_sn) else None
        if activation_version == "v2" and serial_number:
            headers["Activation-Version"] = "2"
            headers["Serial-Number"] = serial_number
        else:
            headers["Activation-Version"] = "1"
        return headers

    def _build_ota_payload(self) -> Dict:
        hmac_key = self._identity.load_efuse_data().get("hmac_key", "unknown")
        device_id = self._config.get_config("SYSTEM_OPTIONS.DEVICE_ID")
        client_id = self._config.get_config("SYSTEM_OPTIONS.CLIENT_ID")
        return {
            "version": 2,
            "language": "zh-CN",
            "mac_address": device_id,
            "uuid": client_id,
            "application": {
                "name": SystemConstants.APP_NAME,
                "version": SystemConstants.APP_VERSION,
                "elf_sha256": hmac_key,
            },
            "board": {
                "type": SystemConstants.BOARD_TYPE,
                "name": SystemConstants.APP_NAME,
                "ip": self._local_ip,
                "mac": device_id,
            },
            "protocol": {
                "features": build_client_protocol_features(),
            },
        }

    def _process_ota_response(self, data: Dict) -> None:
        updates: Dict[str, object] = {}
        if "mqtt" in data and data["mqtt"]:
            updates["SYSTEM_OPTIONS.NETWORK.MQTT_INFO"] = data["mqtt"]
        if "websocket" in data:
            ws = data["websocket"]
            if ws.get("url"):
                updates["SYSTEM_OPTIONS.NETWORK.WEBSOCKET_URL"] = ws["url"]
                logger.info(f"WebSocket URL: {ws['url']}")
            raw_token = ws.get("token")
            token = str(raw_token).strip() if raw_token is not None else ""
            if token:
                updates["SYSTEM_OPTIONS.NETWORK.WEBSOCKET_ACCESS_TOKEN"] = token
            else:
                logger.warning("OTA 响应中的 websocket.token 为空，未更新本地 WebSocket 令牌")
        if updates and not self._config.update_configs(updates):
            raise OSError("OTA 配置保存失败，激活状态未更新")
        if updates:
            logger.info("OTA 网络配置已保存")
        if "activation" in data:
            logger.info("检测到激活数据，设备需要激活")
            self.activation_data = data["activation"]
            self.server_activated = False
        else:
            logger.info("无激活数据，设备已授权")
            self.activation_data = None
            self.server_activated = True

    def _sync_get_ip(self) -> str:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
