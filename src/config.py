"""
Voice Chat 配置管理
"""

import os
import yaml
from dataclasses import dataclass, field
from typing import Dict, Any, Optional


@dataclass
class ASRConfig:
    """ASR 配置"""
    provider: str = "tencent"
    device: Optional[str] = None
    use_vad: bool = True
    vad_aggressiveness: int = 2
    silence_timeout: float = 1.5
    min_speech_duration: float = 0.5
    sample_rate: int = 16000
    # 腾讯云特定配置
    secret_id: Optional[str] = None
    secret_key: Optional[str] = None
    app_id: Optional[str] = None


@dataclass
class LLMConfig:
    """LLM 配置"""
    provider: str = "kimi"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: str = "gpt-3.5-turbo"
    system_prompt: str = "你是一个友好的AI助手，请用简洁的口语化方式回复，每次回复不超过50字。"
    temperature: float = 0.7
    max_tokens: int = 150


@dataclass
class TTSConfig:
    """TTS 配置"""
    provider: str = "edge"
    device: Optional[str] = None
    voice: str = "zh-CN-XiaoxiaoNeural"
    playback_method: str = "auto"  # auto, afplay, sounddevice
    output_path: str = "./output_tts.wav"


@dataclass
class ConversationConfig:
    """对话配置"""
    greeting: Optional[str] = "你好！我是AI助手，请对我说话~"
    goodbye: Optional[str] = "再见！期待下次和你聊天~"
    max_history: int = 10
    enable_interrupt: bool = True


@dataclass
class VoiceChatConfig:
    """Voice Chat 总配置"""
    asr: ASRConfig = field(default_factory=ASRConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    tts: TTSConfig = field(default_factory=TTSConfig)
    conversation: ConversationConfig = field(default_factory=ConversationConfig)

    @classmethod
    def from_yaml(cls, path: str) -> "VoiceChatConfig":
        """从 YAML 文件加载配置"""
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        # 支持嵌套配置结构
        if "voice_chat" in data:
            data = data["voice_chat"]
        
        return cls(
            asr=ASRConfig(**data.get("asr", {})),
            llm=LLMConfig(**data.get("llm", {})),
            tts=TTSConfig(**data.get("tts", {})),
            conversation=ConversationConfig(**data.get("conversation", {}))
        )
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VoiceChatConfig":
        """从字典加载配置"""
        if "voice_chat" in data:
            data = data["voice_chat"]
        
        return cls(
            asr=ASRConfig(**data.get("asr", {})),
            llm=LLMConfig(**data.get("llm", {})),
            tts=TTSConfig(**data.get("tts", {})),
            conversation=ConversationConfig(**data.get("conversation", {}))
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "asr": self.asr.__dict__,
            "llm": self.llm.__dict__,
            "tts": self.tts.__dict__,
            "conversation": self.conversation.__dict__,
        }
    
    def to_yaml(self, path: str) -> None:
        """保存为 YAML 文件"""
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump({"voice_chat": self.to_dict()}, f, allow_unicode=True)
