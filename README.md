# py-xiaozhi

<p align="center" class="trendshift">
  <a href="https://trendshift.io/repositories/14130" target="_blank">
    <img src="https://trendshift.io/api/badge/repositories/14130" alt="Trendshift" style="width: 250px; height: 55px;" width="250" height="55"/>
  </a>
</p>
<p align="center">
  <a href="https://github.com/huangjunsen0406/py-xiaozhi/releases/latest">
    <img src="https://img.shields.io/github/v/release/huangjunsen0406/py-xiaozhi?style=flat-square&logo=github&color=blue" alt="Release"/>
  </a>
  <a href="https://opensource.org/licenses/MIT">
    <img src="https://img.shields.io/badge/License-MIT-green.svg?style=flat-square" alt="License: MIT"/>
  </a>
  <a href="https://github.com/huangjunsen0406/py-xiaozhi/stargazers">
    <img src="https://img.shields.io/github/stars/huangjunsen0406/py-xiaozhi?style=flat-square&logo=github" alt="Stars"/>
  </a>
  <a href="https://github.com/huangjunsen0406/py-xiaozhi/releases/latest">
    <img src="https://img.shields.io/github/downloads/huangjunsen0406/py-xiaozhi/total?style=flat-square&logo=github&color=52c41a1&maxAge=86400" alt="Download"/>
  </a>
  <a href="https://gitee.com/huang-jun-sen/py-xiaozhi">
    <img src="https://img.shields.io/badge/Gitee-FF5722?style=flat-square&logo=gitee" alt="Gitee"/>
  </a>
  <a href="https://huangjunsen0406.github.io/py-xiaozhi/guide/00_%E6%96%87%E6%A1%A3%E7%9B%AE%E5%BD%95.html">
    <img alt="Usage Docs" src="https://img.shields.io/badge/Usage Docs-View-blue?labelColor=2d2d2d" />
  </a>
  <a href="https://atomgit.com/huangjunsen0406/py-xiaozhi">
    <img src="./assets/AtomGit.svg" alt="AtomGit" height="20"/>
  </a>
</p>

English | [简体中文](README.zh.md)

## ❤️ Sponsors

> [Want to appear here?](mailto:95134130@qq.com)

<details open>
<summary>Click to collapse</summary>

<a href="https://www.dynadot.com/zh/market?utm_source=github&amp;utm_medium=display&amp;utm_campaign=dm&amp;drefid=5656">
  <img src="./assets/dynadot-logo.png" alt="Dynadot" width="220" />
</a>

