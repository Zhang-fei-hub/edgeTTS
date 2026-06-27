#!/bin/bash
set -e
echo "============================================"
echo "  AI 智能配音工坊 - Linux 打包"
echo "============================================"
echo ""

# ── 项目路径 ──────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$SCRIPT_DIR"

# ── 虚拟环境 ──────────────────────────────────────────
VENV_DIR="$PROJECT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "[0/4] 创建虚拟环境..."
    python3 -m venv "$VENV_DIR" || {
        echo "错误: 需要 python3-venv，请先安装: sudo apt install python3-venv python3-dev"
        exit 1
    }
fi
PYTHON="$VENV_DIR/bin/python"
PIP="$VENV_DIR/bin/pip"

# ── 系统依赖检查 ──────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3.9+"
    exit 1
fi

# tkinter 是文件选择对话框必需的
python3 -c "import tkinter" 2>/dev/null || {
    echo "警告: tkinter 未安装，文件选择功能不可用"
    echo "  安装: sudo apt install python3-tk"
}

echo "[1/4] 安装 Python 依赖..."
"$PIP" install -q --upgrade pip
"$PIP" install -q edge-tts pydub kivy kivymd pyinstaller plyer certifi

echo "[2/4] 清理旧构建..."
rm -rf "$BUILD_DIR/dist/linux" "$BUILD_DIR/build_temp/linux"
rm -f "$BUILD_DIR/AI智能配音工坊.spec"

echo "[3/4] 开始打包..."
cd "$BUILD_DIR"

# 收集 certifi SSL 证书路径（edge-tts/aiohttp 需要）
CERTIFI_PATH=$("$PYTHON" -c "import certifi; print(certifi.where())" 2>/dev/null || echo "")

"$PYTHON" -m PyInstaller \
    --name="AI智能配音工坊" \
    --onefile \
    --windowed \
    --icon="$PROJECT_DIR/assets/icon.png" \
    --add-data="$PROJECT_DIR/voice_library.py:." \
    --add-data="$PROJECT_DIR/tts_engine.py:." \
    --add-data="$PROJECT_DIR/assets:assets" \
    --distpath="$BUILD_DIR/dist/linux" \
    --workpath="$BUILD_DIR/build_temp/linux" \
    --specpath="$BUILD_DIR/build_temp/linux" \
    --hidden-import=edge_tts \
    --hidden-import=pydub \
    --hidden-import=kivymd \
    --hidden-import=kivymd.icon_definitions \
    --hidden-import=kivy.core.audio \
    --hidden-import=kivy.core.window \
    --hidden-import=kivy.core.text \
    --hidden-import=aiohttp \
    --hidden-import=plyer \
    --hidden-import=certifi \
    --hidden-import=asyncio \
    --hidden-import=json \
    --collect-all=kivymd \
    --clean \
    --noconfirm \
    "$PROJECT_DIR/main.py"

echo ""
echo "[4/4] 打包完成！"
echo "输出文件: $BUILD_DIR/dist/linux/AI智能配音工坊"
echo ""
echo "分发方式:"
echo "  1. 直接分发可执行文件"
echo "  2. 创建 AppImage:"
echo "     cd $BUILD_DIR/dist/linux"
echo "     chmod +x AI智能配音工坊"
echo ""
echo "注意: 目标系统需要安装 GStreamer 运行库:"
echo "  sudo apt install gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly"
