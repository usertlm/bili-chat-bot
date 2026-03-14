"""
TTS 语音合成模块
支持多种 TTS 提供商: edge-tts, piper, coqui
"""

import os
import asyncio
import subprocess
from typing import Optional


class TTSEngine:
    """TTS 语音引擎"""
    
    def __init__(
        self,
        enabled: bool = True,
        backend: str = "edge-tts",
        voice: str = "zh-CN-XiaoxiaoNeural",
        volume: int = 100,
        rate: str = "+0%",
        pitch: str = "+0Hz"
    ):
        self.enabled = enabled
        self.backend = backend
        self.voice = voice
        self.volume = volume
        self.rate = rate
        self.pitch = pitch
    
    def speak(self, text: str) -> bool:
        """播放语音"""
        if not self.enabled:
            return False
        
        if self.backend == "edge-tts":
            return self._speak_edge(text)
        elif self.backend == "piper":
            return self._speak_piper(text)
        else:
            print(f"不支持的 TTS 后端: {self.backend}")
            return False
    
    def _speak_edge(self, text: str) -> bool:
        """Edge TTS"""
        try:
            import edge_tts
            import io
            import pygame
            
            async def run():
                communicate = edge_tts.Communicate(
                    text,
                    self.voice,
                    volume=self.volume,
                    rate=self.rate,
                    pitch=self.pitch
                )
                audio_data = b""
                async for chunk in communicate.stream():
                    if chunk["type"] == "audio":
                        audio_data += chunk["data"]
                
                # 保存到临时文件
                temp_file = "/tmp/bili_tts.mp3"
                with open(temp_file, "wb") as f:
                    f.write(audio_data)
                
                # 播放
                pygame.mixer.init()
                pygame.mixer.music.load(temp_file)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
                
                return True
            
            asyncio.run(run())
            return True
            
        except Exception as e:
            print(f"Edge TTS 错误: {e}")
            return False
    
    def _speak_piper(self, text: str) -> bool:
        """Piper TTS (本地开源)"""
        try:
            # 使用 Piper 进行 TTS
            cmd = f"echo '{text}' | piper -m zh-sichuan CG --output_file /tmp/bili_tts.wav"
            subprocess.run(cmd, shell=True, check=True)
            
            # 播放
            subprocess.run(["aplay", "/tmp/bili_tts.wav"], check=True)
            return True
        except Exception as e:
            print(f"Piper TTS 错误: {e}")
            return False
    
    def speak_async(self, text: str):
        """异步播放语音"""
        import threading
        thread = threading.Thread(target=self.speak, args=(text,))
        thread.start()


class SimpleTTS:
    """简化版 TTS (使用系统 say 命令)"""
    
    def __init__(self, voice: str = "Ting-Ting"):
        self.voice = voice
    
    def speak(self, text: str) -> bool:
        """使用系统 TTS"""
        import subprocess
        
        try:
            # Linux espeak
            subprocess.run(["espeak", "-v", "zh", text], check=True)
            return True
        except:
            pass
        
        try:
            # macOS say
            subprocess.run(["say", "-v", self.voice, text], check=True)
            return True
        except:
            pass
        
        return False


def create_tts(config: dict) -> TTSEngine:
    """创建 TTS 引擎"""
    tts_config = config.get("tts", {})
    return TTSEngine(
        enabled=tts_config.get("enabled", True),
        backend=tts_config.get("backend", "edge-tts"),
        voice=tts_config.get("voice", "zh-CN-XiaoxiaoNeural"),
        volume=tts_config.get("volume", 100),
        rate=tts_config.get("rate", "+0%"),
        pitch=tts_config.get("pitch", "+0Hz")
    )


if __name__ == "__main__":
    # 测试
    tts = TTSEngine(enabled=True, backend="edge-tts")
    tts.speak("你好，我是 Bilibili 直播间助手！")
