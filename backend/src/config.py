"""应用配置：从环境变量读取。"""
import os
from pydantic_settings import BaseSettings

# NVIDIA NIM 模型 ID 与可切换列表（优先级：GLM5 > kimi-2.5 > Qwen3.5 > GLM4.7）
NIM_MODEL_IDS = {
    "GLM5": "z-ai/glm5",
    "kimi-2.5": "moonshotai/kimi-k2.5",
    "QWEN3.5": "qwen/qwen3.5-397b-a17b",
    "GLM4.7": "z-ai/glm4.7",
}
DEFAULT_LLM_MODEL = "GLM5"
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://agentslide:agentslide_dev@localhost:5432/agentslide"
    ragflow_api_url: str = ""
    ragflow_api_key: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = DEFAULT_LLM_MODEL  # 可选: GLM5, kimi-2.5, QWEN3.5, GLM4.7
    max_slides: int = 50

    class Config:
        env_file = ".env"
        extra = "ignore"

    def get_llm_model_id(self) -> str:
        """解析 LLM_MODEL 为 NVIDIA NIM 的 model id。"""
        raw = (self.llm_model or "").strip().lower()
        if "glm5" in raw or raw == "glm5":
            return NIM_MODEL_IDS["GLM5"]
        if "kimi" in raw:
            return NIM_MODEL_IDS["kimi-2.5"]
        if "qwen" in raw:
            return NIM_MODEL_IDS["QWEN3.5"]
        if "glm4" in raw or "4.7" in raw:
            return NIM_MODEL_IDS["GLM4.7"]
        return NIM_MODEL_IDS.get(self.llm_model, NIM_MODEL_IDS[DEFAULT_LLM_MODEL])


def get_settings() -> Settings:
    return Settings(
        database_url=os.environ.get("DATABASE_URL", Settings().database_url),
        llm_api_key=os.environ.get("LLM_API_KEY", ""),
        llm_base_url=os.environ.get("LLM_BASE_URL", ""),
        llm_model=os.environ.get("LLM_MODEL", DEFAULT_LLM_MODEL),
        max_slides=int(os.environ.get("MAX_SLIDES", "50")),
    )
