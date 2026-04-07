"""
MiniMax LLM Provider

使用 MiniMax API 进行真正的 AI 对话。
"""

import logging
import requests
from typing import List, Dict, Any, Optional

from .base import LLMProvider

logger = logging.getLogger(__name__)


class MiniMaxLLM(LLMProvider):
    """
    MiniMax LLM Provider。
    
    通过 MiniMax API 调用真正的大模型进行对话。
    
    示例:
        >>> config = {
        ...     "api_key": "sk-xxx",
        ...     "base_url": "https://api.minimaxi.com/anthropic/v1",
        ...     "model": "MiniMax-M2.7",
        ...     "system_prompt": "你是一个友好的AI助手",
        ... }
        >>> llm = MiniMaxLLM(config)
        >>> reply = llm.generate([{"role": "user", "content": "你好"}])
    """
    
    def __init__(self, config: dict):
        """
        初始化 MiniMax LLM。
        
        Args:
            config: 配置字典，包含 api_key, base_url, model 等
        """
        super().__init__(config)
        
        self.api_key = config.get("api_key", "")
        self.base_url = config.get("base_url", "https://api.minimaxi.com/anthropic/v1")
        self.model = config.get("model", "MiniMax-M2.7")
        self.system_prompt = config.get(
            "system_prompt",
            "你是一个友好的AI语音助手，请用简洁的口语化方式回复，每次回复不超过50字。"
        )
        
        logger.info(f"MiniMaxLLM 初始化完成 (model: {self.model})")
    
    def generate(self, messages: List[Dict[str, str]]) -> Optional[str]:
        """
        生成回复。
        
        Args:
            messages: 对话历史消息列表
        
        Returns:
            Optional[str]: 生成的回复文本
        """
        if not self.api_key:
            logger.error("MiniMax API Key 未配置")
            return None
        
        # 构建请求消息
        request_messages = [{"role": "system", "content": self.system_prompt}]
        request_messages.extend(messages)
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": request_messages,
            "max_tokens": 256,
            "temperature": 0.7,
            "thinking": {"type": "disabled"}
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/messages",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            # 解析响应
            content = data.get("content", [])
            for item in content:
                if item.get("type") == "text":
                    text = item.get("text", "").strip()
                    logger.info(f"MiniMax 回复: {text[:50]}...")
                    return text
            
            logger.warning("MiniMax 响应中没有 text 内容")
            return None
            
        except requests.exceptions.Timeout:
            logger.error("MiniMax API 请求超时")
        except requests.exceptions.ConnectionError:
            logger.error(f"无法连接到 MiniMax API: {self.base_url}")
        except Exception as e:
            logger.error(f"MiniMax 请求失败: {e}")
        
        return None
    
    def is_available(self) -> bool:
        """检查是否可用（有 API Key 即可）"""
        return bool(self.api_key)
