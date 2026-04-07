"""
LLM (Large Language Model) 模块

AI 对话提供者，生成文本回复。
"""

from .base import LLMProvider
from .kimi import KimiStyleLLM

try:
    from .openai import OpenAILLM
except ImportError:
    OpenAILLM = None

try:
    from .minimax import MiniMaxLLM
except ImportError:
    MiniMaxLLM = None

__all__ = ["LLMProvider", "KimiStyleLLM", "OpenAILLM", "MiniMaxLLM"]
