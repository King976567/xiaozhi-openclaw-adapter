"""
小智 OpenClaw 适配器 - OpenAI 兼容 API
将小智 Server 的 LLM 请求转发到 OpenClaw Gateway
"""
import os
import time
import uuid
from typing import Optional, List

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from config import config
from logger_setup import setup_logging

logger = setup_logging()

app = FastAPI(title="Xiaozhi OpenClaw Adapter")


# ─────────────── OpenAI 兼容数据模型 ───────────────

class Message(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Message]
    stream: bool = False
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class ChatCompletionChoice(BaseModel):
    index: int
    message: Message
    finish_reason: str


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]


# ─────────────── OpenClaw 客户端 ───────────────

class OpenClawClient:
    def __init__(self, base_url: str, token: str, agent: str, model: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.agent = agent
        self.model = model
        
        # 禁用代理（本地请求不需要代理）
        transport = httpx.AsyncHTTPTransport(
            trust_env=False  # 忽略环境变量中的代理设置
        )
        self.client = httpx.AsyncClient(timeout=300.0, transport=transport)
    
    async def chat(self, messages: List[Message]) -> str:
        """调用 OpenClaw Gateway OpenAI API"""
        # 转换为 OpenAI 格式
        openai_messages = [{"role": m.role, "content": m.content} for m in messages]
        
        payload = {
            "model": f"openclaw:{self.agent}",
            "messages": openai_messages,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "x-openclaw-agent-id": self.agent
        }
        
        logger.info(f"[OpenClaw] Sending {len(messages)} messages to agent '{self.agent}'")
        
        try:
            resp = await self.client.post(
                f"{self.base_url}/v1/chat/completions",
                json=payload,
                headers=headers,
                timeout=300.0
            )
            resp.raise_for_status()
            data = resp.json()
            
            if "choices" not in data or not data["choices"]:
                raise HTTPException(status_code=502, detail="OpenClaw returned empty response")
            
            reply = data["choices"][0]["message"]["content"]
            logger.info(f"[OpenClaw] Got reply: {reply[:100]}...")
            return reply
            
        except httpx.HTTPError as e:
            logger.error(f"[OpenClaw] HTTP error: {e}")
            raise HTTPException(status_code=502, detail=f"OpenClaw error: {str(e)}")
        except Exception as e:
            logger.error(f"[OpenClaw] Unexpected error: {e}")
            raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
    
    async def close(self):
        await self.client.aclose()


# ─────────────── 全局客户端 ───────────────

openclaw_client: Optional[OpenClawClient] = None


@app.on_event("startup")
async def startup():
    global openclaw_client
    openclaw_cfg = config.get("openclaw", {})
    base_url = openclaw_cfg.get("base_url", "http://127.0.0.1:18789")
    token = openclaw_cfg.get("token", "")
    agent = openclaw_cfg.get("agent", "main")
    model = openclaw_cfg.get("model")
    
    openclaw_client = OpenClawClient(base_url, token, agent, model)
    logger.info(f"[Adapter] Started, OpenClaw: {base_url}, agent: {agent}")


@app.on_event("shutdown")
async def shutdown():
    if openclaw_client:
        await openclaw_client.close()


# ─────────────── API 端点 ───────────────

@app.get("/health")
async def health():
    return {"status": "ok", "service": "xiaozhi-openclaw-adapter"}


@app.post("/v1/chat/completions")
async def chat_completions(req: ChatCompletionRequest):
    """OpenAI 兼容的聊天接口"""
    if not openclaw_client:
        raise HTTPException(status_code=503, detail="OpenClaw client not initialized")
    
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")
    
    # 调用 OpenClaw
    reply = await openclaw_client.chat(req.messages)
    
    # 返回 OpenAI 格式
    return ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4().hex[:8]}",
        created=int(time.time()),
        model=req.model,
        choices=[
            ChatCompletionChoice(
                index=0,
                message=Message(role="assistant", content=reply),
                finish_reason="stop"
            )
        ]
    )


@app.get("/v1/models")
async def list_models():
    """列出可用模型（兼容性端点）"""
    return {
        "object": "list",
        "data": [
            {
                "id": "openclaw",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "openclaw"
            }
        ]
    }


# ─────────────── 启动 ───────────────

if __name__ == "__main__":
    server_cfg = config.get("server", {})
    host = server_cfg.get("host", "0.0.0.0")
    port = server_cfg.get("port", 8765)
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
