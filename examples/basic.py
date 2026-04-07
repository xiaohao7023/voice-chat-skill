#!/usr/bin/env python3
"""
Voice Chat Skill - 基础示例

演示如何使用 quick_chat 和 VoiceChatSimple 启动语音对话。
"""

from voice_chat import quick_chat, VoiceChatSimple


def example_quick_chat():
    """
    示例 1: 最简单的使用方式
    
    只需 6 个参数即可启动语音对话。
    """
    print("=" * 50)
    print("示例 1: 使用 quick_chat（最简单）")
    print("=" * 50)
    
    # 请替换为你的真实密钥
    quick_chat(
        # 腾讯云 ASR（3个）
        tencent_secret_id="AKIDxxxxxxxxxxxxxxxx",
        tencent_secret_key="xxxxxxxxxxxxxxxxxxxx",
        tencent_app_id="125xxxxxxxx",
        # 大模型 API（3个）- 以 MiniMax 为例
        llm_api_key="sk-xxxxxxxx",
        llm_base_url="https://api.minimaxi.com/anthropic/v1",
        llm_model="MiniMax-M2.7",
    )


def example_voice_chat_simple():
    """
    示例 2: 使用 VoiceChatSimple（更多控制）
    
    可以指定音频设备等参数。
    """
    print("=" * 50)
    print("示例 2: 使用 VoiceChatSimple（更多控制）")
    print("=" * 50)
    
    # 请替换为你的真实密钥
    chat = VoiceChatSimple(
        # 腾讯云 ASR（3个）
        tencent_secret_id="AKIDxxxxxxxxxxxxxxxx",
        tencent_secret_key="xxxxxxxxxxxxxxxxxxxx",
        tencent_app_id="125xxxxxxxx",
        # 大模型 API（3个）- 以 OpenAI 为例
        llm_api_key="sk-xxxxxxxx",
        llm_base_url="https://api.openai.com/v1",
        llm_model="gpt-3.5-turbo",
        # 可选：指定音频设备
        input_device="MacBook Pro麦克风",
        output_device="MacBook Pro扬声器",
    )
    
    chat.start()


def example_different_providers():
    """
    示例 3: 使用不同的大模型平台
    """
    print("=" * 50)
    print("示例 3: 使用不同的大模型平台")
    print("=" * 50)
    
    # MiniMax
    # quick_chat(
    #     tencent_secret_id="AKIDxxx",
    #     tencent_secret_key="xxx",
    #     tencent_app_id="125xxx",
    #     llm_api_key="sk-cp-xxx",
    #     llm_base_url="https://api.minimaxi.com/anthropic/v1",
    #     llm_model="MiniMax-M2.7",
    # )
    
    # OpenAI
    # quick_chat(
    #     tencent_secret_id="AKIDxxx",
    #     tencent_secret_key="xxx",
    #     tencent_app_id="125xxx",
    #     llm_api_key="sk-xxx",
    #     llm_base_url="https://api.openai.com/v1",
    #     llm_model="gpt-3.5-turbo",
    # )
    
    # Moonshot
    # quick_chat(
    #     tencent_secret_id="AKIDxxx",
    #     tencent_secret_key="xxx",
    #     tencent_app_id="125xxx",
    #     llm_api_key="sk-xxx",
    #     llm_base_url="https://api.moonshot.cn/v1",
    #     llm_model="moonshot-v1-8k",
    # )
    
    # DeepSeek
    # quick_chat(
    #     tencent_secret_id="AKIDxxx",
    #     tencent_secret_key="xxx",
    #     tencent_app_id="125xxx",
    #     llm_api_key="sk-xxx",
    #     llm_base_url="https://api.deepseek.com/v1",
    #     llm_model="deepseek-chat",
    # )
    
    print("请取消注释你想测试的平台")


if __name__ == "__main__":
    import sys
    
    print("Voice Chat Skill - 基础示例")
    print()
    print("可用示例:")
    print("  1. example_quick_chat() - 最简单的使用方式")
    print("  2. example_voice_chat_simple() - 更多控制选项")
    print("  3. example_different_providers() - 不同大模型平台")
    print()
    
    if len(sys.argv) > 1:
        choice = sys.argv[1]
        if choice == "1":
            example_quick_chat()
        elif choice == "2":
            example_voice_chat_simple()
        elif choice == "3":
            example_different_providers()
        else:
            print(f"未知选项: {choice}")
    else:
        print("请运行: python basic.py [1|2|3]")
        print()
        print("示例:")
        print("  python basic.py 1  # 运行示例 1")
