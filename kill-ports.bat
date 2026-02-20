@echo off
chcp 65001 >nul
echo Releasing 3001 and 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":3001 :8000"') do (
  echo Killing PID %%a
  taskkill /F /PID %%a 2>nul
)
timeout /t 2 /nobreak >nul
echo.
echo Checking...
netstat -ano | findstr "LISTENING" | findstr ":3001 :8000"
if %errorlevel% neq 0 echo Ports 3001 and 8000 are free.
