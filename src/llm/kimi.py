"""
Kimi 风格 LLM Provider

模拟 Kimi 的回复风格，无需外部 API。
"""

import random
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional

from .base import LLMProvider

logger = logging.getLogger(__name__)


class KimiStyleLLM(LLMProvider):
    """
    Kimi 风格 LLM Provider。
    
    本地智能回复，模拟 Kimi 的友好、简洁、有帮助的风格。
    无需 API Key，开箱即用。
    
    示例:
        >>> llm = KimiStyleLLM({})
        >>> reply = llm.generate([{"role": "user", "content": "你好"}])
        >>> print(reply)
        你好！很高兴见到你 👋
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        
        # Kimi 风格回复模板
        self._responses = {
            "greeting": [
                "你好！很高兴见到你 👋",
                "嗨！有什么我可以帮你的吗？",
                "你好呀！今天想聊点什么？",
                "嘿！我是 Kimi，随时为你效劳~",
            ],
            "intro": [
                "我是 Kimi，由 Moonshot AI 开发的人工智能助手。",
                "我叫 Kimi，是一个 AI 助手，擅长长文本处理、编程、翻译。",
                "我是 Kimi 🌙 一个喜欢帮助人的 AI！",
            ],
            "capabilities": [
                "我可以帮你写文章、编代码、翻译、解答问题！",
                "我擅长处理长文本、写代码、中英文翻译。",
                "我能写作、编程、分析、翻译，甚至陪你聊天！",
            ],
            "weather": [
                "抱歉，我无法获取实时天气，建议查看天气应用~",
                "天气信息我查不到呢，你可以看看窗外 🌤️",
            ],
            "time": [
                lambda: f"现在是 {datetime.now().strftime('%H点%M分')} 📱",
                lambda: f"当前时间：{datetime.now().strftime('%H:%M')}",
            ],
            "joke": [
                "为什么程序员分不清圣诞节和万圣节？因为 31 OCT = 25 DEC 😄",
                "程序员的老婆说：去买一斤包子，如果看到卖西瓜的，就买一个。结果程序员买了一个包子。",
            ],
            "thanks": [
                "不客气！能帮到你我很开心 😊",
                "别客气！有问题随时找我~",
            ],
            "goodbye": [
                "再见！期待下次和你聊天 👋",
                "拜拜！祝你今天愉快~",
            ],
            "ack": [
                "明白了！",
                "收到！",
                "好的！",
                "没问题！",
            ],
            "thinking": [
                "这个问题很有意思...",
                "让我想想...",
                "嗯，这是个好问题...",
            ],
            "encourage": [
                "加油！你可以的 💪",
                "相信自己，你做得很好！",
                "别放弃，坚持就是胜利！",
            ],
            "general": [
                "明白了，请继续说~",
                "有趣，我在听 👂",
                "嗯嗯，理解你的意思",
                "好的，还有什么想聊的吗？",
            ],
        }
        
        # 关键词映射
        self._keywords = {
            "你好": "greeting",
            "您好": "greeting",
            "嗨": "greeting",
            "hello": "greeting",
            "你是谁": "intro",
            "你叫什么": "intro",
            "你能做什么": "capabilities",
            "你会什么": "capabilities",
            "天气": "weather",
            "下雨": "weather",
            "时间": "time",
            "几点": "time",
            "笑话": "joke",
            "好笑": "joke",
            "谢谢": "thanks",
            "感谢": "thanks",
            "再见": "goodbye",
            "拜拜": "goodbye",
            "bye": "goodbye",
            "好的": "ack",
            "明白": "ack",
            "知道了": "ack",
            "加油": "encourage",
            "难过": "encourage",
            "怎么办": "thinking",
            "为什么": "thinking",
        }
        
        logger.info("KimiStyleLLM 初始化完成")
    
    def generate(self, messages: List[Dict[str, str]]) -> Optional[str]:
        """生成 Kimi 风格的回复"""
        if not messages:
            return random.choice(self._responses["greeting"])
        
        user_msg = messages[-1].get("content", "").strip().lower()
        
        # 关键词匹配
        for keyword, category in self._keywords.items():
            if keyword in user_msg:
                responses = self._responses.get(category, [])
                if responses:
                    response = random.choice(responses)
                    # 支持 lambda 动态生成
                    if callable(response):
                        return response()
                    return response
        
        # 根据消息特征选择回复
        if len(user_msg) < 5:
            return random.choice(["嗯嗯，我在听 👂", "然后呢？", "继续说~", "我在呢"])
        
        if any(c in user_msg for c in "?？"):
            return random.choice(["这是个好问题！", "让我想想...", "我觉得是这样的..."])
        
        if any(w in user_msg for w in ["开心", "高兴", "棒"]):
            return random.choice(["太棒了！🎉", "为你高兴！", "真好！"])
        
        if any(w in user_msg for w in ["难过", "伤心", "累"]):
            return random.choice(["抱抱你 🤗", "别难过，会好起来的", "想开点，我陪着你"])
        
        return random.choice(self._responses["general"])
    
    def is_available(self) -> bool:
        """始终可用"""
        return True
