"""
腾讯云 ASR Provider

使用腾讯云语音识别服务，中文识别效果好。
"""

import io
import wave
import base64
import logging
import threading
import numpy as np
from typing import Callable, Optional

try:
    from tencentcloud.common import credential
    from tencentcloud.common.profile import client_profile, http_profile
    from tencentcloud.asr.v20190614 import asr_client, models
    TENCENT_AVAILABLE = True
except ImportError:
    TENCENT_AVAILABLE = False

from .base import ASRProvider
from ..exceptions import ASRError

try:
    import webrtcvad
    WEBRTC_VAD_AVAILABLE = True
except ImportError:
    WEBRTC_VAD_AVAILABLE = False

logger = logging.getLogger(__name__)


class TencentASR(ASRProvider):
    """
    腾讯云 ASR Provider。
    
    使用腾讯云语音识别服务，支持实时识别。
    
    依赖:
        pip install tencentcloud-sdk-python webrtcvad-wheels sounddevice
    
    示例:
        >>> config = {
        ...     "secret_id": "your-secret-id",
        ...     "secret_key": "your-secret-key",
        ...     "app_id": "your-app-id",
        ...     "device": "MacBook Pro麦克风",
        ... }
        >>> asr = TencentASR(config)
        >>> asr.start(lambda text: print(f"识别到: {text}"))
    """
    
    def __init__(self, config: dict):
        super().__init__(config)
        
        # 腾讯云配置
        self.secret_id = config.get("secret_id", "")
        self.secret_key = config.get("secret_key", "")
        self.app_id = config.get("app_id", "")
        self.engine_type = config.get("engine_type", "16k_zh")
        self.sample_rate = config.get("sample_rate", 16000)
        
        # 音频设备
        self.device_name = config.get("device")
        self.device_index = None
        self._determine_device_index()
        
        # VAD 配置
        self.use_vad = config.get("use_vad", True)
        self.vad_aggressiveness = config.get("vad_aggressiveness", 2)
        self.silence_timeout = config.get("silence_timeout", 1.5)
        self.min_speech_duration = config.get("min_speech_duration", 0.5)
        self.vad = None
        
        if self.use_vad and WEBRTC_VAD_AVAILABLE:
            self.vad = webrtcvad.Vad(self.vad_aggressiveness)
        
        # 运行时
        self._recording_thread: Optional[threading.Thread] = None
        
        logger.info(f"TencentASR 初始化完成 (device={self.device_index}, vad={self.use_vad})")
    
    def _determine_device_index(self) -> None:
        """确定音频设备索引"""
        try:
            import sounddevice as sd
            
            if self.device_name:
                for i, dev in enumerate(sd.query_devices()):
                    if self.device_name in dev['name'] and dev['max_input_channels'] > 0:
                        self.device_index = i
                        logger.info(f"找到设备 '{self.device_name}' 在索引 {i}")
                        return
            
            # 使用默认
            default = sd.query_devices(kind='input')
            self.device_index = default['index']
            logger.info(f"使用默认输入设备: {default['name']}")
        except Exception as e:
            logger.warning(f"确定设备索引失败: {e}")
    
    def _create_client(self):
        """创建腾讯云客户端"""
        cred = credential.Credential(self.secret_id, self.secret_key)
        http_prof = http_profile.HttpProfile()
        http_prof.endpoint = "asr.tencentcloudapi.com"
        client_prof = client_profile.ClientProfile()
        client_prof.httpProfile = http_prof
        return asr_client.AsrClient(cred, "ap-beijing", client_prof)
    
    def _pcm_to_wav(self, pcm_data: bytes) -> bytes:
        """PCM 转 WAV"""
        wav_buf = io.BytesIO()
        with wave.open(wav_buf, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(pcm_data)
        return wav_buf.getvalue()
    
    def _recognize(self, audio_data: bytes) -> Optional[str]:
        """调用腾讯云 ASR 识别"""
        try:
            client = self._create_client()
            req = models.SentenceRecognitionRequest()
            req.EngSerViceType = self.engine_type
            req.SourceType = 1
            req.VoiceFormat = "wav"
            req.Data = base64.b64encode(audio_data).decode()
            req.DataLen = len(audio_data)
            req.SubServiceType = 2
            
            resp = client.SentenceRecognition(req)
            if resp.Result:
                return resp.Result.strip()
        except Exception as e:
            logger.warning(f"ASR 识别失败: {e}")
        return None
    
    def _capture_loop(self) -> None:
        """音频采集循环"""
        import sounddevice as sd
        
        block_size = int(self.sample_rate * 0.03)  # 30ms
        speech_buffer = []
        is_speaking = False
        silence_frames = 0
        max_silence = int(self.silence_timeout / 0.03)
        min_speech = int(self.min_speech_duration / 0.03)
        
        def callback(indata, frame_count, time_info, status):
            nonlocal is_speaking, silence_frames, speech_buffer
            
            pcm = indata.tobytes()
            
            # VAD 检测
            if self.vad:
                is_speech = self.vad.is_speech(pcm, self.sample_rate)
            else:
                rms = np.sqrt(np.mean(indata.astype(np.float32) ** 2))
                is_speech = rms > 500
            
            if is_speech:
                if not is_speaking:
                    is_speaking = True
                speech_buffer.append(indata.copy())
                silence_frames = 0
            else:
                if is_speaking:
                    silence_frames += 1
                    speech_buffer.append(indata.copy())
                    
                    if silence_frames >= max_silence:
                        valid_frames = len(speech_buffer) - silence_frames
                        if valid_frames >= min_speech:
                            audio = np.concatenate(speech_buffer[:valid_frames])
                            pcm_data = audio.tobytes()
                            wav_data = self._pcm_to_wav(pcm_data)
                            
                            threading.Thread(
                                target=lambda: self._notify(self._recognize(wav_data)),
                                daemon=True
                            ).start()
                        
                        speech_buffer = []
                        is_speaking = False
                        silence_frames = 0
        
        try:
            kwargs = {
                'samplerate': self.sample_rate,
                'channels': 1,
                'dtype': 'int16',
                'blocksize': block_size,
            }
            if self.device_index is not None:
                kwargs['device'] = self.device_index
            
            with sd.InputStream(**kwargs, callback=callback):
                while self._is_running:
                    import time
                    time.sleep(0.05)
        except Exception as e:
            logger.error(f"音频采集错误: {e}")
    
    def start(self, callback: Callable[[str], None]) -> None:
        """开始识别"""
        if not TENCENT_AVAILABLE:
            raise ASRError("tencentcloud-sdk-python 未安装")
        
        self._callback = callback
        self._is_running = True
        
        self._recording_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._recording_thread.start()
        
        logger.info("ASR 识别已启动")
    
    def stop(self) -> None:
        """停止识别"""
        self._is_running = False
        if self._recording_thread:
            self._recording_thread.join(timeout=5)
        logger.info("ASR 识别已停止")
    
    def is_available(self) -> bool:
        """检查可用性"""
        return TENCENT_AVAILABLE and bool(self.secret_id and self.secret_key)
