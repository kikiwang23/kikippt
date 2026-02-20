@echo off
REM 将 Poetry 所在目录加入 PATH（若未在 PATH 中），然后启动后端
set "POETRY_DIR=%APPDATA%\Python\Python313\Scripts"
if exist "%POETRY_DIR%\poetry.exe" (
    set "PATH=%POETRY_DIR%;%PATH%"
    poetry run uvicorn src.api.main:app --reload --port 8000
) else (
    echo Poetry 未找到，请先安装: python -m pip install poetry
    echo 或直接使用已激活的虚拟环境: uvicorn src.api.main:app --reload --port 8000
    pause
)
