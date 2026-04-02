@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
cd /d "%~dp0"

set APP_DIR=%~dp0backend-app
cd /d "%APP_DIR%"

set REQUIRED_PYTHON_MAJOR=3
set REQUIRED_PYTHON_MINOR=9
set VENV_DIR=.venv
set APP_NAME=星际飞行大战

echo ============================================
echo   %APP_NAME% - 一键启动脚本
echo ============================================
echo.

echo [1/3] 检测 Python 环境...

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo   ✗ Python 未安装
    echo   → 正在打开 Python 下载页面...
    start https://www.python.org/downloads/
    echo   请安装 Python 3.9 以上版本后重新运行此脚本
    pause
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PY_CURRENT=%%v
echo   ✓ Python %PY_CURRENT% 已安装

echo.
echo [2/3] 配置虚拟环境与依赖...

if not exist "%VENV_DIR%" (
    echo   → 创建虚拟环境: %VENV_DIR%
    python -m venv "%VENV_DIR%"
    if %errorlevel% neq 0 (
        echo   ❌ 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo   ✓ 虚拟环境创建完成
) else (
    echo   ✓ 虚拟环境已存在
)

call "%VENV_DIR%\Scripts\activate.bat"
echo   ✓ 虚拟环境已激活

"%VENV_DIR%\Scripts\pip.exe" install --upgrade pip -q 2>nul
"%VENV_DIR%\Scripts\pip.exe" install -r requirements.txt -q 2>nul
echo   ✓ 依赖安装完成 (pygame)

echo.
echo [3/3] 启动游戏...
echo.
echo ==========================================
echo   操作说明：
echo   方向键/WASD  移动飞机
echo   空格/自动     射击
echo   B            使用炸弹清屏
echo   ESC          暂停游戏
echo   M            静音切换
echo ==========================================
echo.

"%VENV_DIR%\Scripts\python.exe" src\main.py

pause
exit /b 0
