"""
Voice Chat Skill 异常定义
"""


class VoiceChatError(Exception):
    """Voice Chat 基础异常"""
    pass


class ASRError(VoiceChatError):
    """ASR 相关异常"""
    pass


class LLMError(VoiceChatError):
    """LLM 相关异常"""
    pass


class TTSError(VoiceChatError):
    """TTS 相关异常"""
    pass


class ConfigError(VoiceChatError):
    """配置相关异常"""
    pass


class ProviderNotFoundError(VoiceChatError):
    """Provider 未找到异常"""
    pass
