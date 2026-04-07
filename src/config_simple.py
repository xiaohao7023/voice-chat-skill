"""
简化版配置 - 只需 LLM API 和腾讯云 ASR 密钥
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class SimpleVoiceConfig:
    """
    简化版语音对话配置。
    
    只需配置:
    - 腾讯云 ASR 密钥（语音识别）
    - 大模型 API（AI 对话）
    
    TTS 使用免费的 Edge-TTS，无需配置。
    
    示例:
        >>> config = SimpleVoiceConfig(
        ...     tencent_secret_id="your-secret-id",
        ...     tencent_secret_key="your-secret-key",
        ...     tencent_app_id="your-app-id",
        ...     llm_provider="openai",
        ...     llm_api_key="sk-xxx",
        ...     llm_base_url="https://api.minimaxi.com/anthropic/v1",
        ...     llm_model="MiniMax-M2.7",
        ... )
    """
    
    # === 必需配置：腾讯云 ASR ===
    tencent_secret_id: str = ""
    tencent_secret_key: str = ""
    tencent_app_id: str = ""
    
    # === 必需配置：大模型 API ===
    # 支持任意 OpenAI 兼容接口（MiniMax、OpenAI、Moonshot、DeepSeek 等）
    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = ""
    
    # === 可选配置：音频设备 ===
    # 默认使用系统默认设备
    input_device: Optional[str] = None   # 如 "MacBook Pro麦克风"
    output_device: Optional[str] = None  # 如 "MacBook Pro扬声器"
    
    # === 可选配置：对话 ===
    greeting: str = "你好！我是AI助手，请对我说话~"
    enable_interrupt: bool = True
    
    @classmethod
    def from_env(cls) -> "SimpleVoiceConfig":
        """从环境变量加载配置"""
        return cls(
            tencent_secret_id=os.getenv("TENCENT_SECRET_ID", ""),
            tencent_secret_key=os.getenv("TENCENT_SECRET_KEY", ""),
            tencent_app_id=os.getenv("TENCENT_APP_ID", ""),
            llm_provider=os.getenv("LLM_PROVIDER", "openai"),
            llm_api_key=os.getenv("LLM_API_KEY", ""),
            llm_base_url=os.getenv("LLM_BASE_URL", ""),
            llm_model=os.getenv("LLM_MODEL", ""),
        )
    
    def validate(self) -> bool:
        """验证配置是否有效"""
        if not all([self.tencent_secret_id, self.tencent_secret_key, self.tencent_app_id]):
            raise ValueError("腾讯云 ASR 密钥未配置完整")
        if not all([self.llm_api_key, self.llm_base_url, self.llm_model]):
            raise ValueError("大模型 API 配置未配置完整（需要 llm_api_key, llm_base_url, llm_model）")
        return True


# 便捷函数
def create_config(
    tencent_secret_id: str,
    tencent_secret_key: str,
    tencent_app_id: str,
    llm_provider: str = "openai",
    llm_api_key: str = "",
    llm_base_url: str = "",
    llm_model: str = "",
) -> SimpleVoiceConfig:
    """
    快速创建配置。
    
    Args:
        tencent_secret_id: 腾讯云 SecretId（必需）
        tencent_secret_key: 腾讯云 SecretKey（必需）
        tencent_app_id: 腾讯云 AppId（必需）
        llm_provider: LLM 提供者 (默认 "openai")
        llm_api_key: 大模型 API Key（必需）
        llm_base_url: 大模型 API 基础 URL（必需）
        llm_model: 模型名称（必需）
        
    Returns:
        SimpleVoiceConfig: 配置对象
        
    示例:
        >>> config = create_config(
        ...     tencent_secret_id="AKIDxxx",
        ...     tencent_secret_key="xxx",
        ...     tencent_app_id="125xxx",
        ...     llm_provider="openai",
        ...     llm_api_key="sk-xxx",
        ...     llm_base_url="https://api.minimaxi.com/anthropic/v1",
        ...     llm_model="MiniMax-M2.7",
        ... )
    """
    return SimpleVoiceConfig(
        tencent_secret_id=tencent_secret_id,
        tencent_secret_key=tencent_secret_key,
        tencent_app_id=tencent_app_id,
        llm_provider=llm_provider,
        llm_api_key=llm_api_key,
        llm_base_url=llm_base_url,
        llm_model=llm_model,
    )
