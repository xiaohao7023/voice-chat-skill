# Voice Chat Skill

一个极简的语音对话 Skill，只需**腾讯云 ASR 密钥**和**大模型 API**即可使用。

## 特点

- 🎙️ **语音识别**: 腾讯云 ASR（中文效果好）
- 🤖 **AI 对话**: 支持 MiniMax、OpenAI、Moonshot 等任意 OpenAI 兼容接口
- 🔊 **语音合成**: Edge-TTS（免费）
- ⚡ **极简配置**: 只需 6 个参数

## 快速开始

### 1. 安装

```bash
pip install pyyaml numpy sounddevice soundfile edge-tts webrtcvad-wheels tencentcloud-sdk-python requests
```

### 2. 一行代码启动

**必需参数（6个）**：
- 腾讯云 ASR 密钥（3个）：`tencent_secret_id`, `tencent_secret_key`, `tencent_app_id`
- 大模型 API（3个）：`llm_api_key`, `llm_base_url`, `llm_model`

```python
from voice_chat.simple_chat import quick_chat

# 使用 MiniMax
quick_chat(
    tencent_secret_id="AKIDxxxxxxxxxxxxxxxx",
    tencent_secret_key="xxxxxxxxxxxxxxxxxxxx",
    tencent_app_id="125xxxxxxxx",
    llm_api_key="sk-xxxxxxxx",  # 大模型 API Key
    llm_base_url="https://api.minimaxi.com/anthropic/v1",  # API 地址
    llm_model="MiniMax-M2.7",  # 模型名称
)

# 或使用 OpenAI / Moonshot / DeepSeek 等兼容接口
quick_chat(
    tencent_secret_id="AKIDxxxxxxxxxxxxxxxx",
    tencent_secret_key="xxxxxxxxxxxxxxxxxxxx",
    tencent_app_id="125xxxxxxxx",
    llm_api_key="sk-xxxxxxxx",
    llm_base_url="https://api.openai.com/v1",
    llm_model="gpt-3.5-turbo",
)
```

## 使用方式

### 方式 1: 最简单（推荐）

```python
from voice_chat.simple_chat import quick_chat

quick_chat(
    # 腾讯云 ASR
    tencent_secret_id="your-secret-id",
    tencent_secret_key="your-secret-key", 
    tencent_app_id="your-app-id",
    # 大模型 API（支持 MiniMax、OpenAI、Moonshot 等任意 OpenAI 兼容接口）
    llm_api_key="sk-xxx",
    llm_base_url="https://api.minimaxi.com/anthropic/v1",
    llm_model="MiniMax-M2.7",
)
```

### 方式 2: 更多控制

```python
from voice_chat.simple_chat import VoiceChatSimple

chat = VoiceChatSimple(
    # 腾讯云 ASR（必需）
    tencent_secret_id="your-secret-id",
    tencent_secret_key="your-secret-key",
    tencent_app_id="your-app-id",
    # 大模型 API（必需）
    llm_api_key="sk-xxx",
    llm_base_url="https://api.minimaxi.com/anthropic/v1",
    llm_model="MiniMax-M2.7",
    # 可选：指定音频设备
    input_device="MacBook Pro麦克风",
    output_device="MacBook Pro扬声器",
)

chat.start()
```

### 方式 3: 支持的大模型 API

所有 **OpenAI 兼容接口** 都可以使用：

| 平台 | llm_base_url | llm_model |
|------|-------------|-----------|
| MiniMax | `https://api.minimaxi.com/anthropic/v1` | `MiniMax-M2.7` |
| OpenAI | `https://api.openai.com/v1` | `gpt-3.5-turbo` |
| Moonshot | `https://api.moonshot.cn/v1` | `moonshot-v1-8k` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` |

## 配置参数

| 参数 | 必需 | 说明 |
|-----|-----|-----|
| `tencent_secret_id` | ✅ | 腾讯云 SecretId |
| `tencent_secret_key` | ✅ | 腾讯云 SecretKey |
| `tencent_app_id` | ✅ | 腾讯云 AppId |
| `llm_api_key` | ✅ | 大模型 API Key |
| `llm_base_url` | ✅ | 大模型 API 基础 URL（如 MiniMax、OpenAI、Moonshot 等）|
| `llm_model` | ✅ | 模型名称（如 MiniMax-M2.7, gpt-3.5-turbo 等）|
| `input_device` | ❌ | 麦克风设备名称 |
| `output_device` | ❌ | 扬声器设备名称 |

## 获取腾讯云密钥

1. 登录 [腾讯云控制台](https://console.cloud.tencent.com/)
2. 进入 "访问管理" → "API 密钥管理"
3. 创建密钥，获取 SecretId 和 SecretKey
4. 进入 "语音识别" 服务，开通后获取 AppId

## 目录结构

```
skill/voice_chat/
├── SKILL.md              # 本文件
├── src/
│   ├── __init__.py       # 包入口
│   ├── simple_chat.py    # 简化版入口 ⭐
│   ├── config_simple.py  # 简化配置
│   ├── voice_chat.py     # 完整版主控
│   ├── config.py         # 完整配置
│   ├── factory.py        # 工厂函数
│   ├── asr/
│   │   ├── base.py       # ASR 基类
│   │   └── tencent.py    # 腾讯云 ASR
│   ├── llm/
│   │   ├── base.py       # LLM 基类
│   │   └── kimi.py       # Kimi 风格 LLM
│   └── tts/
│       ├── base.py       # TTS 基类
│       └── edge.py       # Edge TTS
└── examples/
    └── basic.py          # 基础示例
```

## 工作原理

```
你说的话 → 腾讯云 ASR → 识别文字
                          ↓
                   大模型 API
               （MiniMax/OpenAI 等）
                          ↓
                   Edge-TTS 合成
                          ↓
                   扬声器播放
```

## 故障排查

### 无法识别语音

1. 检查麦克风权限（系统设置 → 隐私 → 麦克风）
2. 检查腾讯云密钥是否正确
3. 检查网络连接

### 听不到声音

1. 检查扬声器音量
2. 检查输出设备设置

### LLM 无响应

1. 检查大模型 API Key 是否正确
2. 检查 llm_base_url 和 llm_model 是否填写正确
3. 检查网络连接

## 许可证

MIT License
