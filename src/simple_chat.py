"""
简化版语音对话 - 一行代码启动

只需腾讯云 ASR 密钥，即可启动语音对话。

示例:
    >>> from voice_chat.simple_chat import VoiceChatSimple
    >>> 
    >>> chat = VoiceChatSimple(
    ...     tencent_secret_id="your-secret-id",
    ...     tencent_secret_key="your-secret-key",
    ...     tencent_app_id="your-app-id",
    ... )
    >>> chat.start()
"""

import logging
from typing import Optional

try:
    from .voice_chat import VoiceChat
    from .config_simple import SimpleVoiceConfig, create_config
    from .asr.tencent import TencentASR
    from .llm.minimax import MiniMaxLLM
    from .tts.edge import EdgeTTS
except ImportError:
    from voice_chat import VoiceChat
    from config_simple import SimpleVoiceConfig, create_config
    from asr.tencent import TencentASR
    from llm.minimax import MiniMaxLLM
    from tts.edge import EdgeTTS

logger = logging.getLogger(__name__)


class VoiceChatSimple:
    """
    简化版语音对话类。
    
    只需腾讯云 ASR 密钥即可使用，TTS 使用免费 Edge-TTS，
    LLM 默认使用本地 Kimi 风格回复。
    
    示例:
        >>> # 基础使用
        >>> chat = VoiceChatSimple(
        ...     tencent_secret_id="AKIDxxx",
        ...     tencent_secret_key="xxx",
        ...     tencent_app_id="125xxx",
        ... )
        >>> chat.start()
        
        >>> # 使用云端 LLM
        >>> chat = VoiceChatSimple(
        ...     tencent_secret_id="AKIDxxx",
        ...     tencent_secret_key="xxx",
        ...     tencent_app_id="125xxx",
        ...     llm_provider="openai",
        ...     llm_api_key="sk-xxx",
        ... )
    """
    
    def __init__(
        self,
        tencent_secret_id: str,
        tencent_secret_key: str,
        tencent_app_id: str,
        llm_api_key: str,
        llm_base_url: str,
        llm_model: str,
        input_device: Optional[str] = None,
        output_device: Optional[str] = None,
    ):
        """
        初始化简化版语音对话。
        
        Args:
            tencent_secret_id: 腾讯云 SecretId（必需）
            tencent_secret_key: 腾讯云 SecretKey（必需）
            tencent_app_id: 腾讯云 AppId（必需）
            llm_api_key: 大模型 API Key（必需）
            llm_base_url: 大模型 API 基础 URL（必需，如 https://api.minimaxi.com/anthropic/v1）
            llm_model: 模型名称（必需，如 MiniMax-M2.7）
            input_device: 输入设备名称（如 "MacBook Pro麦克风"）
            output_device: 输出设备名称（如 "MacBook Pro扬声器"）
        """
        self.config = create_config(
            tencent_secret_id=tencent_secret_id,
            tencent_secret_key=tencent_secret_key,
            tencent_app_id=tencent_app_id,
            llm_provider="openai",
            llm_api_key=llm_api_key,
            llm_base_url=llm_base_url,
            llm_model=llm_model,
        )
        
        if input_device:
            self.config.input_device = input_device
        if output_device:
            self.config.output_device = output_device
        
        # 创建 VoiceChat
        config_full = self._to_full_config()
        self.chat = VoiceChat(config_full)
        
        # 注册 Providers
        self._register_providers()
        
        logger.info("VoiceChatSimple 初始化完成")
    
    def _to_full_config(self):
        """转换为完整配置"""
        try:
            from .config import VoiceChatConfig, ASRConfig, LLMConfig, TTSConfig, ConversationConfig
        except ImportError:
            from config import VoiceChatConfig, ASRConfig, LLMConfig, TTSConfig, ConversationConfig
        
        return VoiceChatConfig(
            asr=ASRConfig(
                provider="tencent",
                secret_id=self.config.tencent_secret_id,
                secret_key=self.config.tencent_secret_key,
                app_id=self.config.tencent_app_id,
                device=self.config.input_device,
            ),
            llm=LLMConfig(
                provider=self.config.llm_provider,
                api_key=self.config.llm_api_key or "",
                base_url=self.config.llm_base_url or "",
                model=self.config.llm_model,
            ),
            tts=TTSConfig(
                provider="edge",
                device=self.config.output_device,
            ),
            conversation=ConversationConfig(
                greeting=self.config.greeting,
                enable_interrupt=self.config.enable_interrupt,
            ),
        )
    
    def _register_providers(self):
        """注册 Providers"""
        # ASR
        asr_config = {
            "secret_id": self.config.tencent_secret_id,
            "secret_key": self.config.tencent_secret_key,
            "app_id": self.config.tencent_app_id,
            "device": self.config.input_device,
        }
        self.chat.register_asr(TencentASR(asr_config))
        
        # LLM（使用 OpenAI 兼容接口）
        llm_config = {
            "api_key": self.config.llm_api_key,
            "base_url": self.config.llm_base_url,
            "model": self.config.llm_model,
        }
        self.chat.register_llm(MiniMaxLLM(llm_config))
        
        # TTS
        tts_config = {"device": self.config.output_device}
        self.chat.register_tts(EdgeTTS(tts_config))
    
    def start(self) -> None:
        """开始语音对话"""
        print("\n" + "=" * 50)
        print("🎙️  语音对话已启动")
        print("=" * 50)
        print()
        print("试着说这些：")
        print('  "你好" / "你叫什么名字"')
        print('  "讲个笑话"')
        print('  "再见"')
        print()
        print("按 Ctrl+C 结束")
        print("=" * 50 + "\n")
        
        self.chat.start()
    
    def stop(self) -> None:
        """停止语音对话"""
        self.chat.stop()


# 便捷函数
def quick_chat(
    tencent_secret_id: str,
    tencent_secret_key: str,
    tencent_app_id: str,
    llm_api_key: str,
    llm_base_url: str,
    llm_model: str,
) -> None:
    """
    快速启动语音对话（一行代码）。
    
    Args:
        tencent_secret_id: 腾讯云 SecretId（必需）
        tencent_secret_key: 腾讯云 SecretKey（必需）
        tencent_app_id: 腾讯云 AppId（必需）
        llm_api_key: 大模型 API Key（必需）
        llm_base_url: 大模型 API 基础 URL（必需，如 https://api.minimaxi.com/anthropic/v1）
        llm_model: 模型名称（必需，如 MiniMax-M2.7）
        
    示例:
        >>> # 使用 MiniMax
        >>> quick_chat(
        ...     "AKIDxxx", "xxx", "125xxx",
        ...     llm_api_key="sk-cp-xxx",
        ...     llm_base_url="https://api.minimaxi.com/anthropic/v1",
        ...     llm_model="MiniMax-M2.7",
        ... )
        
        >>> # 使用 OpenAI / Moonshot 等其他兼容 API
        >>> quick_chat(
        ...     "AKIDxxx", "xxx", "125xxx",
        ...     llm_api_key="sk-xxx",
        ...     llm_base_url="https://api.openai.com/v1",
        ...     llm_model="gpt-3.5-turbo",
        ... )
    """
    chat = VoiceChatSimple(
        tencent_secret_id=tencent_secret_id,
        tencent_secret_key=tencent_secret_key,
        tencent_app_id=tencent_app_id,
        llm_api_key=llm_api_key,
        llm_base_url=llm_base_url,
        llm_model=llm_model,
    )
    chat.start()
