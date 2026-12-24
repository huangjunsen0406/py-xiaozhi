import asyncio
import json
import logging
import ssl

import websockets

from src.constants.constants import AudioConfig
from src.logging import get_logger
from src.protocols.protocol import Protocol
from src.utils.config_manager import ConfigManager

# 使用系统默认 CA 校验服务器证书（不再跳过验证）
ssl_context = ssl.create_default_context()

logger = get_logger()


def _extract_handshake_status_code(exc: Exception) -> int | None:
    """提取 websockets 握手失败时的 HTTP 状态码（兼容 websockets 11~15+）."""
    response = getattr(exc, "response", None)
    status_code = getattr(response, "status_code", None)
    if isinstance(status_code, int):
        return status_code
    legacy_code = getattr(exc, "status_code", None)
    if isinstance(legacy_code, int):
        return legacy_code
    return None


class WebsocketProtocol(Protocol):
    def __init__(self, config=None, audio_config=None):
        super().__init__()
        self.config = config if config is not None else ConfigManager.from_dict()
        self.audio_config = (
            audio_config
            if audio_config is not None
            else AudioConfig.from_config(self.config)
        )
        self.websocket = None
        self.hello_received = None  # 初始化时先设为 None
        # 消息处理任务引用，便于在关闭时取消
        self._message_task = None
        self._close_lock = asyncio.Lock()
        self._close_handled = False
        self._last_close = None
        self._open_generation = 0
        self._load_connection_config()

    def _load_connection_config(self) -> None:
        """每次连接读取持有的配置源，设置更新后无需重建协议对象。"""
        self.WEBSOCKET_URL = self.config.get_config(
            "SYSTEM_OPTIONS.NETWORK.WEBSOCKET_URL"
        )
        access_token = self.config.get_config(
            "SYSTEM_OPTIONS.NETWORK.WEBSOCKET_ACCESS_TOKEN"
        )
        device_id = self.config.get_config("SYSTEM_OPTIONS.DEVICE_ID")
        client_id = self.config.get_config("SYSTEM_OPTIONS.CLIENT_ID")

        self.HEADERS = {
            "Protocol-Version": "1",
            "Device-Id": device_id,  # 获取设备MAC地址
            "Client-Id": client_id,
        }
        token_str = str(access_token).strip() if access_token is not None else ""
        if token_str:
            self.HEADERS["Authorization"] = (
                token_str if " " in token_str else f"Bearer {token_str}"
            )
        else:
            logger.warning(
                "未配置有效的 WebSocket Token（需由 OTA 下发），本次连接不附带 Authorization 头"
            )

    async def _refresh_token_from_ota(self) -> bool:
        """握手鉴权失败（401/403）时通过 OTA 重新拉取动态 WebSocket 令牌."""
        try:
            from src.activation.identity import DeviceIdentity
            from src.activation.ota import OtaConfigClient

            identity = DeviceIdentity()
            identity.init_paths()
            identity.ensure_efuse_file()
            ota = OtaConfigClient(self.config, identity)
            ota.initialize_config()
            await ota.ensure_local_ip()
            await ota.fetch_ota_config()
            new_token = self.config.get_config(
                "SYSTEM_OPTIONS.NETWORK.WEBSOCKET_ACCESS_TOKEN"
            )
            return bool(new_token and str(new_token).strip())
        except Exception as exc:
            logger.warning("通过 OTA 刷新 WebSocket 令牌失败: %s", exc)
            return False

    async def _open_websocket(self, current_ssl_context):
        """建立 WebSocket 连接，兼容新旧版 websockets 参数名."""
        common_kwargs = {
            "ssl": current_ssl_context,
            "ping_interval": 20,
            "ping_timeout": 20,
            "close_timeout": 10,
            "open_timeout": 5,
            "max_size": 10 * 1024 * 1024,
            "compression": None,
        }
        try:
            return await websockets.connect(
                uri=self.WEBSOCKET_URL,
                additional_headers=self.HEADERS,
                proxy=None,
                **common_kwargs,
            )
        except TypeError:
            return await websockets.connect(
                self.WEBSOCKET_URL,
                extra_headers=self.HEADERS,
                **common_kwargs,
            )

    async def connect(self) -> bool:
        """
        连接到WebSocket服务器.
        """
        if self._is_closing or self._shutdown:
            logger.warning("连接正在关闭中，取消新的连接尝试")
            return False

        generation = self._open_generation
        try:
            self._load_connection_config()
            if not self.WEBSOCKET_URL:
                raise ValueError("WebSocket 地址未配置")
            # 在连接时创建 Event，确保在正确的事件循环中
            self.hello_received = asyncio.Event()

            current_ssl_context = (
                ssl_context if self.WEBSOCKET_URL.startswith("wss://") else None
            )
            try:
                websocket = await self._open_websocket(current_ssl_context)
            except Exception as open_exc:
                status_code = _extract_handshake_status_code(open_exc)
                if status_code not in (401, 403):
                    raise
                logger.warning(
                    "WebSocket 握手鉴权失败 (HTTP %s)，尝试通过 OTA 刷新动态令牌后重试",
                    status_code,
                )
                refreshed = await self._refresh_token_from_ota()
                if not refreshed or generation != self._open_generation or self._shutdown:
                    raise
                self._load_connection_config()
                if not self.WEBSOCKET_URL:
                    raise ValueError("WebSocket 地址未配置") from open_exc
                current_ssl_context = (
                    ssl_context if self.WEBSOCKET_URL.startswith("wss://") else None
                )
                websocket = await self._open_websocket(current_ssl_context)

            if generation != self._open_generation or self._shutdown:
                await websocket.close()
                return False
            self.websocket = websocket
            self._close_handled = False
            # 启动消息处理循环（保存任务引用，关闭时可取消）
            self._message_task = asyncio.create_task(self._message_handler())

            # 启动连接监控
            self._start_connection_monitor()

            # 发送客户端hello消息
            hello_message = self._build_hello_message(
                version=1, transport="websocket", audio_config=self.audio_config
            )
            await self.send_text(json.dumps(hello_message))

            # 等待服务器hello响应
            try:
                await asyncio.wait_for(self.hello_received.wait(), timeout=10.0)
            except asyncio.TimeoutError:
                if generation != self._open_generation:
                    return False
                logger.error("等待服务器hello响应超时")
                await self.close_audio_channel()
                if self._on_network_error:
                    await self._on_network_error("等待响应超时")
                return False

            if (
                generation != self._open_generation
                or self._shutdown
                or self._close_handled
                or not self._is_connected()
            ):
                logger.warning("收到 hello 后 WebSocket 已关闭")
                if generation == self._open_generation:
                    await self.close_audio_channel()
                return False

            self.connected = True
            self._reconnect_attempts = 0  # 重置重连计数
            logger.info("已连接到WebSocket服务器")

            if self._on_connection_state_changed:
                self._on_connection_state_changed(True, "连接成功")

            return True

        except asyncio.CancelledError:
            # wait_for cancels this coroutine on the manager's deadline. Release
            # its reader, monitor and socket before acknowledging cancellation.
            if generation == self._open_generation:
                await self.close_audio_channel()
            raise
        except Exception as e:
            if generation != self._open_generation:
                logger.debug("忽略已关闭连接尝试的异常: %s", e)
                return False
            logger.error(f"WebSocket连接失败: {e}", exc_info=True)
            await self.close_audio_channel()
            if self._on_network_error:
                await self._on_network_error(f"无法连接服务: {str(e)}")
            return False

    # ============ 模板方法实现 ============

    def _is_connected(self) -> bool:
        """检查 WebSocket 连接是否存活."""
        if not self.websocket:
            return False
        return self.websocket.close_code is None

    async def _do_cleanup(self):
        """WebSocket 协议特定资源清理.

        清理消息处理任务、心跳任务、WebSocket 连接和心跳时间戳.
        不负责取消连接监控任务（基类 _handle_connection_loss 负责）.
        """
        task = self._message_task
        self._message_task = None
        await self._cancel_task(task, label="消息任务")

        # Drop the owned reference before awaiting close.
        self.session_id = ""
        websocket = self.websocket
        self.websocket = None
        if websocket and websocket.close_code is None:
            try:
                await websocket.close()
            except Exception as e:
                logger.error(f"关闭WebSocket连接时出错: {e}", exc_info=True)

    async def _handle_connection_loss(
        self, reason: str, *, clean: bool = False, error=None, websocket=None
    ):
        async with self._close_lock:
            if websocket is not None and websocket is not self.websocket:
                return
            if self._is_closing or self._close_handled:
                return
            self._close_handled = True
            websocket = self.websocket
            code = getattr(websocket, "close_code", None)
            close_reason = getattr(websocket, "close_reason", "") or ""
            if code is None and isinstance(error, websockets.ConnectionClosed):
                received = getattr(error, "rcvd", None)
                code = received.code if received is not None else 1006
                close_reason = received.reason if received is not None else ""
            # Only a known close status establishes a clean close. An iterator
            # ending without status remains a connection failure.
            if code is not None:
                clean = code in (1000, 1001, 1005)
            self._last_close = {
                "code": code,
                "reason": close_reason,
                "clean": clean,
                "local": False,
            }
            detail = f"{reason}; code={code}, reason={close_reason!r}"
            logger.log(
                logging.INFO if clean else logging.WARNING,
                "WebSocket 连接结束: %s, clean=%s, local=False",
                detail,
                clean,
            )
            await super()._handle_connection_loss(detail, clean=clean)

    def get_connection_info(self) -> dict:
        """获取 WSS 连接信息.

        Returns:
            dict: 包含连接状态、重连次数等信息的字典
        """
        info = super().get_connection_info()
        info.update(
            {
                "connected": self.connected,
                "websocket_closed": (
                    self.websocket.close_code is not None if self.websocket else True
                ),
                "websocket_url": self.WEBSOCKET_URL,
                "last_close": dict(self._last_close) if self._last_close else None,
            }
        )
        return info

    async def _dispatch_message(self, message) -> None:
        if isinstance(message, bytes):
            if self._on_incoming_audio:
                self._on_incoming_audio(message)
            return
        if not isinstance(message, str):
            return
        try:
            data = json.loads(message)
        except json.JSONDecodeError as e:
            logger.error(f"无效的JSON消息: {message}, 错误: {e}", exc_info=True)
            return
        if data.get("type") == "hello":
            await self._handle_server_hello(data)
        elif self._on_incoming_json:
            self._on_incoming_json(data)

    async def _message_handler(self):
        """
        处理接收到的WebSocket消息.
        """
        websocket = self.websocket
        try:
            async for message in websocket:
                if self._is_closing:
                    break
                try:
                    await self._dispatch_message(message)
                except Exception as e:
                    # 处理单个消息的错误，但继续处理其他消息
                    logger.error(f"处理消息时出错: {e}", exc_info=True)

        except asyncio.CancelledError:
            logger.debug("消息处理任务被取消")
            return
        except websockets.ConnectionClosed as e:
            await self._handle_connection_loss(
                "接收消息时连接关闭", error=e, websocket=websocket
            )
        except websockets.InvalidState as e:
            logger.error(f"WebSocket状态无效: {e}", exc_info=True)
            await self._handle_connection_loss("连接状态异常", websocket=websocket)
        except ConnectionResetError:
            logger.warning("连接被重置")
            await self._handle_connection_loss("连接被重置", websocket=websocket)
        except OSError as e:
            logger.error(f"网络I/O错误: {e}", exc_info=True)
            await self._handle_connection_loss("网络I/O错误", websocket=websocket)
        except Exception as e:
            logger.error(f"消息处理循环异常: {e}", exc_info=True)
            await self._handle_connection_loss(
                f"消息处理异常: {str(e)}", websocket=websocket
            )
        else:
            await self._handle_connection_loss("接收消息循环结束", websocket=websocket)

    async def send_audio(self, data: bytes) -> bool:
        """
        发送音频数据.
        """
        if not self.is_audio_channel_opened():
            return False

        websocket = self.websocket
        try:
            await websocket.send(data)
            return True
        except websockets.ConnectionClosed as e:
            await self._handle_connection_loss(
                "发送音频时连接关闭", error=e, websocket=websocket
            )
        except Exception as e:
            logger.error(f"发送音频数据失败: {e}", exc_info=True)
            # 不要在这里调用网络错误回调，让连接处理器处理
            await self._handle_connection_loss(
                f"发送音频异常: {str(e)}", websocket=websocket
            )

        return False

    async def send_text(self, message: str) -> bool:
        """
        发送文本消息.
        """
        if not self.websocket or self._is_closing:
            logger.warning("WebSocket未连接或正在关闭，无法发送消息")
            return False

        websocket = self.websocket
        try:
            close_code = websocket.close_code
        except Exception:
            close_code = None
        if close_code is not None:
            # 1000/1001/1005 视为正常关闭（服务端收回会话）
            clean = close_code in (1000, 1001, 1005)
            logger.log(
                logging.INFO if clean else logging.WARNING,
                f"WebSocket 已关闭 (code={close_code})，跳过发送文本",
            )
            if self.connected:
                await self._handle_connection_loss(
                    f"发送文本失败: 连接已关闭 {close_code}",
                    clean=clean,
                    websocket=websocket,
                )
            return False

        try:
            await websocket.send(message)
            return True
        except websockets.ConnectionClosed as e:
            if self.connected and not self._is_closing:
                await self._handle_connection_loss(
                    "发送文本时连接关闭", error=e, websocket=websocket
                )
        except Exception as e:
            logger.error(f"发送文本消息失败: {e}", exc_info=True)
            if self.connected and not self._is_closing:
                await self._handle_connection_loss(
                    f"发送文本异常: {str(e)}", websocket=websocket
                )
        return False

    def is_audio_channel_opened(self) -> bool:
        """检查音频通道是否打开.

        更准确地检查连接状态，包括WebSocket的实际状态
        """
        if not self.websocket or not self.connected or self._is_closing:
            return False

        # 检查WebSocket的实际状态
        try:
            return self.websocket.close_code is None
        except Exception:
            return False

    async def open_audio_channel(self) -> bool:
        """建立 WebSocket 连接.

        如果尚未连接,则创建新的 WebSocket 连接
        Returns:
            bool: 连接是否成功
        """
        if self._shutdown or self._is_closing:
            return False
        if not self.is_audio_channel_opened():
            return await self.connect()
        return True

    async def _handle_server_hello(self, data: dict):
        """
        处理服务器的 hello 消息.
        """
        try:
            # 验证传输方式
            transport = data.get("transport")
            if not transport or transport != "websocket":
                logger.error(f"不支持的传输方式: {transport}")
                return

            session_id = data.get("session_id")
            if isinstance(session_id, str):
                self.session_id = session_id

            # 设置 hello 接收事件
            self.hello_received.set()

            # 通知音频通道已打开
            if self._on_audio_channel_opened:
                await self._on_audio_channel_opened()

            logger.info("成功处理服务器 hello 消息")

        except Exception as e:
            logger.error(f"处理服务器 hello 消息时出错: {e}", exc_info=True)
            if self._on_network_error:
                await self._on_network_error(f"处理服务器响应失败: {str(e)}")

    async def shutdown(self):
        self._shutdown = True
        await super().shutdown()

    async def close_audio_channel(self):
        """
        关闭音频通道.
        """
        self._open_generation += 1
        async with self._close_lock:
            notify = not self._close_handled and (
                self.connected or self.websocket is not None
            )
            self._close_handled = True
            self._is_closing = True
            websocket = self.websocket
            try:
                self.connected = False
                await self._cancel_monitor_task()
                await self._do_cleanup()
                if notify:
                    code = getattr(websocket, "close_code", None)
                    reason = getattr(websocket, "close_reason", "") or ""
                    self._last_close = {
                        "code": code,
                        "reason": reason,
                        "clean": code in (1000, 1001, 1005),
                        "local": True,
                    }
                    logger.info("主动关闭 WebSocket: code=%s, reason=%r", code, reason)
                    if self._on_audio_channel_closed:
                        await self._on_audio_channel_closed()
            except Exception as e:
                logger.error(f"关闭音频通道失败: {e}", exc_info=True)
            finally:
                self._is_closing = False
