"""
Edge TTS Provider

使用 Microsoft Edge TTS 服务，免费且支持多种中文音色。
"""

import os
import asyncio
import logging
import subprocess
from typing import Optional

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

from .base import TTSProvider
from ..exceptions import TTSError

logger = logging.getLogger(__name__)


class EdgeTTS(TTSProvider):
    """
    Microsoft Edge TTS Provider。
    
    免费使用，支持多种高质量中文音色。
    
    依赖:
        pip install edge-tts
    
    示例:
        >>> tts = EdgeTTS({"voice": "zh-CN-XiaoxiaoNeural"})
        >>> tts.speak("你好，我是 Kimi")
    """
    
    # 推荐的中文音色
    VOICES = {
        "xiaoxiao": "zh-CN-XiaoxiaoNeural",      # 晓晓，女声，温柔
        "xiaoyi": "zh-CN-XiaoyiNeural",          # 晓伊，女声，活泼
        "yunyang": "zh-CN-YunyangNeural",        # 云扬，男声，稳重
        "yunxi": "zh-CN-YunxiNeural",            # 云希，男声，年轻
        "xiaochen": "zh-CN-XiaochenNeural",      # 晓晨，女声，成熟
    }
    
    def __init__(self, config: dict):
        super().__init__(config)
        
        voice = config.get("voice", "zh-CN-XiaoxiaoNeural")
        # 支持简称
        self.voice = self.VOICES.get(voice, voice)
        self.output_path = config.get("output_path", "./output_tts.mp3")
        self.playback_method = config.get("playback_method", "auto")
        
        # 确定播放方式
        self._determine_playback_method()
        
        logger.info(f"EdgeTTS 初始化完成 (voice={self.voice})")
    
    def _determine_playback_method(self) -> None:
        """确定最佳播放方式"""
        if self.playback_method != "auto":
            return
        
        # 优先使用 afplay（macOS）
        try:
            result = subprocess.run(
                ["which", "afplay"],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                self.playback_method = "afplay"
                logger.info("使用 afplay 播放音频")
                return
        except:
            pass
        
        # 备选 sounddevice
        try:
            import sounddevice as sd
            self.playback_method = "sounddevice"
            logger.info("使用 sounddevice 播放音频")
        except ImportError:
            raise TTSError("未找到可用的音频播放方式，请安装 afplay 或 sounddevice")
    
    async def _synthesize_async(self, text: str, output_path: str) -> str:
        """异步合成"""
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)
        return output_path
    
    def synthesize(self, text: str, output_path: str = None) -> str:
        """
        合成语音。
        
        Args:
            text: 要合成的文本
            output_path: 输出路径，None 使用默认路径
            
        Returns:
            str: 音频文件路径
        """
        if not EDGE_TTS_AVAILABLE:
            raise TTSError("edge-tts 未安装，请运行: pip install edge-tts")
        
        output_path = output_path or self.output_path
        
        try:
            asyncio.run(self._synthesize_async(text, output_path))
            logger.debug(f"语音合成成功: {output_path}")
            return output_path
        except Exception as e:
            raise TTSError(f"语音合成失败: {e}")
    
    def speak(self, text: str, block: bool = True) -> bool:
        """
        合成并播放语音。
        
        Args:
            text: 要播放的文本
            block: 是否阻塞等待播放完成
            
        Returns:
            bool: 成功返回 True
        """
        try:
            # 合成
            audio_file = self.synthesize(text)
            
            # 播放
            if self.playback_method == "afplay":
                return self._play_with_afplay(audio_file, block)
            else:
                return self._play_with_sounddevice(audio_file, block)
                
        except Exception as e:
            logger.error(f"播放失败: {e}")
            return False
    
    def _play_with_afplay(self, audio_file: str, block: bool) -> bool:
        """使用 afplay 播放"""
        try:
            proc = subprocess.Popen(
                ["afplay", audio_file],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            if block:
                proc.wait()
            return True
        except Exception as e:
            raise TTSError(f"afplay 播放失败: {e}")
    
    def _play_with_sounddevice(self, audio_file: str, block: bool) -> bool:
        """使用 sounddevice 播放"""
        try:
            import sounddevice as sd
            import soundfile as sf
            
            data, samplerate = sf.read(audio_file, dtype='float32')
            if len(data.shape) > 1:
                data = data.mean(axis=1)
            
            sd.play(data, samplerate)
            if block:
                sd.wait()
            return True
        except Exception as e:
            raise TTSError(f"sounddevice 播放失败: {e}")
    
    def stop(self) -> None:
        """停止播放"""
        if self.playback_method == "sounddevice":
            try:
                import sounddevice as sd
                sd.stop()
            except:
                pass
    
    def is_available(self) -> bool:
        """检查是否可用"""
        return EDGE_TTS_AVAILABLE
