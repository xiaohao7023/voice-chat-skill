# Voice Chat Skill

一个极简的语音对话 Python 包，只需 6 个参数即可启动完整的语音 AI 对话系统。

```
你说的话 → 腾讯云 ASR 语音识别 → 大模型 API → Edge-TTS 语音合成 → 扬声器播放
```

## 特点

- 🎙️ **语音识别**: 腾讯云 ASR（中文识别效果好）
- 🤖 **AI 对话**: 支持 MiniMax、OpenAI、Moonshot 等任意 OpenAI 兼容接口
- 🔊 **语音合成**: Edge-TTS（免费、中文语音自然）
- ⚡ **极简配置**: 只需 6 个参数

## 快速开始

### 安装

```bash
pip install pyyaml numpy sounddevice soundfile edge-tts webrtcvad-wheels tencentcloud-sdk-python requests
```

### 一行代码启动

```python
from voice_chat import quick_chat

quick_chat(
    # 腾讯云 ASR（3个）
    tencent_secret_id="AKIDxxxxxxxxxxxxxxxx",
    tencent_secret_key="xxxxxxxxxxxxxxxxxxxx",
    tencent_app_id="125xxxxxxxx",
    # 大模型 API（3个）
    llm_api_key="sk-xxxxxxxx",
    llm_base_url="https://api.minimaxi.com/anthropic/v1",
    llm_model="MiniMax-M2.7",
)
```

## 必需参数

| 参数 | 说明 | 获取方式 |
|------|------|----------|
| `tencent_secret_id` | 腾讯云 SecretId | [腾讯云控制台](https://console.cloud.tencent.com/) → 访问管理 → API 密钥管理 |
| `tencent_secret_key` | 腾讯云 SecretKey | 同上 |
| `tencent_app_id` | 腾讯云 AppId | 语音识别服务页面 |
| `llm_api_key` | 大模型 API Key | 对应平台官网 |
| `llm_base_url` | API 基础 URL | 见下方支持的 API |
| `llm_model` | 模型名称 | 见下方支持的 API |

## 支持的 API 平台

| 平台 | llm_base_url | llm_model |
|------|--------------|-----------|
| **MiniMax** | `https://api.minimaxi.com/anthropic/v1` | `MiniMax-M2.7` |
| **OpenAI** | `https://api.openai.com/v1` | `gpt-3.5-turbo` |
| **Moonshot** | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |
| **DeepSeek** | `https://api.deepseek.com/v1` | `deepseek-chat` |
| **其他** | 任意 OpenAI 兼容接口 | 对应模型名称 |

## 更多示例

### 使用 OpenAI

```python
from voice_chat import quick_chat

quick_chat(
    tencent_secret_id="AKIDxxx",
    tencent_secret_key="xxx",
    tencent_app_id="125xxx",
    llm_api_key="sk-xxx",
    llm_base_url="https://api.openai.com/v1",
    llm_model="gpt-3.5-turbo",
)
```

### 使用 Moonshot

```python
quick_chat(
    tencent_secret_id="AKIDxxx",
    tencent_secret_key="xxx",
    tencent_app_id="125xxx",
    llm_api_key="sk-xxx",
    llm_base_url="https://api.moonshot.cn/v1",
    llm_model="moonshot-v1-8k",
)
```

### 进阶用法

```python
from voice_chat import VoiceChatSimple

chat = VoiceChatSimple(
    tencent_secret_id="your-secret-id",
    tencent_secret_key="your-secret-key",
    tencent_app_id="your-app-id",
    llm_api_key="sk-xxx",
    llm_base_url="https://api.minimaxi.com/anthropic/v1",
    llm_model="MiniMax-M2.7",
    input_device="MacBook Pro麦克风",
    output_device="MacBook Pro扬声器",
)

chat.start()
```

## 项目结构

```
voice_chat/
├── src/
│   ├── __init__.py
│   ├── simple_chat.py    # 简化版入口
│   ├── voice_chat.py     # 完整版主控
│   ├── config_simple.py  # 简化配置
│   ├── asr/
│   │   └── tencent.py    # 腾讯云 ASR
│   ├── llm/
│   │   └── minimax.py    # OpenAI 兼容接口
│   └── tts/
│       └── edge.py       # Edge TTS
├── examples/
│   └── basic.py
├── README.md
└── LICENSE
```

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 无法识别语音 | 检查麦克风权限、腾讯云密钥、网络连接 |
| 听不到声音 | 检查扬声器音量、输出设备设置 |
| LLM 无响应 | 检查 API Key、base_url、model 是否正确 |

## 系统要求

- Python 3.8+
- 麦克风
- 扬声器

## 许可证

MIT License
