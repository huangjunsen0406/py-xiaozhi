"""
Normal camera implementation using remote API.
"""

import ipaddress
import json
import socket
from urllib.parse import urlparse

import requests

from src.logging import get_logger

from .base_camera import BaseCamera, get_vision_config_override

logger = get_logger()

_ALLOWED_SCHEMES = frozenset({"http", "https"})


def _is_private_or_loopback_host(hostname: str) -> bool:
    """判断主机名是否为回环/内网地址（不触发外部阻塞，仅解析字面 IP 或 localhost）."""
    host = hostname.strip().lower().rstrip(".")
    if host in ("localhost", "") or host.endswith(".localhost"):
        return True
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_loopback or ip.is_private or ip.is_link_local or ip.is_unspecified
    except ValueError:
        return False


def _collect_target_ips(
    hostname: str, port: int | None
) -> list[ipaddress.IPv4Address | ipaddress.IPv6Address]:
    """解析目标主机对应的 IP 列表（字面 IP 直接返回，域名尽力通过本地 DNS 解析）."""
    host = hostname.strip().rstrip(".")
    try:
        return [ipaddress.ip_address(host)]
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, port or 80, type=socket.SOCK_STREAM)
    except OSError:
        return []
    ips: list[ipaddress.IPv4Address | ipaddress.IPv6Address] = []
    for info in infos:
        sockaddr = info[4]
        if not sockaddr:
            continue
        raw_ip = sockaddr[0].split("%", 1)[0]
        try:
            ip = ipaddress.ip_address(raw_ip)
            if ip not in ips:
                ips.append(ip)
        except ValueError:
            continue
    return ips


def validate_explain_url(
    url: str, *, allow_private_targets: bool = False
) -> str | None:
    """校验视觉分析 explain_url 安全性；合法返回 None，非法返回错误原因."""
    if not isinstance(url, str) or not url.strip():
        return "Image explain URL is not set"

    parsed = urlparse(url.strip())
    if parsed.scheme.lower() not in _ALLOWED_SCHEMES:
        return f"Unsupported explain URL scheme: {parsed.scheme or '<empty>'}"
    if not parsed.hostname:
        return "Invalid explain URL: missing hostname"

    host_lower = parsed.hostname.strip().lower().rstrip(".")
    if not allow_private_targets and (
        host_lower == "localhost" or host_lower.endswith(".localhost")
    ):
        return f"Blocked loopback explain URL host: {parsed.hostname}"

    for ip in _collect_target_ips(parsed.hostname, parsed.port):
        # 始终拦截云元数据 / link-local（169.254.0.0/16, fe80::/10）及未指定地址
        if ip.is_link_local or ip.is_unspecified or ip.is_multicast:
            return f"Blocked unsafe explain URL target IP: {ip}"
        if not allow_private_targets and (ip.is_loopback or ip.is_private):
            return f"Blocked private/loopback explain URL target IP: {ip}"

    return None


class NormalCamera(BaseCamera):
    """
    普通摄像头实现，使用远程API进行分析.
    """

    def __init__(self, config=None):
        """初始化普通摄像头。"""
        super().__init__(config=config)
        self.explain_url = ""
        self.explain_token = ""

    def set_explain_url(self, url: str):
        self.explain_url = url
        logger.info(f"Vision service URL set to: {url}")

    def set_explain_token(self, token: str):
        self.explain_token = token
        if token:
            logger.info("Vision service token has been set")

    def _allow_private_explain_targets(self) -> bool:
        """是否允许 explain_url 指向回环/内网地址.

        仅在用户显式开启 CAMERA.allow_private_explain_url，或已配置的
        OTA_VERSION_URL / WEBSOCKET_URL 本身指向内网/回环（自建局域网后端）时放行。
        """
        if self.config is None:
            return False
        if bool(self.config.get_config("CAMERA.allow_private_explain_url", False)):
            return True
        for key in (
            "SYSTEM_OPTIONS.NETWORK.OTA_VERSION_URL",
            "SYSTEM_OPTIONS.NETWORK.WEBSOCKET_URL",
        ):
            endpoint = self.config.get_config(key)
            if isinstance(endpoint, str) and endpoint.strip():
                host = urlparse(endpoint.strip()).hostname
                if host and _is_private_or_loopback_host(host):
                    return True
        return False

    def analyze(self, question: str, image_data: bytes | None = None) -> str:
        override = get_vision_config_override()
        if override is not None:
            explain_url, explain_token = override
        else:
            explain_url, explain_token = self.explain_url, self.explain_token

        if not explain_url:
            return json.dumps(
                {"success": False, "message": "Image explain URL is not set"}
            )

        validation_error = validate_explain_url(
            explain_url,
            allow_private_targets=self._allow_private_explain_targets(),
        )
        if validation_error:
            logger.warning(f"[Vision] 拒绝不安全的 explain_url: {validation_error}")
            return json.dumps({"success": False, "message": validation_error})

        buf = image_data if image_data is not None else self.jpeg_data["buf"]
        if not buf:
            return json.dumps({"success": False, "message": "Camera buffer is empty"})

        # 准备请求头
        headers = {
            "Device-Id": self.config.get_config("SYSTEM_OPTIONS.DEVICE_ID"),
            "Client-Id": self.config.get_config("SYSTEM_OPTIONS.CLIENT_ID"),
        }

        if explain_token:
            headers["Authorization"] = f"Bearer {explain_token}"

        # 准备文件数据
        files = {
            "question": (None, question),
            "file": ("camera.jpg", buf, "image/jpeg"),
        }

        try:
            logger.info(
                f"[Vision] POST {explain_url}, "
                f"question={question}, file_size={len(buf)} bytes"
            )
            response = requests.post(
                explain_url,
                headers=headers,
                files=files,
                timeout=10,
                allow_redirects=False,
            )

            # 检查响应状态
            if response.status_code != 200:
                error_msg = (
                    f"Failed to upload photo, status code: {response.status_code}"
                )
                logger.error(error_msg)
                return json.dumps({"success": False, "message": error_msg})

            # 记录响应
            logger.info(
                f"Explain image size={len(buf)}, "
                f"question={question}\n{response.text}"
            )
            return response.text

        except requests.RequestException as e:
            error_msg = f"Failed to connect to explain URL: {e}"
            logger.error(error_msg)
            return json.dumps({"success": False, "message": error_msg})
