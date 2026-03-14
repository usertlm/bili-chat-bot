"""
弹幕回复发送模块
"""

import requests
import time
from typing import Optional


class ReplySender:
    """弹幕回复发送器"""
    
    def __init__(self, room_id: int, cookie: str, csrf: str = ""):
        self.room_id = room_id
        self.cookie = cookie
        self.csrf = csrf
        self.base_url = "https://api.live.bilibili.com"
        self.last_send_time = 0
        self.min_interval = 1.0  # 最小发送间隔(秒)
    
    def send(self, message: str) -> bool:
        """发送弹幕"""
        # 频率限制
        current_time = time.time()
        if current_time - self.last_send_time < self.min_interval:
            print(f"发送过于频繁，等待中...")
            return False
        
        if not message:
            return False
        
        url = f"{self.base_url}/xlive/web-room/v1/sendMsg"
        
        data = {
            "msg": message,
            "roomid": self.room_id,
            "csrf": self.csrf,
            "csrf_token": self.csrf
        }
        
        headers = {
            "Cookie": self.cookie,
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
            "Referer": f"https://live.bilibili.com/{self.room_id}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        try:
            resp = requests.post(url, data=data, headers=headers, timeout=10)
            result = resp.json()
            
            if result.get("code") == 0:
                self.last_send_time = current_time
                print(f"✅ 发送成功: {message}")
                return True
            else:
                error_msg = result.get("message", "未知错误")
                print(f"❌ 发送失败: {error_msg}")
                
                # 检查是否被封禁
                if "权限" in error_msg or "频繁" in error_msg:
                    self.min_interval = 3.0  # 增加间隔
                
                return False
                
        except Exception as e:
            print(f"❌ 发送异常: {e}")
            return False
    
    def send_with_retry(self, message: str, max_retries: int = 3) -> bool:
        """带重试的发送"""
        for i in range(max_retries):
            if self.send(message):
                return True
            if i < max_retries - 1:
                wait_time = (i + 1) * 2
                print(f"等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
        return False


class ReplyManager:
    """回复管理器"""
    
    def __init__(
        self,
        sender: ReplySender,
        tts=None,
        filter=None,
        ai=None
    ):
        self.sender = sender
        self.tts = tts
        self.filter = filter
        self.ai = ai
        self.enabled = True
    
    def process_danmaku(self, danmaku: dict) -> bool:
        """处理单条弹幕"""
        if not self.enabled:
            return False
        
        content = danmaku.get("content", "")
        nickname = danmaku.get("nickname", "网友")
        
        # 检查是否应该回复
        if self.filter and not self.filter.should_reply(danmaku):
            return False
        
        # AI 生成回复
        reply_text = None
        if self.ai:
            reply_text = self.ai.generate(content)
        
        if not reply_text:
            return False
        
        # 发送弹幕
        if self.sender.send(reply_text):
            # 播放 TTS
            if self.tts:
                self.tts.speak_async(reply_text)
            
            # 记录上下文
            if self.ai:
                self.ai.add_context("user", content)
                self.ai.add_context("assistant", reply_text)
            
            return True
        
        return False


def create_sender(config: dict) -> ReplySender:
    """创建回复发送器"""
    bili_config = config.get("bilibili", {})
    return ReplySender(
        room_id=bili_config.get("room_id", 0),
        cookie=bili_config.get("cookie", ""),
        csrf=bili_config.get("csrf", "")
    )


if __name__ == "__main__":
    # 测试
    print("请配置 config.yaml 后运行")
