# Bilibili Live Stream AI Assistant 🤖

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/Bilibili-Live-FF9B34.svg" alt="Bilibili">
</p>

## 📖 项目简介

BiliChatBot 是一个运行在 Ubuntu 上的 Bilibili 直播间 AI 助手，能够：
- 📡 实时捕获直播间弹幕
- 🤖 调用 AI 生成智能回复
- 🗣️ 支持 TTS 语音回复
- 💬 自动发送弹幕回复

## 🏗️ 系统架构

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Bilibili   │───▶│  弹幕捕获   │───▶│   AI 处理   │
│  直播间     │    │  (Selenium) │    │  (LLM API) │
└─────────────┘    └─────────────┘    └─────────────┘
                                           │
                    ┌──────────────────────┼──────────────────────┐
                    ▼                      ▼                      ▼
             ┌─────────────┐        ┌─────────────┐        ┌─────────────┐
             │  弹幕回复   │        │  TTS 语音  │        │  日志记录   │
             └─────────────┘        └─────────────┘        └─────────────┘
```

## ✨ 功能特性

| 功能 | 描述 |
|------|------|
| 🎯 **弹幕捕获** | 实时获取直播间弹幕 |
| 🧠 **AI 回复** | 调用大模型生成回复 |
| 🗣️ **TTS 语音** | 文字转语音播放 |
| 💬 **弹幕回复** | 自动发送弹幕 |
| ⚙️ **可配置** | 支持自定义回复策略 |
| 🔒 **安全认证** | Cookie/CSRF 保护 |

## 🚀 快速开始

### 环境要求

```bash
Ubuntu 20.04+
Python 3.8+
FFmpeg (用于 TTS)
```

### 安装

```bash
# 克隆仓库
git clone https://github.com/usertlm/bili-chat-bot.git
cd bili-chat-bot

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 安装 FFmpeg (TTS 需要)
sudo apt install ffmpeg
```

### 配置

1. 复制配置示例文件：

```bash
cp config.example.yaml config.yaml
```

2. 编辑 `config.yaml`：

```yaml
# Bilibili 配置
bilibili:
  room_id: 你的直播间ID
  cookie: "你的Bilibili Cookie"
  csrf: "你的CSRF Token"

# AI 配置
ai:
  provider: "openai"  # 或 "minimax", "claude"
  api_key: "你的API密钥"
  model: "gpt-4"
  prompt: "你是一个有趣的直播间助手，请用简短幽默的方式回复"

# TTS 配置
tts:
  enabled: true
  voice: "zh-CN-XiaoxiaoNeural"
  volume: 100

# 回复策略
reply:
  enabled: true
  probability: 0.3  # 30% 概率回复
  keywords: ["你好", "是谁", "哈哈"]  # 关键词触发
  cooldown: 5  # 冷却时间(秒)
```

### 运行

```bash
# 激活虚拟环境
source venv/bin/activate

# 启动机器人
python main.py

# 或使用配置文件
python main.py --config config.yaml
```

## 📁 项目结构

```
bili-chat-bot/
├── main.py                 # 主程序入口
├── config.example.yaml     # 配置示例
├── requirements.txt       # Python 依赖
├── src/
│   ├── __init__.py
│   ├── danmaku.py         # 弹幕捕获模块
│   ├── ai_reply.py        # AI 对话模块
│   ├── tts.py            # TTS 语音模块
│   ├── reply.py          # 回复发送模块
│   └── config.py         # 配置管理
├── logs/                  # 日志目录
└── README.md
```

## 🔧 高级配置

### 使用不同的 AI 提供商

```yaml
# OpenAI
ai:
  provider: "openai"
  api_key: "sk-..."
  model: "gpt-4"

# MiniMax (国内推荐)
ai:
  provider: "minimax"
  api_key: "your-api-key"
  model: "minimax-cn/MiniMax-M2.5"

# Claude
ai:
  provider: "claude"
  api_key: "sk-ant-..."
  model: "claude-3-opus"
```

### 使用本地 TTS

```yaml
tts:
  enabled: true
  backend: "edge-tts"  # 或 "piper", "coqui"
  voice: "zh-CN-XiaoxiaoNeural"
```

## 📝 使用示例

### 基本用法

```python
from src.danmaku import DanmakuFetcher
from src.ai_reply import AIReply
from src.reply import ReplySender

# 初始化
fetcher = DanmakuFetcher(room_id=123456, cookie="...")
ai = AIReply(api_key="...")
sender = ReplySender(room_id=123456, cookie="...")

# 主循环
while True:
    danmakus = fetcher.get_danmaku()
    for dm in danmakus:
        # AI 生成回复
        reply = ai.generate(dm.content)
        # 发送回复
        sender.send(reply)
```

### 自定义 AI 提示词

```python
prompt = """
你是一个 Bilibili 直播间的虚拟主播助手。
特点：
- 性格活泼开朗
- 回答简短有趣
- 适当使用颜文字
- 不要太正式

请根据弹幕内容给出有趣的回复。
"""

ai = AIReply(api_key="...", prompt=prompt)
```

## ⚠️ 注意事项

1. **Cookie 安全**: 请妥善保管你的 Bilibili Cookie，不要泄露
2. **频率限制**: 发送弹幕有频率限制，设置合理的冷却时间
3. **API 成本**: AI 调用会产生费用，注意控制
4. **遵守规则**: 请遵守 Bilibili 直播规范

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

---

<p align="center">Made with ❤️ for Bilibili streamers</p>
