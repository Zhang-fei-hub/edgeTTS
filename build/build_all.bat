@echo off
chcp 65001 >nul
echo ============================================
echo   AI 智能配音工坊 - 全平台构建指南
echo ============================================
echo.
echo  当前平台: Windows
echo.
echo  可用的构建脚本:
echo.
echo  [桌面端]
echo    build_win.bat      → Windows .exe（当前平台可用）
echo    build_mac.sh       → macOS .app / .dmg（需在 macOS 上执行）
echo    build_linux.sh     → Linux 可执行文件（需在 Linux 上执行）
echo.
echo  [移动端]
echo    build_android.sh   → Android .apk（需在 Linux / WSL 上执行）
echo    build_ios.sh       → iOS .ipa（需在 macOS + Xcode 上执行）
echo.
echo  ==========================================
echo   快速开始 - Android APK（WSL）
echo  ==========================================
echo.
echo  1. 安装 WSL2 + Ubuntu 22.04
echo     wsl --install -d Ubuntu-22.04
echo.
echo  2. 进入 WSL，安装系统依赖:
echo     sudo apt update ^&^& sudo apt install -y ^
echo         python3-pip python3-dev python3-setuptools ^
echo         git autoconf automake libtool pkg-config ^
echo         libltdl-dev libffi-dev libssl-dev ^
echo         openjdk-17-jdk build-essential cmake ^
echo         libgles2-mesa-dev libegl1-mesa-dev zlib1g-dev
echo.
echo  3. 在 WSL 中运行构建:
echo     cd /mnt/e/MyProject/SelfDeveloped/edgeTTS/build
echo     bash build_android.sh
echo.
echo  ==========================================
echo   文件说明
echo  ==========================================
echo.
echo  buildozer.spec       - Android 打包配置
echo  requirements.txt     - Python 依赖列表
echo  main.py              - 应用入口
echo  tts_engine.py        - TTS 合成引擎
echo  voice_library.py     - 人声库
echo  assets/              - 图标等资源
echo.
pause
