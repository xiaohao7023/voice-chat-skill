"""
TTS Provider 抽象基类
"""

from abc import ABC, abstractmethod


class TTSProvider(ABC):
    """
    TTS (语音合成) 提供者抽象基类。
    
    子类需要实现:
    - synthesize(): 合成语音
    - speak(): 合成并播放
    - stop(): 停止播放
    - is_available(): 检查是否可用
    
    示例:
        >>> class MyTTS(TTSProvider):
        ...     def synthesize(self, text):
        ...         return "audio.wav"
        ...     def speak(self, text, block=True):
        ...         pass
        ...     def stop(self):
        ...         pass
        ...     def is_available(self):
        ...         return True
    """
    
    def __init__(self, config: dict):
        """
        初始化 TTS Provider。
        
        Args:
            config: 配置字典
        """
        self.config = config
    
    @abstractmethod
    def synthesize(self, text: str, output_path: str = None) -> str:
        """
        将文本合成为语音文件。
        
        Args:
            text: 要合成的文本
            output_path: 输出文件路径，None 使用默认路径
            
        Returns:
            str: 生成的音频文件路径
            
        Raises:
            TTSError: 合成失败时抛出
        """
        pass
    
    @abstractmethod
    def speak(self, text: str, block: bool = True) -> bool:
        """
        合成并播放语音。
        
        Args:
            text: 要播放的文本
            block: 是否阻塞等待播放完成
            
        Returns:
            bool: 成功返回 True
            
        Raises:
            TTSError: 播放失败时抛出
        """
        pass
    
    @abstractmethod
    def stop(self) -> None:
        """
        停止当前播放。
        
        Raises:
            TTSError: 停止失败时抛出
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        检查 TTS 是否可用。
        
        Returns:
            bool: 可用返回 True
        """
        pass
    
    def is_playing(self) -> bool:
        """
        检查是否正在播放。
        
        Returns:
            bool: 正在播放返回 True
        """
        return False
