"""
LLM Provider 抽象基类
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class LLMProvider(ABC):
    """
    LLM (大语言模型) 提供者抽象基类。
    
    子类需要实现:
    - generate(): 生成回复
    - is_available(): 检查是否可用
    
    示例:
        >>> class MyLLM(LLMProvider):
        ...     def generate(self, messages):
        ...         # 实现生成逻辑
        ...         return "回复内容"
        ...     def is_available(self):
        ...         return True
    """
    
    def __init__(self, config: dict):
        """
        初始化 LLM Provider。
        
        Args:
            config: 配置字典
        """
        self.config = config
    
    @abstractmethod
    def generate(self, messages: List[Dict[str, str]]) -> Optional[str]:
        """
        生成回复。
        
        Args:
            messages: 对话历史消息列表
                格式: [{"role": "user", "content": "..."}, 
                     {"role": "assistant", "content": "..."}]
        
        Returns:
            Optional[str]: 生成的回复文本，失败返回 None
            
        Raises:
            LLMError: 生成失败时抛出
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        检查 LLM 是否可用。
        
        Returns:
            bool: 可用返回 True
        """
        pass
    
    def chat(self, user_message: str, history: List[Dict[str, str]] = None) -> Optional[str]:
        """
        便捷的对话方法。
        
        Args:
            user_message: 用户消息
            history: 历史对话
            
        Returns:
            Optional[str]: 生成的回复
        """
        messages = history or []
        messages.append({"role": "user", "content": user_message})
        return self.generate(messages)
