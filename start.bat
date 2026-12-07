@echo off
chcp 65001 >nul
setlocal
title 阅策 CRM - 本地启动

cd /d "%~dp0"

set "PY_CMD="
set "PY_ARGS="

where python >nul 2>nul
if not errorlevel 1 (
    set "PY_CMD=python"
) else (
    where py >nul 2>nul
    if not errorlevel 1 (
        set "PY_CMD=py"
        set "PY_ARGS=-3"
    )
)

if "%PY_CMD%"=="" (
    echo [错误] 未检测到 Python，请先安装 Python 3.10 及以上版本并配置环境变量 PATH。
    pause
    exit /b 1
)

%PY_CMD% %PY_ARGS% -c "import fastapi, uvicorn, dotenv, openai, pydantic" >nul 2>nul
if errorlevel 1 (
    echo [错误] 缺少项目依赖，请先在当前目录运行以下命令完成安装：
    echo        pip install -r requirements.txt
    pause
    exit /b 1
)

echo 正在启动 阅策 CRM 本地服务，服务就绪后将自动打开默认浏览器...
echo 关闭此窗口或按 Ctrl+C 可停止服务。
echo.

%PY_CMD% %PY_ARGS% run.py --open --no-reload
if errorlevel 1 (
    echo.
    echo [提示] 服务异常退出，请查看上方日志。若默认 8000 端口被占用，可在 .env 文件中修改 APP_PORT 后重试。
    pause
    exit /b 1
)

endlocal
