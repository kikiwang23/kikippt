# AgentSlide Backend

使用 **Poetry** 统一管理依赖，避免版本冲突。

## 环境要求

- Python 3.10+
- [Poetry](https://python-poetry.org/docs/#installation)（推荐）

## 安装

```bash
# 安装 Poetry（若未安装）
# Windows: irm https://astral.sh/uv/install.ps1 | iex  或见 https://python-poetry.org/docs/#installation

cd backend
poetry install
```

首次或依赖变更后，Poetry 会解析 `pyproject.toml` 并生成/更新 `poetry.lock`，保证可复现且无冲突。

## 运行

```bash
poetry run uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
# 或先激活环境
poetry shell
uvicorn src.api.main:app --reload --port 8000
```

## 测试

```bash
poetry run pytest tests/ -v
```

## 不用 Poetry 时

若暂不用 Poetry，可导出依赖后用 pip：

```bash
poetry export -f requirements.txt --output requirements.txt --without-hashes
pip install -r requirements.txt
```

（建议仍用 Poetry 以与 `poetry.lock` 保持一致。）