Dynadot是ICANN认证，域名保有量全球前五的域名注册商，首屈一指的国际域名交易平台。为所有用户提供以域名为中心的域名注册，域名交易，域名管理，以及企业邮箱及建站服务。为所有用户提供多种域名优惠，并支持免费提交域名抢注需求。访问集合多种类，低佣金，可分期且无保留价格的[Dynadot域名市场](https://www.dynadot.com/zh/market?utm_source=github&utm_medium=display&utm_campaign=dm&drefid=5656)，找到与您最匹配的心仪域名。

---

<table>
  <tbody>
    <tr>
      <td><a href="https://factory.pub/register?aff=3rXc"><strong>Token能量站</strong></a></td>
      <td>Thanks to Token能量站 (Factory.pub) for sponsoring this project! Providing API relay for <strong>GPT, Grok, Claude</strong> and other major models — stable, reliable, and affordable. <strong><a href="https://factory.pub/register?aff=3rXc">Register here</a></strong></td>
    </tr>
    <tr>
      <td><a href="https://gitdo.net/"><strong>GitDo.net</strong></a></td>
      <td>Thanks to GitDo.net for sponsoring this project! GitDo.net is an AI API aggregation platform — one API Key for <strong>Claude, Gemini, GPT</strong> and other major models. Direct connection, no proxy needed, stable and efficient. An ideal choice for enterprise-grade AI programming. <strong><a href="https://gitdo.net/">Visit GitDo.net</a></strong></td>
    </tr>
  </tbody>
</table>

</details>

## About

py-xiaozhi is a lightweight, cross-platform multi-modal AI interaction framework built on Python's async architecture. It supports real-time voice streaming, vision-language tasks, and IoT device control. Deployable across Windows, macOS, Linux desktops, and ARM embedded platforms (Raspberry Pi, Horizon Robotics RDK, Jetson Nano), it bridges the gap between Large Language Models and physical hardware — out of the box.

> Evolved from the [xiaozhi-esp32](https://github.com/78/xiaozhi-esp32) firmware project ([Official Docs](https://docs.xiaozhi.me/en/)). Officially adopted by [D-Robotics (xiaozhi-in-rdk)](https://github.com/D-Robotics/xiaozhi-in-rdk) as an upstream dependency.

## Related Projects

- [xiaozhi-desktop](https://xiaozhi.junsen.online) — Electron desktop client with AEC echo cancellation, Live2D, floating window modes, and Windows / macOS installers

## Demo

- [Bilibili Demo Video](https://www.bilibili.com/video/BV1HmPjeSED2/#reply255921347937)

![Image](./documents/docs/guide/images/系统界面.png)

## Key Features

- **Real-time Voice AI** — Opus codec with auto frame detection (RFC 6716 TOC parsing), async streaming, sub-20ms latency
- **Multi-modal Vision** — Camera capture + vision-language model integration for image understanding and scene perception
- **MCP Tool & Plugin Ecosystem** — Modular JSON-RPC 2.0 tool server with built-in camera, screenshot, app management, weather, and volume tools; import external ZIP/folder plugins (music, radio, podcast, HA, etc.) right from Settings
- **Decoupled Media Foundation** — Source-agnostic `MediaPlayer` over `AudioMixer` + FFmpeg `AudioDecoder` with automatic TTS audio focus and built-in cross-platform WebRTC APM echo cancellation
- **Cross-platform Deployment** — Windows 10+ / macOS 10.15+ / Linux (x86_64 & ARM), optimized for Raspberry Pi and edge boards
- **Multiple UI Modes** — PySide6 + QML GUI / TUI / GPIO, adapting to desktop, headless server, and embedded environments
- **Multi-language UI (Hot-Switch)** — Built-in Simplified Chinese (`zh_CN`), English (`en_US`), Vietnamese (`vi_VN`), and Japanese (`ja_JP`) across GUI, TUI, and activation flows, with zero-restart live switching and `XIAOZHI_LANG` override
- **Offline Wake Word** — Sherpa-ONNX based on-device keyword spotting with custom wake word support
- **IoT & Embodied AI Ready** — GPIO interface for robotics control, hardware actuation, and sensor integration
- **WebSocket / MQTT** — Dual protocol communication with WSS/TLS encrypted transmission and auto-reconnection
- **Plugin Architecture** — Event-driven async design, clean dependency injection, extensible plugin system

## System Requirements

### Basic Requirements

- **Python Version**: 3.10 - 3.12
- **Operating System**: Windows 10+, macOS 10.15+, Linux
- **Audio Devices**: Microphone and speaker devices
- **Network Connection**: Stable internet connection (for AI services and online features)

### Recommended Configuration

- **Memory**: At least 4GB RAM (8GB+ recommended)
- **Processor**: Modern CPU with AVX instruction set support
- **Storage**: At least 2GB available disk space (for model files and cache)
- **Audio**: Audio devices supporting 16kHz sampling rate

### Optional Feature Requirements

- **Voice Wake-up**: Requires downloading Sherpa-ONNX speech recognition models
- **Camera Features**: Requires camera device and OpenCV support

## Read This First

- Carefully read [项目文档](https://huangjunsen0406.github.io/py-xiaozhi/) for startup tutorials and file descriptions
- The main branch has the latest code; manually reinstall pip dependencies after each update to ensure you have new dependencies

[Zero to Xiaozhi Client (Video Tutorial)](https://www.bilibili.com/video/BV1dWQhYEEmq/?vd_source=2065ec11f7577e7107a55bbdc3d12fce)

## Technical Architecture

### Core Architecture Design

- **Event-Driven Architecture**: Based on asyncio asynchronous event loop, supporting high-concurrency processing
- **Layered Design**: Clear separation of application layer, protocol layer, and UI layer
- **Dependency Injection**: Component lifecycle managed via bootstrap container
- **Plugin System**: Audio, UI, MCP tools and other components loaded via plugin system

### Device States

`StateManager` owns `IDLE`, `LISTENING`, `SPEAKING` and `NOTIFYING`;
`ConversationSession` coordinates transitions. A successful wake/button action enters
`LISTENING` after the protocol connects and accepts the listen request. TTS moves the
device to `SPEAKING`; once local playback drains, the session resumes `LISTENING` or
returns to `IDLE`. Server notifications play in `NOTIFYING` while otherwise idle,
then return to `IDLE`. Connection establishment belongs to the protocol lifecycle,
not a separate device state.

### Key Technical Components

- **Audio Processing**: Opus codec, real-time resampling
- **Speech Recognition**: Sherpa-ONNX offline models, wake word recognition
- **Protocol Communication**: WebSocket/MQTT dual protocol support, encrypted transmission, auto-reconnection
- **Configuration System**: Hierarchical configuration, dot notation access, dynamic updates

### Performance Optimization

- **Async First**: Full system asynchronous architecture, avoiding blocking operations
- **Memory Management**: Smart caching, garbage collection
- **Audio Optimization**: Low-latency streaming pipeline with multi-track `AudioMixer`, SoXR resampling, and built-in WebRTC APM AEC
- **Concurrency Control**: Task pool management, semaphore control, thread safety

### Security Mechanisms

- **Encrypted Communication**: WSS/TLS encryption, certificate verification
- **Device Authentication**: Dual protocol activation, device fingerprint recognition
- **Access Control**: Tool permission management, API access control
- **Error Isolation**: Exception isolation, fault recovery, graceful degradation

## Development Guide

### Project Structure

```
py-xiaozhi/
├── main.py                     # Application entry point
├── src/
│   ├── activation/             # Device activation
│   ├── audio_codecs/           # Audio codecs, multi-track AudioMixer, FFmpeg AudioDecoder
│   ├── audio_processing/       # Built-in WebRTC APM AEC & wake word detection
│   ├── bootstrap/              # Application bootstrap & dependency injection
│   ├── constants/              # Constants
│   ├── core/                   # Core infrastructure (event bus, state management, task management, etc.)
│   ├── i18n/                   # Pure-stdlib i18n engine & zh_CN / en_US / vi_VN / ja_JP locale catalogs
│   ├── logging/                # Logging subsystem
│   ├── mcp/                    # MCP tool system & external plugin host
│   │   ├── mcp_server.py       # MCP server
│   │   ├── plugins/            # External plugin loader, ZIP installer, subprocess RPC, MediaPlayerFacade
│   │   └── tools/              # Built-in tools (camera/screenshot/app/weather/volume/media)
│   ├── media/                  # Source-agnostic MediaPlayer & autonomous TTS Audio Focus
│   ├── notifications/          # One-way server notification playback & subtitles
│   ├── plugins/                # Plugin system (audio, UI, MCP, wake word, shortcuts)
│   ├── protocols/              # Communication protocols (WebSocket/MQTT)
│   ├── ui/                     # User interface
│   │   ├── gui/                # PySide6 + QML graphical interface
│   │   ├── tui/                # Textual full-screen terminal interface
│   │   └── gpio/               # GPIO embedded interface
│   └── utils/                  # Utility functions
├── libs/                       # Third-party native libraries
│   ├── libopus/                # Opus audio codec library
│   └── webrtc_apm/             # WebRTC audio processing module
├── models/                     # Wake word models
├── assets/                     # Static resources
├── scripts/                    # Auxiliary scripts
├── documents/                  # VitePress documentation site
├── pyproject.toml              # Project configuration
└── build.json                  # Build configuration
```

### Development Environment Setup

```bash
# Clone project
git clone https://github.com/huangjunsen0406/py-xiaozhi.git
cd py-xiaozhi

# Base install (GPIO mode on Linux)
uv sync                                    # Recommended (uv users)
# or: pip install -e .                    # pip users

# TUI mode (extra: Textual)
uv sync --extra tui
# or: pip install -e '.[tui]'

# GUI mode (extra: PySide6 + qasync)
uv sync --extra gui                        # Recommended (uv users)
# or: pip install -e '.[gui]'             # pip users

# Full development environment (GUI + TUI + test / packaging tools)
uv sync --extra gui --extra tui --group dev

# Code formatting
./format_code.sh

# Run program - GUI mode (default; requires gui extra)
python main.py

# Run program - TUI mode (requires tui extra)
python main.py --mode tui

# Specify communication protocol
python main.py --protocol websocket  # WebSocket (default)
python main.py --protocol mqtt       # MQTT protocol

# Override UI language (auto / zh_CN / en_US / vi_VN / ja_JP)
XIAOZHI_LANG=en_US python main.py
```

### Entry points and verification

Source checkouts, installed wheels and frozen builds share `src.cli.main(argv=None)`.
Importing the launcher does not parse arguments, initialize configuration/logging,
or load Qt/audio. `--help` and invalid arguments exit before runtime initialization.

```bash
# Installed command (GUI still needs the gui extra)
xiaozhi --mode tui
# Equivalent module entry point
python -m src --mode tui

# Full regression suite, including Qt model tests without a display
uv run --extra gui --extra tui python -m pytest -q -W error::RuntimeWarning

# Build sdist, then build the wheel from that sdist
uvx --from build pyproject-build
# Install the wheel into a temporary venv outside the checkout and verify it
python scripts/check_wheel.py dist/*.whl
```

The wheel contains assets, wake-word models and the supplied native libraries under
`src/_resources`; source and PyInstaller layouts keep their existing resource paths.
FFmpeg is resolved from the system PATH for wheel installs. The wheel check installs
only `platformdirs` alongside the wheel to verify entry points and resources; it does
not exercise audio hardware, GUI rendering or the full runtime dependency set.

PRs and branch pushes run Python tests on 3.10/3.12 and installed-wheel checks on
Linux, macOS and Windows. Lint gates critical syntax/undefined-name rules across the
project and all configured rules for the new entry-point/verification code. Existing
style warnings elsewhere remain a separate cleanup task.

### Core Development Patterns

- **Async First**: Use `async/await` syntax, avoid blocking operations
- **Error Handling**: Complete exception handling and logging
- **Configuration Management**: Use `ConfigManager` for unified configuration access
- **Test-Driven**: Write unit tests to ensure code quality

### Extension Development

- **Add MCP Tools**: Create new tool modules in `src/mcp/tools/` directory
- **Add Protocols**: Implement `Protocol` abstract base class
- **Add Plugins**: Extend the plugin system via `src/plugins/`

### State Transition Diagram

```text
IDLE -- wake/button + protocol ready --> LISTENING
LISTENING -- TTS starts --> SPEAKING
SPEAKING -- playback drained --> LISTENING (continue) / IDLE (finish)
IDLE -- server notification --> NOTIFYING -- playback drained --> IDLE
```

## Contributing

- Start with [CONTRIBUTING.md](./CONTRIBUTING.md) for the repository workflow
- Chinese version: [CONTRIBUTING_ZH.md](./CONTRIBUTING_ZH.md)
- Detailed docs: [Contribution Guide](https://huangjunsen0406.github.io/py-xiaozhi/en/contributing)

## Maintainer Workflow

- Triage incoming work as `bug`, `feature`, `docs`, `refactor`, or `maintenance`
- Prefer focused pull requests with clear validation steps and linked context
- Require docs updates when behavior, configuration, or public APIs change
- Merge after CI passes and review feedback is resolved
- Release through the normal release flow; merge does not imply immediate shipping

## Community and Support

### Thanks to the Following Open Source Contributors
>
> In no particular order

[Xiaoxia](https://github.com/78)
[zhh827](https://github.com/zhh827)
[SmartArduino-Li Honggang](https://github.com/SmartArduino)
[HonestQiao](https://github.com/HonestQiao)
[vonweller](https://github.com/vonweller)
[Sun Weigong](https://space.bilibili.com/416954647)
[isamu2025](https://github.com/isamu2025)
[Rain120](https://github.com/Rain120)
[kejily](https://github.com/kejily)
[Radio bilibili Jun](https://space.bilibili.com/119751)
[Cyber Intelligence](https://shop115087494.m.taobao.com/?refer=https%3A%2F%2Fm.tb.cn%2F&ut_sk=1.WMelxbgDQWkDAJ1Rq9Pn7DCD_21380790_1757337352472.Copy.shop&suid=0E25E948-651D-46E0-8E89-5C8CB03B4F56&shop_navi=shopindex&sourceType=shop&shareUniqueId=33038752403&un=d22c5ceda82844ab8bd7bab98ffeb263&share_crt_v=1&un_site=0&spm=a2159r.13376460.0.0&sp_tk=dkRKUjRKUWo2ZHY%3D&bc_fl_src=share-1041250486811064-2-1&cpp=1&shareurl=true&short_name=h.SaBKVHytsCKIPNS&bxsign=scdGtSe264e_qkFQBh0rXCkF-Mrb_s6t35EnpVBBU5dsrd-J24c-_rn_PhJiXRk0hg2hjGoAm0L7j2UQg27OIH_6gZkbhKDyLziD2cy4pDf8sC3KmqrF55TXP3USZaPTw_-&app=weixin)

## Project Statistics

[![Star History Chart](https://star-history.dera.page/svg?repos=huangjunsen0406/py-xiaozhi&type=Date)](https://star-history.dera.page/#huangjunsen0406/py-xiaozhi&Date)

## License

[MIT License](LICENSE)
