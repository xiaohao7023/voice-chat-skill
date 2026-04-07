"""
ASR (Automatic Speech Recognition) 模块

语音识别提供者，将语音转换为文本。
"""

from .base import ASRProvider
from .tencent import TencentASR

try:
    from .whisper import WhisperASR
except ImportError:
    WhisperASR = None

__all__ = ["ASRProvider", "TencentASR", "WhisperASR"]
