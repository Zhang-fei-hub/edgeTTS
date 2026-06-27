@echo off
chcp 65001 >nul

REM 切换到脚本所在目录，确保相对路径正确
cd /d "%~dp0"

echo ============================================
echo   AI 智能配音工坊 - Windows 打包
echo ============================================
echo.

set "VENV=E:\MyProject\txt-to-audiobook-main\.venv"
set "PYTHON=%VENV%\Scripts\python.exe"
set "PIP=%VENV%\Scripts\pip.exe"

echo [1/4] 检查依赖...
"%PIP%" install -q edge-tts pydub kivy kivymd pyinstaller plyer

echo [2/4] 清理旧构建...
if exist "dist\AI智能配音工坊.exe" del /q "dist\AI智能配音工坊.exe"
if exist "..\AI智能配音工坊.spec" del /q "..\AI智能配音工坊.spec"

echo [3/4] 开始打包（使用英文名避免乱码）...
REM 抑制 Kivy 冗余日志，减少打包输出
set "KIVY_NO_CONSOLELOG=1"
set "KIVY_NO_FILELOG=1"
"%PYTHON%" -m PyInstaller ^
    --name="AI_voiceforge_tts" ^
    --onefile ^
    --windowed ^
    --icon=../assets/icon.png ^
    --add-data="../voice_library.py;." ^
    --add-data="../tts_engine.py;." ^
    --add-data="../assets;assets" ^
    --distpath=dist ^
    --workpath=build_temp ^
    --specpath=. ^
    --hidden-import=edge_tts ^
    --hidden-import=pydub ^
    --hidden-import=kivymd ^
    --hidden-import=kivymd.icon_definitions ^
    --hidden-import=kivy.core.audio ^
    --hidden-import=kivy.core.window ^
    --hidden-import=aiohttp ^
    --hidden-import=plyer ^
    --clean ^
    --noconfirm ^
    ../main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] 打包失败！请检查上方错误信息。
    echo.
    pause
    exit /b 1
)

REM 重命名为中文名
if exist "dist\AI_voiceforge_tts.exe" (
    ren "dist\AI_voiceforge_tts.exe" "AI智能配音工坊.exe"
    echo [4/4] 打包完成！
    echo 输出文件: dist\AI智能配音工坊.exe
) else (
    echo.
    echo [ERROR] 未找到生成的 exe 文件！
)

echo.
pause
