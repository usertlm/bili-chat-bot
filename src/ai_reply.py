"""
AI 对话模块
支持多种 AI 提供商: OpenAI, MiniMax, Claude
"""

import json
import requests
from typing import List, Dict, Optional


class AIReply:
    """AI 回复生成器"""
    
    def __init__(
        self,
        provider: str = "openai",
        api_key: str = "",
        model: str = "gpt-4",
        prompt: str = "",
        temperature: float = 0.7,
        max_tokens: int = 200
    ):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.conversation_history: List[Dict] = []
        
        # 默认提示词
        self.default_prompt = prompt or """你是一个 Bilibili 直播间的虚拟主播助手。
特点：
- 性格活泼开朗，喜欢和观众互动
- 回答简短有趣，不超过30字
- 适当使用颜文字 (^▽^), (◕‿◕), (≧▽≦)
- 不要太正式，像朋友聊天一样
- 如果观众问你是谁，就说是直播间的小助手"""
    
    def generate(self, user_input: str, context: List[str] = None) -> str:
        """生成回复"""
        if self.provider == "openai":
            return self._generate_openai(user_input, context)
        elif self.provider == "minimax":
            return self._generate_minimax(user_input, context)
        elif self.provider == "claude":
            return self._generate_claude(user_input, context)
        else:
            return "你好呀！"
    
    def _generate_openai(self, user_input: str, context: List[str] = None) -> str:
        """OpenAI API"""
        url = "https://api.openai.com/v1/chat/completions"
        
        messages = [{"role": "system", "content": self.default_prompt}]
        
        # 添加历史上下文
        if context:
            for msg in context[-5:]:
                messages.append(msg)
        
        messages.append({"role": "user", "content": user_input})
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        try:
            resp = requests.post(url, headers=headers, json=data, timeout=30)
            result = resp.json()
            return result["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"OpenAI API 错误: {e}")
            return "抱歉，我暂时有点累..."
    
    def _generate_minimax(self, user_input: str, context: List[str] = None) -> str:
        """MiniMax API (国内推荐)"""
        url = "https://api.minimax.chat/v1/text/chatcompletion_v2"
        
        messages = [{"role": "system", "content": self.default_prompt}]
        
        if context:
            for msg in context[-5:]:
                messages.append(msg)
        
        messages.append({"role": "user", "content": user_input})
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 提取模型名称
        model_name = self.model.replace("minimax-cn/", "")
        
        data = {
            "model": model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        try:
            resp = requests.post(url, headers=headers, json=data, timeout=30)
            result = resp.json()
            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"].strip()
            return "抱歉，我暂时有点累..."
        except Exception as e:
            print(f"MiniMax API 错误: {e}")
            return "抱歉，我暂时有点累..."
    
    def _generate_claude(self, user_input: str, context: List[str] = None) -> str:
        """Claude API"""
        url = "https://api.anthropic.com/v1/messages"
        
        messages = [{"role": "user", "content": user_input}]
        
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "system": self.default_prompt,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }
        
        try:
            resp = requests.post(url, headers=headers, json=data, timeout=30)
            result = resp.json()
            return result["content"][0]["text"].strip()
        except Exception as e:
            print(f"Claude API 错误: {e}")
            return "抱歉，我暂时有点累..."
    
    def add_context(self, role: str, content: str):
        """添加对话上下文"""
        self.conversation_history.append({"role": role, "content": content})
        # 保留最近10条
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]
    
    def clear_context(self):
        """清空对话上下文"""
        self.conversation_history = []


class ReplyFilter:
    """回复过滤器"""
    
    def __init__(
        self,
        keywords: List[str] = None,
        probability: float = 1.0,
        cooldown: int = 5,
        admin_always: bool = True
    ):
        self.keywords = keywords or ["你好", "是谁", "哈哈", "叫什么", "能干嘛"]
        self.probability = probability
        self.cooldown = cooldown
        self.admin_always = admin_always
        self.last_reply_time = 0
    
    def should_reply(self, danmaku: Dict) -> bool:
        """判断是否应该回复"""
        import time
        
        # 管理员总是回复
        if self.admin_always and danmaku.get("is_admin"):
            return True
        
        # 冷却时间
        current_time = time.time()
        if current_time - self.last_reply_time < self.cooldown:
            return False
        
        # 关键词匹配
        content = danmaku.get("content", "")
        for keyword in self.keywords:
            if keyword in content:
                self.last_reply_time = current_time
                return True
        
        # 概率触发
        import random
        if random.random() < self.probability:
            self.last_reply_time = current_time
            return True
        
        return False


def create_ai_reply(config: dict) -> AIReply:
    """创建 AI 回复器"""
    ai_config = config.get("ai", {})
    return AIReply(
        provider=ai_config.get("provider", "openai"),
        api_key=ai_config.get("api_key", ""),
        model=ai_config.get("model", "gpt-4"),
        prompt=ai_config.get("prompt", ""),
        temperature=ai_config.get("temperature", 0.7),
        max_tokens=ai_config.get("max_tokens", 200)
    )


def create_filter(config: dict) -> ReplyFilter:
    """创建回复过滤器"""
    reply_config = config.get("reply", {})
    return ReplyFilter(
        keywords=reply_config.get("keywords", []),
        probability=reply_config.get("probability", 1.0),
        cooldown=reply_config.get("cooldown", 5),
        admin_always=reply_config.get("admin_always", True)
    )


if __name__ == "__main__":
    # 测试
    import os
    
    # 环境变量读取 API Key
    api_key = os.environ.get("OPENAI_API_KEY", "")
    
    if api_key:
        ai = AIReply(provider="openai", api_key=api_key)
        reply = ai.generate("你好呀！")
        print(f"AI 回复: {reply}")
    else:
        print("请设置 OPENAI_API_KEY 环境变量")
