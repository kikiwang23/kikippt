"""
AgentSlide 后端入口：FastAPI app、CORS、健康检查与路由。
"""
import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routers import outline, generate, presentations, templates, knowledge

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AgentSlide API",
    description="企业级多智能体 PPT 生成引擎",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", "http://127.0.0.1:3000",
        "http://localhost:3001", "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """统一异常处理：返回可读 JSON（FR-007）。"""
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "服务器内部错误，请稍后重试或联系管理员。",
            "type": type(exc).__name__,
        },
    )


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """记录请求路径与关键步骤。"""
    logger.info("Request: %s %s", request.method, request.url.path)
    response = await call_next(request)
    return response


@app.get("/health")
def health():
    """健康检查，供 Docker/负载均衡探测。"""
    return {"status": "ok"}


app.include_router(outline.router, prefix="/api/v1")
app.include_router(generate.router, prefix="/api/v1")
app.include_router(presentations.router, prefix="/api/v1")
app.include_router(templates.router, prefix="/api/v1")
app.include_router(knowledge.router, prefix="/api/v1")
