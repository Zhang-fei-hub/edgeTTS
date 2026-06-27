#!/bin/bash
set -e
echo "============================================"
echo "  AI 智能配音工坊 - Android APK 打包"
echo "============================================"
echo ""

# ── 项目路径 ──────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
echo "项目目录: $PROJECT_DIR"
echo ""

# ── 环境检测 ──────────────────────────────────────────
check_command() {
    if ! command -v "$1" &>/dev/null; then
        echo "错误: 未找到 $1"
        return 1
    fi
    return 0
}

# ── 安装 buildozer ─────────────────────────────────────
echo "[1/6] 检查 buildozer..."
if ! check_command buildozer; then
    echo "  正在安装 buildozer..."
    pip3 install --user buildozer || {
        echo "错误: buildozer 安装失败"
        echo "  手动安装: pip3 install --user buildozer"
        exit 1
    }
fi

# ── 系统依赖检查 ──────────────────────────────────────
echo "[2/6] 检查系统依赖..."
MISSING_DEPS=""
for dep in git autoconf automake libtool pkg-config; do
    if ! command -v "$dep" &>/dev/null; then
        MISSING_DEPS="$MISSING_DEPS $dep"
    fi
done

if [ -n "$MISSING_DEPS" ]; then
    echo "  缺少系统依赖:$MISSING_DEPS"
    echo ""
    echo "  安装命令 (Ubuntu/Debian):"
    echo "    sudo apt install -y git autoconf automake libtool pkg-config"
    echo "    sudo apt install -y libltdl-dev libffi-dev libssl-dev"
    echo "    sudo apt install -y python3-pip python3-dev python3-setuptools"
    echo "    sudo apt install -y openjdk-17-jdk"
    echo "    sudo apt install -y libgles2-mesa-dev libegl1-mesa-dev"
    echo ""
    echo "  安装命令 (WSL2 / Ubuntu):"
    echo "    sudo apt update && sudo apt install -y git autoconf automake \\"
    echo "        libtool pkg-config libltdl-dev libffi-dev libssl-dev \\"
    echo "        python3-pip python3-dev python3-setuptools openjdk-17-jdk \\"
    echo "        libgles2-mesa-dev libegl1-mesa-dev zlib1g-dev cmake"
    echo ""
    echo "  然后重新运行此脚本"
    exit 1
fi

# ── 环境变量 ──────────────────────────────────────────
export JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-17-openjdk-amd64}"
if [ ! -d "$JAVA_HOME" ]; then
    # 尝试自动检测
    JAVA_HOME=$(readlink -f /usr/bin/java 2>/dev/null | sed 's:/bin/java::' 2>/dev/null || echo "")
    if [ -n "$JAVA_HOME" ]; then
        export JAVA_HOME
    else
        echo "警告: 未设置 JAVA_HOME，请手动指向 JDK 17+ 目录"
    fi
fi

# ── Android SDK 检查 ───────────────────────────────────
echo "[3/6] 检查 Android SDK..."
SDK_DIR="$HOME/.buildozer/android/platform/android-sdk"
if [ ! -d "$SDK_DIR" ]; then
    echo "  未找到本地 Android SDK（buildozer 将自动下载）"
    echo "  首次构建需要下载 ~1.5GB SDK + NDK，需要稳定网络"
    echo "  （后续构建会复用缓存）"
fi

# ── 清理 ──────────────────────────────────────────────
echo "[4/6] 清理旧构建..."
cd "$PROJECT_DIR"
rm -rf .buildozer/android/platform/build 2>/dev/null || true
rm -f bin/*.apk 2>/dev/null || true

# ── 构建 APK ───────────────────────────────────────────
echo "[5/6] 开始构建 APK（首次需要 20-40 分钟）..."
echo ""

# 将 build/ 目录下的 buildozer.spec 链接/复制到项目根
BUILDOZER_SPEC="$PROJECT_DIR/buildozer.spec"
cp "$SCRIPT_DIR/buildozer.spec" "$BUILDOZER_SPEC"

cd "$PROJECT_DIR"
buildozer -v android debug 2>&1 | while IFS= read -r line; do
    # 过滤并美化输出
    if [[ "$line" == *"ERROR"* ]] || [[ "$line" == *"error"* ]]; then
        echo "  [ERROR] $line"
    elif [[ "$line" == *"Downloading"* ]] || [[ "$line" == *"Compiling"* ]]; then
        echo "  $line"
    fi
done

BUILD_STATUS=${PIPESTATUS[0]}

if [ $BUILD_STATUS -ne 0 ]; then
    echo ""
    echo "================================================"
    echo "  构建失败！常见解决方案:"
    echo "================================================"
    echo "  1. 网络问题（下载 SDK/NDK 失败）:"
    echo "     → 设置代理: export HTTP_PROXY=http://proxy:port"
    echo "     → 或手动下载到 ~/.buildozer/android/platform/"
    echo ""
    echo "  2. 缺少 C 编译依赖:"
    echo "     → sudo apt install -y build-essential zlib1g-dev cmake"
    echo ""
    echo "  3. JDK 版本不兼容:"
    echo "     → 使用 JDK 17: sudo apt install openjdk-17-jdk"
    echo ""
    echo "  4. aiohttp recipe 编译失败:"
    echo "     → 编辑 ~/.buildozer/p4a-recipes/aiohttp/__init__.py"
    echo "     → 或降级 aiohttp 版本: aiohttp==3.9.0"
    echo ""
    echo "  5. 内存不足:"
    echo "     → 构建时关闭其他应用，至少需要 4GB RAM"
    echo "================================================"
    exit 1
fi

# ── 收集输出 ──────────────────────────────────────────
echo ""
echo "[6/6] 收集 APK..."
mkdir -p "$PROJECT_DIR/bin"

# buildozer 默认输出到项目根目录的 bin/
if ls "$PROJECT_DIR/bin/"*.apk 1>/dev/null 2>&1; then
    APK_COUNT=$(ls "$PROJECT_DIR/bin/"*.apk 2>/dev/null | wc -l)
    echo ""
    echo "============================================"
    echo "  构建成功！生成 $APK_COUNT 个 APK:"
    echo "============================================"
    ls -lh "$PROJECT_DIR/bin/"*.apk 2>/dev/null
    echo ""
    echo "分发方式:"
    echo "  1. 直接安装到手机:"
    echo "     adb install bin/voiceforge-*-debug.apk"
    echo ""
    echo "  2. 上传网盘分发 debug 版本"
    echo ""
    echo "  3. 发布 Release 版本（需签名）:"
    echo "     在 buildozer.spec 中设置 android.release = True"
    echo "     并配置 keystore 信息"
    echo ""
    echo "  4. 上传到 Google Play（需要 release 签名 + aab）:"
    echo "     buildozer android release"
else
    echo "  警告: 未找到 APK，检查构建日志"
    find "$PROJECT_DIR" -name "*.apk" -type f 2>/dev/null
fi

# 清理 buildozer.spec（避免污染项目根目录）
rm -f "$BUILDOZER_SPEC"
