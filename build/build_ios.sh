#!/bin/bash
set -e
echo "============================================"
echo "  AI 智能配音工坊 - iOS 打包"
echo "============================================"
echo "  注意: iOS 打包必须在 macOS + Xcode 上执行"
echo "============================================"
echo ""

# ── 项目路径 ──────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
BUILD_DIR="$SCRIPT_DIR/ios_build"
APP_NAME="AI配音工坊"

# ── 平台检查 ──────────────────────────────────────────
if [[ "$(uname)" != "Darwin" ]]; then
    echo "错误: iOS 打包必须在 macOS 上执行"
    exit 1
fi

if ! command -v xcodebuild &>/dev/null; then
    echo "错误: 未找到 Xcode，请先从 App Store 安装"
    exit 1
fi

# ── 检查 Xcode 许可证 ─────────────────────────────────
xcodebuild -license check 2>/dev/null || {
    echo "错误: 请先同意 Xcode 许可证: sudo xcodebuild -license accept"
    exit 1
}

# ── 工具链准备 ────────────────────────────────────────
echo "[1/6] 安装 kivy-ios 工具链..."
pip3 install -q kivy-ios || {
    echo "错误: kivy-ios 安装失败"
    exit 1
}

echo ""
echo "============================================"
echo "  重要: iOS 依赖限制"
echo "============================================"
echo "  kivy-ios 仅内置了以下库的编译配方(recipes):"
echo "    - kivy, sdl2, python, freetype, etc."
echo ""
echo "  本项目使用了以下需要 C 扩展的库:"
echo "    - kivymd    → 需要自定义 recipe（已提供模板）"
echo "    - edge-tts  → 依赖 aiohttp，含 C 扩展"
echo "    - aiohttp   → 依赖 multidict, yarl（大量 C 扩展）"
echo "    - pydub     → 纯 Python，可以直接使用"
echo ""
echo "  推荐方案:"
echo "    将语音合成部分改为调用服务端 API"
echo "    客户端只做 UI 和音频播放"
echo "============================================"
echo ""

# ── 创建自定义 recipes ────────────────────────────────
echo "[2/6] 创建自定义 recipes..."
RECIPES_DIR="$HOME/.kivy-ios/recipes"
mkdir -p "$RECIPES_DIR/kivymd"
mkdir -p "$RECIPES_DIR/pydub"

# kivymd recipe
cat > "$RECIPES_DIR/kivymd/__init__.py" << 'RECIPE'
from kivy_ios.toolchain import PythonRecipe

class KivyMDRecipe(PythonRecipe):
    version = "2.0.0"
    url = "https://github.com/kivymd/KivyMD/archive/refs/tags/2.0.0.tar.gz"
    depends = ["kivy", "pillow"]
    archs = ["arm64"]

recipe = KivyMDRecipe()
RECIPE

# pydub recipe (pure Python, but needs FFmpeg at runtime — we skip that for now)
cat > "$RECIPES_DIR/pydub/__init__.py" << 'RECIPE'
from kivy_ios.toolchain import PythonRecipe

class PydubRecipe(PythonRecipe):
    version = "0.25.1"
    url = "https://pypi.python.org/packages/source/p/pydub/pydub-0.25.1.tar.gz"
    depends = []
    archs = ["arm64"]

recipe = PydubRecipe()
RECIPE

echo "  Recipes 已创建到 $RECIPES_DIR"

# ── 编译工具链 ────────────────────────────────────────
echo ""
echo "[3/6] 编译 Python + Kivy for iOS（首次需要 30-60 分钟）..."
cd "$PROJECT_DIR"

# 只编译有官方/自定义 recipe 的库
# edge-tts 需要 aiohttp → C 扩展，无法直接编译
# 这里先将纯 Python 依赖打包进应用
toolchain build kivy kivymd pydub || {
    echo ""
    echo "================================================"
    echo "  编译失败 — 可能的原因和解决方案:"
    echo "================================================"
    echo "  1. kivymd recipe 版本不匹配 → 检查 KivyMD 版本"
    echo "  2. 缺少系统依赖 → brew install autoconf automake libtool"
    echo "  3. Xcode 版本太新/太旧 → 需要 Xcode 14+"
    echo ""
    echo "  如果反复失败，建议改用 WebView 方案打包:"
    echo "    将 Kivy 替换为 Flask + WebView"
    echo "================================================"
    exit 1
}

# ── 创建 Xcode 项目 ───────────────────────────────────
echo ""
echo "[4/6] 创建 Xcode 项目..."
rm -rf "${APP_NAME}-ios"
toolchain create "$APP_NAME" "$PROJECT_DIR"
cd "${APP_NAME}-ios"

echo "[5/6] 配置项目..."
# 复制源码
cp "$PROJECT_DIR/main.py" .
cp "$PROJECT_DIR/tts_engine.py" .
cp "$PROJECT_DIR/voice_library.py" .
cp -r "$PROJECT_DIR/assets" . 2>/dev/null || true

# 将 edge-tts 和其依赖作为本地 Python 包手动复制
# （纯 Python 部分可以用 pip install --target 安装后复制）
echo "  安装 edge-tts 纯 Python 依赖到项目目录..."
mkdir -p lib
pip3 install --target=lib edge-tts pydub 2>/dev/null || {
    echo "  警告: pip install --target 失败，可能需要手动处理依赖"
}

# ── 创建 exportOptions.plist ──────────────────────────
cat > exportOptions.plist << 'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>method</key>
    <string>development</string>
    <key>teamID</key>
    <string></string>
    <key>compileBitcode</key>
    <false/>
    <key>stripSwiftSymbols</key>
    <true/>
</dict>
</plist>
PLIST

# ── 构建 .ipa ─────────────────────────────────────────
echo ""
echo "[6/6] 构建 .ipa..."
xcodebuild \
    -project "${APP_NAME}.xcodeproj" \
    -scheme "$APP_NAME" \
    -configuration Release \
    -archivePath "$BUILD_DIR/${APP_NAME}.xcarchive" \
    archive \
    2>&1 | tail -20

if [ $? -eq 0 ] && [ -d "$BUILD_DIR/${APP_NAME}.xcarchive" ]; then
    xcodebuild -exportArchive \
        -archivePath "$BUILD_DIR/${APP_NAME}.xcarchive" \
        -exportOptionsPlist exportOptions.plist \
        -exportPath "$BUILD_DIR"

    echo ""
    echo "============================================"
    echo "  打包完成！"
    echo "  输出文件: $BUILD_DIR/${APP_NAME}.ipa"
    echo "============================================"
    echo "分发方式:"
    echo "  1. 上传到 App Store Connect（需要付费开发者账号）"
    echo "  2. 使用 TestFlight 内测"
    echo "  3. 企业签名后放到网盘分发"
else
    echo ""
    echo "============================================"
    echo "  Xcode 构建失败"
    echo "============================================"
    echo "  常见原因:"
    echo "  1. 缺少 Apple Developer 账号配置"
    echo "  2. Signing & Capabilities 需要手动在 Xcode 中设置"
    echo "  3. C 扩展依赖 (aiohttp) 未正确交叉编译"
    echo ""
    echo "  手动修复步骤:"
    echo "  1. 用 Xcode 打开 ${APP_NAME}-ios/${APP_NAME}.xcodeproj"
    echo "  2. 选择团队: Signing & Capabilities → Team"
    echo "  3. 修改 Bundle Identifier 为你的包名"
    echo "  4. 直接使用 Xcode 构建和部署到设备"
    echo ""
    echo "  注意: 如需完整功能，建议将 TTS 改为服务端调用"
fi
