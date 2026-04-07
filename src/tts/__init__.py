"""
TTS (Text-to-Speech) 模块

语音合成提供者，将文本转换为语音。
"""

from .base import TTSProvider
from .edge import EdgeTTS

try:
    from .tencent import TencentTTS
except ImportError:
    TencentTTS = None

__all__ = ["TTSProvider", "EdgeTTS", "TencentTTS"]
