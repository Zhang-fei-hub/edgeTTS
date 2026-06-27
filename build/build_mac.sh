#!/bin/bash
set -e
echo "============================================"
echo "  AI 智能配音工坊 - macOS 打包"
echo "============================================"
echo ""

# ── 项目路径 ──────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$SCRIPT_DIR"
APP_NAME="AI智能配音工坊"

# ── 平台检查 ──────────────────────────────────────────
if [[ "$(uname)" != "Darwin" ]]; then
    echo "错误: macOS 打包必须在 macOS 上执行"
    exit 1
fi

# ── 虚拟环境 ──────────────────────────────────────────
VENV_DIR="$PROJECT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    echo "[0/5] 创建虚拟环境..."
    python3 -m venv "$VENV_DIR" || {
        echo "错误: 无法创建 venv，请确认已安装 Python 3.9+"
        exit 1
    }
fi
PYTHON="$VENV_DIR/bin/python"
PIP="$VENV_DIR/bin/pip"

echo "[1/5] 安装 Python 依赖..."
"$PIP" install -q --upgrade pip
"$PIP" install -q edge-tts pydub kivy kivymd pyinstaller plyer certifi

echo "[2/5] 清理旧构建..."
rm -rf "$BUILD_DIR/dist/mac" "$BUILD_DIR/build_temp/mac"
rm -f "$BUILD_DIR/$APP_NAME.spec"

echo "[3/5] 开始打包..."
cd "$BUILD_DIR"

"$PYTHON" -m PyInstaller \
    --name="$APP_NAME" \
    --onefile \
    --windowed \
    --icon="$PROJECT_DIR/assets/icon.png" \
    --add-data="$PROJECT_DIR/voice_library.py:." \
    --add-data="$PROJECT_DIR/tts_engine.py:." \
    --add-data="$PROJECT_DIR/assets:assets" \
    --distpath="$BUILD_DIR/dist/mac" \
    --workpath="$BUILD_DIR/build_temp/mac" \
    --specpath="$BUILD_DIR/build_temp/mac" \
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
    --collect-all=kivymd \
    --osx-bundle-identifier=com.voiceforge.app \
    --clean \
    --noconfirm \
    "$PROJECT_DIR/main.py"

echo ""
echo "[4/5] 创建 DMG 安装包..."
DMG_DIR="$BUILD_DIR/dist/mac/dmg"
mkdir -p "$DMG_DIR"

# 如果 PyInstaller 生成了 .app 目录，复制到 DMG 目录
if [ -d "$BUILD_DIR/dist/mac/$APP_NAME.app" ]; then
    cp -R "$BUILD_DIR/dist/mac/$APP_NAME.app" "$DMG_DIR/"
fi

# 创建 Applications 快捷方式
ln -sf /Applications "$DMG_DIR/Applications"

hdiutil create \
    -volname "$APP_NAME" \
    -srcfolder "$DMG_DIR" \
    -ov \
    -format UDZO \
    "$BUILD_DIR/dist/mac/$APP_NAME.dmg" \
    2>/dev/null || {
    echo "警告: DMG 创建失败（可能因为 .app 为单文件），跳过"
    echo "单文件可执行文件位于: $BUILD_DIR/dist/mac/$APP_NAME"
}

echo ""
echo "[5/5] 打包完成！"
echo "输出文件:"
ls -la "$BUILD_DIR/dist/mac/" 2>/dev/null
echo ""
echo "分发方式:"
echo "  1. 压缩 .app 目录分发（用户解压后拖入 /Applications）"
echo "  2. 上传 DMG 到网盘"
echo "  3. 如需公证（notarization），使用:"
echo "     xcrun notarytool submit $APP_NAME.dmg --apple-id <ID> --team-id <TEAM> --wait"
