import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from ai import ask_deepseek

BASE_DIR = Path(__file__).resolve().parent
DIST_DIR = BASE_DIR / "static"

app = FastAPI(title="Agent Site Demo")

# 构建产物里的静态资源（js/css）统一走 /assets
if (DIST_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")


@app.get("/api/health")
def health():
    """给平台探活 + 前端自检用：只返回状态，不泄露密钥本身。"""
    return {
        "ok": True,
        "service": "agent-site",
        "time": datetime.now(timezone.utc).isoformat(),
        "env": {
            "DEEPSEEK_API_KEY": bool(os.getenv("DEEPSEEK_API_KEY")),
            "DASHSCOPE_API_KEY": bool(os.getenv("DASHSCOPE_API_KEY")),
        },
    }


@app.get("/api/hello")
def hello():
    return {"message": "后端已连通：FastAPI + uvicorn 正在工作"}


@app.post("/api/chat")
async def chat(payload: dict):
    question = str((payload or {}).get("question", "")).strip()
    if not question:
        return {"ok": False, "error": "question 不能为空"}
    try:
        return {"ok": True, "answer": await ask_deepseek(question)}
    except Exception as exc:  # 把失败原因原样带回前端，方便排查
        return {"ok": False, "error": str(exc)}


@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    """优先返回真实文件，找不到就回 index.html，交给前端路由处理。"""
    if full_path:
        candidate = (DIST_DIR / full_path).resolve()
        if candidate.is_file() and DIST_DIR.resolve() in candidate.parents:
            return FileResponse(candidate)

    index = DIST_DIR / "index.html"
    if index.is_file():
        return FileResponse(index)

    return JSONResponse(
        status_code=404,
        content={"detail": "前端尚未构建：请先在 frontend 目录执行 npm run build"},
    )
