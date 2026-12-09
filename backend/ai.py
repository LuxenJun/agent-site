import os

import httpx

DEEPSEEK_API_URL = os.getenv("DEEPSEEK_API_URL", "https://api.deepseek.com/chat/completions")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

SYSTEM_PROMPT = "你是一个简洁的中文助手，回答控制在三句话以内。"


async def ask_deepseek(question: str) -> str:
    """调用 DeepSeek 云端模型。密钥只从环境变量读取，绝不写进代码或前端。"""
    api_key = os.getenv("DEEPSEEK_API_KEY", "")
    if not api_key:
        raise RuntimeError("服务端未配置 DEEPSEEK_API_KEY")

    payload = {
        "model": DEEPSEEK_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        "stream": False,
        "temperature": 0.3,
    }

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            DEEPSEEK_API_URL,
            json=payload,
            headers={"Authorization": f"Bearer {api_key}"},
        )

    if resp.status_code >= 400:
        raise RuntimeError(f"DeepSeek 返回 {resp.status_code}：{resp.text[:300]}")

    data = resp.json()
    return data["choices"][0]["message"]["content"]
