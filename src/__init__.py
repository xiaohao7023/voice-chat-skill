"""
Voice Chat Skill

极简的语音对话 Skill，只需 6 个参数即可启动完整的语音 AI 对话。

快速开始:
    >>> from voice_chat import quick_chat
    >>> quick_chat(
    ...     tencent_secret_id="AKIDxxx",
    ...     tencent_secret_key="xxx",
    ...     tencent_app_id="125xxx",
    ...     llm_api_key="sk-xxx",
    ...     llm_base_url="https://api.minimaxi.com/anthropic/v1",
    ...     llm_model="MiniMax-M2.7",
    ... )

更多控制:
    >>> from voice_chat import VoiceChatSimple
    >>> chat = VoiceChatSimple(
    ...     tencent_secret_id="AKIDxxx",
    ...     tencent_secret_key="xxx",
    ...     tencent_app_id="125xxx",
    ...     llm_api_key="sk-xxx",
    ...     llm_base_url="https://api.minimaxi.com/anthropic/v1",
    ...     llm_model="MiniMax-M2.7",
    ... )
    >>> chat.start()
"""

__version__ = "1.0.0"

# 简化版接口（推荐）
from .simple_chat import VoiceChatSimple, quick_chat
from .config_simple import SimpleVoiceConfig, create_config

# 完整版接口（高级用户）
from .voice_chat import VoiceChat
from .config import VoiceChatConfig

# Provider 基类（扩展用）
from .asr.base import ASRProvider
from .llm.base import LLMProvider
from .tts.base import TTSProvider

# 异常
from .exceptions import VoiceChatError

__all__ = [
    # 简化版
    "VoiceChatSimple",
    "quick_chat",
    "SimpleVoiceConfig",
    "create_config",
    # 完整版
    "VoiceChat",
    "VoiceChatConfig",
    # Provider
    "ASRProvider",
    "LLMProvider",
    "TTSProvider",
    # 异常
    "VoiceChatError",
]
