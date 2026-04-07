#!/usr/bin/env python3
"""
Voice Chat Skill - 集成示例

展示如何将 Voice Chat 集成到你的项目中。
"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from voice_chat.simple_chat import VoiceChatSimple


class MyApp:
    """示例应用"""
    
    def __init__(self):
        # 初始化语音对话
        self.chat = VoiceChatSimple(
            tencent_secret_id=os.getenv("TENCENT_SECRET_ID", ""),
            tencent_secret_key=os.getenv("TENCENT_SECRET_KEY", ""),
            tencent_app_id=os.getenv("TENCENT_APP_ID", ""),
        )
        
        # 注册回调
        self._setup_callbacks()
    
    def _setup_callbacks(self):
        """设置事件回调"""
        self.chat.chat.register_callback("on_speech", self._on_user_speech)
        self.chat.chat.register_callback("on_reply", self._on_ai_reply)
        self.chat.chat.register_callback("on_error", self._on_error)
    
    def _on_user_speech(self, text: str):
        """用户说话时的回调"""
        print(f"[App] 用户说: {text}")
        # 这里可以添加你的业务逻辑
        # 比如：记录日志、触发其他功能等
    
    def _on_ai_reply(self, text: str):
        """AI 回复时的回调"""
        print(f"[App] AI 回复: {text}")
        # 这里可以添加你的业务逻辑
    
    def _on_error(self, error: Exception):
        """错误时的回调"""
        print(f"[App] 错误: {error}")
        # 这里可以添加错误处理逻辑
    
    def run(self):
        """运行应用"""
        print("=" * 60)
        print("   MyApp with Voice Chat")
        print("=" * 60)
        self.chat.start()


def main():
    app = MyApp()
    app.run()


if __name__ == "__main__":
    main()
