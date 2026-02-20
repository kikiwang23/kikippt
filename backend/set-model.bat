@echo off
chcp 65001 >nul
cd /d "%~dp0"
setlocal
set "target=%~1"
if "%target%"=="" (
  echo 用法: set-model.bat ^<模型^>
  echo   可选: GLM5  kimi-2.5  QWEN3.5  GLM4.7
  echo 当前 .env 中的 LLM_MODEL:
  findstr "^LLM_MODEL=" .env 2>nul
  exit /b 0
)
set "target=%target: =%"
echo 正在将 LLM_MODEL 设为: %target%
powershell -NoProfile -Command "Set-Location '%~dp0'; $c = Get-Content -LiteralPath '.env' -Raw -Encoding UTF8; $c = $c -replace 'LLM_MODEL=.*', 'LLM_MODEL=%target%'; Set-Content -LiteralPath '.env' -Value $c.TrimEnd() -Encoding UTF8"
if %errorlevel% neq 0 (
  echo 修改失败。
  exit /b 1
)
echo 已切换为 %target%，重启后端后生效。
findstr "^LLM_MODEL=" .env
