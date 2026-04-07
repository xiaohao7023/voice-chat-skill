"""
Voice Chat 工厂函数

简化 VoiceChat 的创建过程。
"""

import logging
from typing import Optional

from .config import VoiceChatConfig
from .voice_chat import VoiceChat
from .asr.tencent import TencentASR
from .llm.kimi import KimiStyleLLM
from .tts.edge import EdgeTTS

logger = logging.getLogger(__name__)


def create_voice_chat(
    config_path: Optional[str] = None,
    asr_provider: str = "tencent",
    llm_provider: str = "kimi",
    tts_provider: str = "edge",
    **kwargs
) -> VoiceChat:
    """
    创建 VoiceChat 实例的工厂函数。
    
    提供简单的接口快速创建语音对话实例。
    
    Args:
        config_path: 配置文件路径，None 使用默认配置
        asr_provider: ASR 提供者 ("tencent", "whisper")
        llm_provider: LLM 提供者 ("kimi", "openai", "minimax", "moonshot")
        tts_provider: TTS 提供者 ("edge", "tencent")
        **kwargs: 额外配置参数
        
    Returns:
        VoiceChat: 配置好的 VoiceChat 实例
        
    示例:
        >>> # 使用默认配置
        >>> chat = create_voice_chat()
        >>> 
        >>> # 使用配置文件
        >>> chat = create_voice_chat("config.yaml")
        >>> 
        >>> # 指定 Provider
        >>> chat = create_voice_chat(
        ...     asr_provider="tencent",
        ...     llm_provider="openai",
        ...     tts_provider="edge"
        ... )
    """
    # 加载配置
    if config_path:
        config = VoiceChatConfig.from_yaml(config_path)
    else:
        config = VoiceChatConfig()
    
    # 应用额外参数
    for key, value in kwargs.items():
        if hasattr(config.asr, key):
            setattr(config.asr, key, value)
        elif hasattr(config.llm, key):
            setattr(config.llm, key, value)
        elif hasattr(config.tts, key):
            setattr(config.tts, key, value)
    
    # 创建 VoiceChat
    chat = VoiceChat(config)
    
    # 注册 ASR
    if asr_provider == "tencent":
        chat.register_asr(TencentASR(config.asr.__dict__))
    else:
        raise ValueError(f"不支持的 ASR Provider: {asr_provider}")
    
    # 注册 LLM
    if llm_provider == "kimi":
        chat.register_llm(KimiStyleLLM(config.llm.__dict__))
    else:
        raise ValueError(f"不支持的 LLM Provider: {llm_provider}")
    
    # 注册 TTS
    if tts_provider == "edge":
        chat.register_tts(EdgeTTS(config.tts.__dict__))
    else:
        raise ValueError(f"不支持的 TTS Provider: {tts_provider}")
    
    logger.info(f"VoiceChat 创建完成 (ASR={asr_provider}, LLM={llm_provider}, TTS={tts_provider})")
    return chat
