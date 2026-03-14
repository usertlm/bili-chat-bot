"""
Bilibili AI 直播间助手 - 主程序
"""

import os
import sys
import time
import signal
import argparse
import yaml
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.danmaku import DanmakuFetcher, create_fetcher
from src.ai_reply import AIReply, ReplyFilter, create_ai_reply, create_filter
from src.tts import TTSEngine, create_tts
from src.reply import ReplySender, ReplyManager, create_sender


class BiliChatBot:
    """Bilibili 直播间 AI 助手"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = None
        self.running = False
        
        # 组件
        self.fetcher = None
        self.ai = None
        self.filter = None
        self.tts = None
        self.sender = None
        self.reply_manager = None
    
    def load_config(self):
        """加载配置"""
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)
        
        print(f"📂 配置文件: {self.config_path}")
        print(f"📺 直播间: {self.config.get('bilibili', {}).get('room_id')}")
        print(f"🤖 AI: {self.config.get('ai', {}).get('provider')} - {self.config.get('ai', {}).get('model')}")
    
    def init_components(self):
        """初始化组件"""
        # 弹幕获取器
        bili_config = self.config.get("bilibili", {})
        self.fetcher = create_fetcher(
            room_id=bili_config.get("room_id", 0),
            cookie=bili_config.get("cookie", ""),
            csrf=bili_config.get("csrf", "")
        )
        
        # AI 回复
        self.ai = create_ai_reply(self.config)
        
        # 回复过滤器
        self.filter = create_filter(self.config)
        
        # TTS
        self.tts = create_tts(self.config)
        
        # 回复发送器
        self.sender = create_sender(self.config)
        
        # 回复管理器
        self.reply_manager = ReplyManager(
            sender=self.sender,
            tts=self.tts,
            filter=self.filter,
            ai=self.ai
        )
        
        print("✅ 组件初始化完成")
    
    def signal_handler(self, signum, frame):
        """信号处理"""
        print("\n🛑 收到退出信号，正在关闭...")
        self.running = False
    
    def run(self):
        """运行主循环"""
        self.running = True
        
        # 注册信号处理
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.Signal(15), self.signal_handler)  # SIGTERM
        
        print("\n" + "="*50)
        print("🎬 Bilibili AI 直播间助手 启动!")
        print("="*50)
        
        # 检查直播状态
        if not self.fetcher.get_live_status():
            print("⚠️ 直播间未开播，将继续监听...")
        
        poll_interval = self.config.get("general", {}).get("poll_interval", 2)
        
        while self.running:
            try:
                # 获取弹幕
                danmakus = self.fetcher.get_danmaku()
                
                # 处理弹幕
                for dm in danmakus:
                    # 打印弹幕
                    formatted = self.fetcher.format_danmaku(dm)
                    print(f"💬 {formatted}")
                    
                    # 处理回复
                    self.reply_manager.process_danmaku(dm)
                
                time.sleep(poll_interval)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ 错误: {e}")
                time.sleep(5)
        
        print("\n👋 程序已退出")


def main():
    parser = argparse.ArgumentParser(description="Bilibili AI 直播间助手")
    parser.add_argument("-c", "--config", default="config.yaml", help="配置文件路径")
    parser.add_argument("--create-config", action="store_true", help="创建默认配置文件")
    
    args = parser.parse_args()
    
    # 创建默认配置
    if args.create_config:
        config_content = '''# Bilibili AI 直播间助手配置

# Bilibili 配置
bilibili:
  room_id: 你的直播间ID
  cookie: "你的Bilibili Cookie"
  csrf: "你的CSRF Token"

# AI 配置
ai:
  provider: "minimax"  # openai, minimax, claude
  api_key: "your-api-key"
  model: "minimax-cn/MiniMax-M2.5"
  prompt: |
    你是一个 Bilibili 直播间的虚拟主播助手。
    性格活泼开朗，喜欢和观众互动。
    回答简短有趣，不超过30字。
    适当使用颜文字。
  
  temperature: 0.7
  max_tokens: 200

# TTS 配置
tts:
  enabled: true
  backend: "edge-tts"  # edge-tts, piper
  voice: "zh-CN-XiaoxiaoNeural"
  volume: 100
  rate: "+0%"
  pitch: "+0Hz"

# 回复策略
reply:
  enabled: true
  probability: 0.3  # 30% 概率回复
  keywords: ["你好", "是谁", "哈哈", "叫什么", "能干嘛", "帅", "可爱"]
  cooldown: 5  # 冷却时间(秒)
  admin_always: true

# 通用配置
general:
  poll_interval: 2  # 弹幕轮询间隔(秒)
  log_level: "INFO"  # DEBUG, INFO, WARNING, ERROR
'''
        
        with open("config.yaml", "w", encoding="utf-8") as f:
            f.write(config_content)
        
        print("✅ 已创建默认配置文件: config.yaml")
        print("请编辑配置文件后运行!")
        return
    
    # 检查配置文件
    if not os.path.exists(args.config):
        print(f"❌ 配置文件不存在: {args.config}")
        print("运行 --create-config 创建默认配置")
        return
    
    # 创建并运行机器人
    bot = BiliChatBot(args.config)
    bot.load_config()
    bot.init_components()
    bot.run()


if __name__ == "__main__":
    main()
