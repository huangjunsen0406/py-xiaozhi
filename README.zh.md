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
    <img alt="使用文档" src="https://img.shields.io/badge/使用文档-点击查看-blue?labelColor=2d2d2d" />
  </a>
  <a href="https://atomgit.com/huangjunsen0406/py-xiaozhi">
    <img src="./assets/AtomGit.svg" alt="AtomGit" height="20"/>
  </a>
</p>

简体中文 | [English](README.md)

## ❤️赞助商

> [想出现在这里？](mailto:95134130@qq.com)

<details open>
<summary>点击折叠</summary>

<a href="https://www.dynadot.com/zh/market?utm_source=github&amp;utm_medium=display&amp;utm_campaign=dm&amp;drefid=5656">
  <img src="./assets/dynadot-logo.png" alt="Dynadot" width="220" />
</a>

Dynadot是ICANN认证，域名保有量全球前五的域名注册商，首屈一指的国际域名交易平台。为所有用户提供以域名为中心的域名注册，域名交易，域名管理，以及企业邮箱及建站服务。为所有用户提供多种域名优惠，并支持免费提交域名抢注需求。访问集合多种类，低佣金，可分期且无保留价格的[Dynadot域名市场](https://www.dynadot.com/zh/market?utm_source=github&utm_medium=display&utm_campaign=dm&drefid=5656)，找到与您最匹配的心仪域名。

---

<table>
  <tbody>
    <tr>
      <td><a href="https://factory.pub/register?aff=3rXc"><strong>Token能量站</strong></a></td>
      <td>感谢 Token能量站 赞助了本项目！提供 <strong>GPT、Grok、Claude</strong> 等主流模型的 API 中转服务，稳定可靠，价格实惠。<strong><a href="https://factory.pub/register?aff=3rXc">点击注册</a></strong></td>
    </tr>
    <tr>
      <td><a href="https://gitdo.net/"><strong>GitDo.net</strong></a></td>
      <td>感谢 GitDo.net 赞助了本项目！GitDo.net 是一个 AI API 聚合中转平台，一个 API Key 即可调用 <strong>Claude、Gemini、GPT</strong> 等主流模型，国内直连、无需魔法、稳定高效，是企业级 AI 编程和应用的理想选择。<strong><a href="https://gitdo.net/">点击访问 GitDo.net</a></strong></td>
    </tr>
  </tbody>
</table>

</details>

## 项目简介

py-xiaozhi 是一个轻量级、跨平台的多模态 AI 交互主控框架，基于 Python 异步架构，支持实时语音、视觉识别和 IoT 设备控制。可部署于 Windows / macOS / Linux 桌面以及 Raspberry Pi、RDK 等 ARM 嵌入式平台，向下对接具身智能硬件，向上接入大语言模型，开箱即用。

> 本项目从 [xiaozhi-esp32](https://github.com/78/xiaozhi-esp32)（[官方文档](https://docs.xiaozhi.me/zh/)）移植演进而来，已被 [D-Robotics 官方生态 (xiaozhi-in-rdk)](https://github.com/D-Robotics/xiaozhi-in-rdk) 深度适配。

> **重要提示**
>
> - 请先阅读 [项目文档](https://huangjunsen0406.github.io/py-xiaozhi/)，启动教程和配置说明都在里面
> - main 是最新代码，每次更新后请重新安装 pip 依赖
> - **如果你已经基于本项目进行了二次开发，请不要直接合并最新代码**，新版本架构已大幅重构，强行合并会导致大量冲突。建议以旧版本为基础继续维护，或参考新架构重新适配
> - [从零开始使用小智客户端（视频教程）](https://www.bilibili.com/video/BV1dWQhYEEmq/)

## 演示

- [Bilibili 演示视频](https://www.bilibili.com/video/BV1HmPjeSED2/)

![系统界面](./documents/docs/guide/images/系统界面.png)

## 功能特点

- **AI 语音交互** — 语音输入与识别，自然流畅的对话体验
- **视觉多模态** — 图像识别和处理，理解图像内容
- **智能唤醒** — 多种唤醒词激活，免手动操作（可配置）
- **自动对话模式** — 连续对话，提升交互流畅度
- **MCP 工具与外挂生态** — 内置摄像头、截图、应用管理、天气查询、音量控制，并支持在设置页导入外部 ZIP/目录插件（音乐、电台、播客、HA 等）
- **通用媒体底座 & 内置 AEC** — `AudioMixer` + `AudioDecoder` + 无音源 `MediaPlayer` 三层解耦，内置三端 WebRTC APM 回声消除与自动 TTS 闪避
- **Opus 编解码** — 音频编解码和实时重采样
- **唤醒词检测** — 基于 Sherpa-ONNX 离线识别，支持多唤醒词和拼音匹配
- **多界面模式** — GUI（PySide6 + QML）/ TUI / GPIO，适应不同环境
- **多语言界面（免重启热切换）** — 内置简体中文（`zh_CN`）、English（`en_US`）、Tiếng Việt（`vi_VN`）、日本語（`ja_JP`），覆盖 GUI / TUI / 激活界面，支持设置页实时热切换与 `XIAOZHI_LANG` 环境变量覆盖
- **系统托盘 & 全局快捷键** — 后台运行，快捷操作
- **WebSocket / MQTT** — 双协议通信，支持 WSS 加密传输
- **设备激活** — v1/v2 双协议，自动验证码和设备指纹
- **跨平台** — Windows 10+ / macOS 10.15+ / Linux

## 相关项目

- [xiaozhi-desktop](https://xiaozhi.junsen.online) — Electron 桌面版，支持 AEC 回声消除、Live2D、悬浮窗等显示模式，提供 Windows / macOS 安装包

## 快速开始

**环境要求**：Python >= 3.10，麦克风和扬声器，稳定网络连接

```bash
# 克隆项目
git clone https://github.com/huangjunsen0406/py-xiaozhi.git
cd py-xiaozhi

# 基础安装（Linux GPIO 模式）
uv sync                        # 推荐
# 或: pip install -e .

# TUI 模式（额外安装 Textual）
uv sync --extra tui
# 或: pip install -e '.[tui]'

# GUI 模式（额外安装 PySide6 + qasync）
uv sync --extra gui            # 推荐
# 或: pip install -e '.[gui]'

# 完整开发环境（GUI + TUI + 测试/打包工具）
uv sync --extra gui --extra tui --group dev

# 运行
python main.py                 # GUI 模式（默认）
python main.py --mode tui      # TUI 模式
python main.py --protocol mqtt # MQTT 协议
XIAOZHI_LANG=en_US python main.py # 指定界面语言（auto/zh_CN/en_US/vi_VN/ja_JP）
```

## 项目结构

```
py-xiaozhi/
├── main.py                     # 应用程序主入口
├── src/
│   ├── bootstrap/              # 应用引导与依赖注入
│   ├── core/                   # 核心基础设施（事件总线、状态管理等）
│   ├── i18n/                   # 纯标准库多语言引擎与中/英/越/日语言包
│   ├── plugins/                # 插件系统（音频、UI、MCP、唤醒词、快捷键）
│   ├── protocols/              # 通信协议（WebSocket / MQTT）
│   ├── audio_codecs/           # 音频编解码、多轨 AudioMixer、通用 AudioDecoder
│   ├── audio_processing/       # 内置 WebRTC APM 回声消除与唤醒词检测
│   ├── activation/             # 设备激活
│   ├── media/                  # 无音源通用 MediaPlayer 与自主 TTS Audio Focus
│   ├── notifications/          # 服务端单向通知流式播报与字幕同步
│   ├── mcp/                    # MCP 工具系统与外挂插件宿主
│   │   ├── plugins/            # 外挂插件加载器、ZIP 安装器、子进程 RPC、MediaPlayerFacade
│   │   └── tools/              # 内置工具（camera/screenshot/app/weather/volume/media）
│   ├── ui/                     # 用户界面
│   │   ├── gui/                # PySide6 + QML 图形界面
│   │   ├── tui/                # Textual 全屏终端界面
│   │   └── gpio/               # GPIO 嵌入式界面
│   └── utils/                  # 工具函数
├── libs/                       # 第三方原生库（libopus / webrtc_apm）
├── models/                     # 语音唤醒模型
├── documents/                  # VitePress 文档站
└── pyproject.toml              # 项目配置
```

## 状态流转

设备状态由 `StateManager` 管理，会话动作由 `ConversationSession` 协调。以下展示主要流转；连接建立由协议层负责，不是独立的设备状态。

```text
IDLE -- 唤醒/按钮，连接及 listen 请求成功 --> LISTENING
LISTENING -- 收到 TTS 开始 --> SPEAKING
SPEAKING -- 播放完成，继续对话 --> LISTENING
SPEAKING -- 播放完成，不继续对话 --> IDLE
LISTENING -- 停止/中断 --> IDLE
IDLE -- 收到服务端通知 --> NOTIFYING
NOTIFYING -- 通知结束/取消 --> IDLE
```

`NOTIFYING` 表示播放服务端单向通知；唤醒或用户操作可以取消通知并进入对话流程。

## 参与贡献

- 仓库贡献入口请先阅读 [CONTRIBUTING.md](./CONTRIBUTING.md)
- 中文版本请查看 [CONTRIBUTING_ZH.md](./CONTRIBUTING_ZH.md)
- 详细文档请查看 [贡献指南](https://huangjunsen0406.github.io/py-xiaozhi/contributing)

## Maintainer Workflow

- 先将新提交归类为 `bug`、`feature`、`docs`、`refactor` 或 `maintenance`
- 优先审核范围清晰、验证步骤明确、上下文完整的 Pull Request
- 影响行为、配置或公共接口的改动需要同步更新文档
- 在 CI 通过且审核意见处理完成后再合并
- 合并后按正常发布流程进入版本，不承诺立即发布

## 感谢

> 排名不分前后

[Xiaoxia](https://github.com/78)
[zhh827](https://github.com/zhh827)
[四博智联-李洪刚](https://github.com/SmartArduino)
[HonestQiao](https://github.com/HonestQiao)
[vonweller](https://github.com/vonweller)
[孙卫公](https://space.bilibili.com/416954647)
[isamu2025](https://github.com/isamu2025)
[Rain120](https://github.com/Rain120)
[kejily](https://github.com/kejily)
[电波bilibili君](https://space.bilibili.com/119751)
[赛搏智能](https://shop115087494.m.taobao.com/?refer=https%3A%2F%2Fm.tb.cn%2F)

## 项目统计

[![Star History Chart](https://star-history.dera.page/svg?repos=huangjunsen0406/py-xiaozhi&type=Date)](https://star-history.dera.page/#huangjunsen0406/py-xiaozhi&Date)

## 许可证

[MIT License](LICENSE)
