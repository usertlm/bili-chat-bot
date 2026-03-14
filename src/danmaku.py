"""
Bilibili 弹幕捕获模块
"""

import requests
import json
import time
from datetime import datetime
from typing import List, Dict, Optional


class DanmakuFetcher:
    """弹幕获取器"""
    
    def __init__(self, room_id: int, cookie: str, csrf: str = ""):
        self.room_id = room_id
        self.cookie = cookie
        self.csrf = csrf
        self.base_url = "https://api.live.bilibili.com"
        self.last_ts = 0
        self.processed_ids = set()
    
    def get_danmaku(self) -> List[Dict]:
        """获取弹幕列表"""
        url = f"{self.base_url}/xlive/web-room/v1/dM/getHistoryByIdRoomType"
        params = {
            "roomid": self.room_id,
            "type": 0
        }
        headers = {
            "Cookie": self.cookie,
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
        }
        
        try:
            resp = requests.get(url, params=params, headers=headers, timeout=5)
            data = resp.json()
            
            if data.get("code") != 0:
                return []
            
            danmakus = data.get("data", {}).get("room", [])
            new_danmakus = []
            
            for dm in danmakus:
                msg_id = dm.get("id")
                if msg_id and msg_id not in self.processed_ids:
                    self.processed_ids.add(msg_id)
                    
                    # 清理过多历史
                    if len(self.processed_ids) > 1000:
                        self.processed_ids = set(list(self.processed_ids)[-500:])
                    
                    new_danmakus.append({
                        "id": msg_id,
                        "nickname": dm.get("nickname", ""),
                        "content": dm.get("content", ""),
                        "timestamp": dm.get("ts", 0),
                        "msg_type": dm.get("msg_type", 0),
                        "is_admin": dm.get("is_admin", 0),
                        "vip": dm.get("vip", 0),
                        "svip": dm.get("svip", 0),
                        "medal": dm.get("medal_name", ""),
                        "level": dm.get("user_level", 0)
                    })
            
            return new_danmakus
            
        except Exception as e:
            print(f"获取弹幕失败: {e}")
            return []
    
    def get_live_status(self) -> bool:
        """获取直播状态"""
        url = f"{self.base_url}/xlive/web-room/v1/index/getInfoByRoom"
        params = {"roomid": self.room_id}
        
        try:
            resp = requests.get(url, params=params, timeout=5)
            data = resp.json()
            return data.get("data", {}).get("live_status") == 1
        except:
            return False
    
    def format_danmaku(self, dm: Dict) -> str:
        """格式化弹幕显示"""
        time_str = datetime.fromtimestamp(dm["timestamp"]).strftime("%H:%M")
        medal = f"[{dm['medal']}]" if dm["medal"] else ""
        level = f"Lv{dm['level']}"
        
        return f"{time_str} {medal} {level} {dm['nickname']}: {dm['content']}"


class RealTimeDanmakuFetcher:
    """实时弹幕推送 (WebSocket)"""
    
    def __init__(self, room_id: int, cookie: str):
        self.room_id = room_id
        self.cookie = cookie
        self.ws = None
        self.running = False
    
    async def connect(self):
        """连接 WebSocket"""
        # WebSocket 连接逻辑
        pass
    
    def start_listening(self, callback):
        """开始监听弹幕"""
        self.running = True
        while self.running:
            danmakus = self.get_danmaku()
            for dm in danmakus:
                callback(dm)
            time.sleep(1)
    
    def stop(self):
        """停止监听"""
        self.running = False


def create_fetcher(room_id: int, cookie: str, csrf: str = "") -> DanmakuFetcher:
    """创建弹幕获取器"""
    return DanmakuFetcher(room_id, cookie, csrf)


if __name__ == "__main__":
    # 测试
    import yaml
    
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    
    fetcher = create_fetcher(
        room_id=config["bilibili"]["room_id"],
        cookie=config["bilibili"]["cookie"],
        csrf=config["bilibili"].get("csrf", "")
    )
    
    print("🎬 开始监听弹幕...")
    while True:
        danmakus = fetcher.get_danmaku()
        for dm in danmakus:
            print(fetcher.format_danmaku(dm))
        time.sleep(2)
