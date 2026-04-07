"""
Voice Chat 主控类

协调 ASR、LLM、TTS 的交互，提供完整的语音对话能力。
"""

import logging
import queue
import threading
import time
from typing import Callable, Dict, List, Optional, Any

try:
    from .config import VoiceChatConfig
    from .asr.base import ASRProvider
    from .llm.base import LLMProvider
    from .tts.base import TTSProvider
    from .exceptions import VoiceChatError, ProviderNotFoundError
except ImportError:
    from config import VoiceChatConfig
    from asr.base import ASRProvider
    from llm.base import LLMProvider
    from tts.base import TTSProvider
    from exceptions import VoiceChatError, ProviderNotFoundError

logger = logging.getLogger(__name__)


class VoiceChat:
    """
    Voice Chat 主控类。
    
    协调 ASR、LLM、TTS 三个组件，实现完整的语音对话流程。
    
    示例:
        >>> from voice_chat import VoiceChat, VoiceChatConfig
        >>> config = VoiceChatConfig.from_yaml("config.yaml")
        >>> chat = VoiceChat(config)
        >>> chat.start()
    
    事件:
        - on_speech: 用户说话时触发，参数: (text: str)
        - on_thinking: AI 思考时触发
        - on_reply: AI 回复时触发，参数: (text: str)
        - on_interrupt: 用户打断时触发
        - on_error: 错误时触发，参数: (error: Exception)
    """
    
    def __init__(self, config: VoiceChatConfig):
        """
        初始化 VoiceChat。
        
        Args:
            config: VoiceChatConfig 配置对象
        """
        self.config = config
        
        # 组件
        self._asr: Optional[ASRProvider] = None
        self._llm: Optional[LLMProvider] = None
        self._tts: Optional[TTSProvider] = None
        
        # 状态
        self._is_running = False
        self._is_ai_speaking = False
        self._conversation_history: List[Dict[str, str]] = []
        self._message_queue: queue.Queue = queue.Queue()
        
        # 事件回调
        self._callbacks: Dict[str, List[Callable]] = {
            "on_speech": [],
            "on_thinking": [],
            "on_reply": [],
            "on_interrupt": [],
            "on_error": [],
        }
        
        # 打断控制
        self._interrupt_event = threading.Event()
        
        logger.info("VoiceChat 初始化完成")
    
    def register_asr(self, provider: ASRProvider) -> "VoiceChat":
        """
        注册 ASR Provider。
        
        Args:
            provider: ASRProvider 实例
            
        Returns:
            VoiceChat: self，支持链式调用
        """
        self._asr = provider
        logger.info(f"注册 ASR: {provider.__class__.__name__}")
        return self
    
    def register_llm(self, provider: LLMProvider) -> "VoiceChat":
        """
        注册 LLM Provider。
        
        Args:
            provider: LLMProvider 实例
            
        Returns:
            VoiceChat: self，支持链式调用
        """
        self._llm = provider
        logger.info(f"注册 LLM: {provider.__class__.__name__}")
        return self
    
    def register_tts(self, provider: TTSProvider) -> "VoiceChat":
        """
        注册 TTS Provider。
        
        Args:
            provider: TTSProvider 实例
            
        Returns:
            VoiceChat: self，支持链式调用
        """
        self._tts = provider
        logger.info(f"注册 TTS: {provider.__class__.__name__}")
        return self
    
    def register_callback(self, event: str, handler: Callable) -> "VoiceChat":
        """
        注册事件回调。
        
        Args:
            event: 事件类型 ("on_speech", "on_thinking", "on_reply", "on_interrupt", "on_error")
            handler: 回调函数
            
        Returns:
            VoiceChat: self，支持链式调用
            
        Raises:
            ValueError: 事件类型无效时抛出
        """
        if event not in self._callbacks:
            raise ValueError(f"无效的事件类型: {event}")
        self._callbacks[event].append(handler)
        return self
    
    def _emit(self, event: str, *args, **kwargs) -> None:
        """触发事件"""
        for handler in self._callbacks.get(event, []):
            try:
                handler(*args, **kwargs)
            except Exception as e:
                logger.error(f"事件处理错误: {e}")
    
    def _on_speech_recognized(self, text: str) -> None:
        """ASR 识别回调"""
        if text.strip():
            logger.debug(f"识别到: {text}")
            self._emit("on_speech", text)
            self._message_queue.put(("user", text))
    
    def _process_message(self, text: str) -> None:
        """处理用户消息"""
        try:
            # 检查打断
            if self._is_ai_speaking and self.config.conversation.enable_interrupt:
                logger.debug("用户打断")
                self._interrupt_event.set()
                if self._tts:
                    self._tts.stop()
                self._is_ai_speaking = False
                self._emit("on_interrupt")
            
            # 添加到历史
            self._conversation_history.append({"role": "user", "content": text})
            
            # 限制历史长度
            max_history = self.config.conversation.max_history
            if len(self._conversation_history) > max_history * 2:
                self._conversation_history = self._conversation_history[-max_history * 2:]
            
            # 生成回复
            if self._llm:
                self._emit("on_thinking")
                reply = self._llm.generate(self._conversation_history)
                
                if reply:
                    self._conversation_history.append({"role": "assistant", "content": reply})
                    self._emit("on_reply", reply)
                    
                    # 播放回复
                    if self._tts:
                        self._is_ai_speaking = True
                        self._interrupt_event.clear()
                        self._tts.speak(reply, block=True)
                        self._is_ai_speaking = False
                        
        except Exception as e:
            logger.error(f"处理消息错误: {e}")
            self._emit("on_error", e)
    
    def start(self) -> None:
        """
        开始语音对话。
        
        阻塞方法，直到调用 stop() 或发生错误。
        
        Raises:
            VoiceChatError: 启动失败时抛出
        """
        # 检查组件
        if not self._asr:
            raise VoiceChatError("ASR Provider 未注册")
        if not self._llm:
            raise VoiceChatError("LLM Provider 未注册")
        if not self._tts:
            raise VoiceChatError("TTS Provider 未注册")
        
        # 检查可用性
        if not self._asr.is_available():
            raise VoiceChatError("ASR 不可用")
        if not self._llm.is_available():
            raise VoiceChatError("LLM 不可用")
        if not self._tts.is_available():
            raise VoiceChatError("TTS 不可用")
        
        logger.info("开始语音对话")
        self._is_running = True
        
        try:
            # 播放问候语
            if self.config.conversation.greeting:
                self._tts.speak(self.config.conversation.greeting, block=True)
            
            # 启动 ASR
            self._asr.start(self._on_speech_recognized)
            
            # 主循环
            while self._is_running:
                try:
                    msg_type, text = self._message_queue.get(timeout=0.1)
                    if msg_type == "user":
                        self._process_message(text)
                except queue.Empty:
                    continue
                    
        except KeyboardInterrupt:
            logger.info("收到中断信号")
        finally:
            self.stop()
    
    def stop(self) -> None:
        """停止语音对话"""
        if not self._is_running:
            return
        
        logger.info("停止语音对话")
        self._is_running = False
        
        # 停止 ASR
        if self._asr:
            try:
                self._asr.stop()
            except Exception as e:
                logger.error(f"停止 ASR 错误: {e}")
        
        # 停止 TTS
        if self._tts:
            try:
                self._tts.stop()
            except Exception as e:
                logger.error(f"停止 TTS 错误: {e}")
        
        # 播放告别语
        if self._tts and self.config.conversation.goodbye:
            try:
                self._tts.speak(self.config.conversation.goodbye, block=False)
            except Exception as e:
                logger.error(f"播放告别语错误: {e}")
        
        logger.info("语音对话已停止")
    
    def say(self, text: str) -> None:
        """
        让 AI 说一句话。
        
        Args:
            text: 要说的文本
        """
        if self._tts:
            self._tts.speak(text, block=True)
    
    @property
    def is_running(self) -> bool:
        """是否正在运行"""
        return self._is_running
    
    @property
    def conversation_history(self) -> List[Dict[str, str]]:
        """对话历史"""
        return self._conversation_history.copy()
