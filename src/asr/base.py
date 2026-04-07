"""
ASR Provider 抽象基类
"""

from abc import ABC, abstractmethod
from typing import Callable, Optional


class ASRProvider(ABC):
    """
    ASR (语音识别) 提供者抽象基类。
    
    子类需要实现:
    - start(): 开始识别
    - stop(): 停止识别
    - is_available(): 检查是否可用
    
    示例:
        >>> class MyASR(ASRProvider):
        ...     def start(self, callback):
        ...         # 实现识别逻辑
        ...         pass
        ...     def stop(self):
        ...         pass
        ...     def is_available(self):
        ...         return True
    """
    
    def __init__(self, config: dict):
        """
        初始化 ASR Provider。
        
        Args:
            config: 配置字典
        """
        self.config = config
        self._callback: Optional[Callable[[str], None]] = None
        self._is_running = False
    
    @abstractmethod
    def start(self, callback: Callable[[str], None]) -> None:
        """
        开始语音识别。
        
        Args:
            callback: 识别结果回调函数，接收识别文本作为参数
            
        Raises:
            ASRError: 启动失败时抛出
        """
        pass
    
    @abstractmethod
    def stop(self) -> None:
        """
        停止语音识别。
        
        Raises:
            ASRError: 停止失败时抛出
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        检查 ASR 是否可用。
        
        Returns:
            bool: 可用返回 True
        """
        pass
    
    @property
    def is_running(self) -> bool:
        """返回是否正在运行"""
        return self._is_running
    
    def _notify(self, text: str) -> None:
        """通知回调"""
        if self._callback and text.strip():
            self._callback(text)
