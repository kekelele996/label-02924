#!/bin/bash
set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="$SCRIPT_DIR/backend-app"
cd "$APP_DIR"

REQUIRED_PYTHON_VERSION="3.9.0"
TARGET_PYTHON_VERSION="3.12"
VENV_DIR=".venv"
APP_NAME="星际飞行大战"

echo "============================================"
echo "  $APP_NAME - 一键启动脚本"
echo "============================================"
echo ""

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

version_gte() {
    local v1=$(echo "$1" | sed 's/^v//' | sed 's/[^0-9.]//g')
    local v2=$(echo "$2" | sed 's/^v//' | sed 's/[^0-9.]//g')
    if [[ "$(printf '%s\n%s' "$v2" "$v1" | sort -V | head -n1)" == "$v2" ]]; then
        return 0
    else
        return 1
    fi
}

print_ok() { echo "  ✓ $1"; }
print_fail() { echo "  ✗ $1"; }
print_info() { echo "  → $1"; }

echo "[1/3] 检测 Python 环境..."

python_cmd=""
if command_exists python3; then
    python_cmd="python3"
elif command_exists python; then
    python_cmd="python"
fi

if [[ -z "$python_cmd" ]]; then
    print_fail "Python 未安装"
    print_info "正在安装 Python $TARGET_PYTHON_VERSION..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        if command_exists brew; then
            brew install python@$TARGET_PYTHON_VERSION
        else
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
            if [[ -f "/opt/homebrew/bin/brew" ]]; then
                eval "$(/opt/homebrew/bin/brew shellenv)"
            fi
            brew install python@$TARGET_PYTHON_VERSION
        fi
        python_cmd="python3"
    elif command_exists apt-get; then
        sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv
        python_cmd="python3"
    else
        print_fail "请手动安装 Python >= $REQUIRED_PYTHON_VERSION"
        exit 1
    fi
fi

current_version=$($python_cmd --version 2>&1 | awk '{print $2}')
if version_gte "$current_version" "$REQUIRED_PYTHON_VERSION"; then
    print_ok "Python $current_version"
else
    print_fail "Python $current_version 版本过低（需要 >= $REQUIRED_PYTHON_VERSION）"
    exit 1
fi

echo ""
echo "[2/3] 配置虚拟环境与依赖..."

if [[ ! -d "$VENV_DIR" ]]; then
    print_info "创建虚拟环境: $VENV_DIR"
    $python_cmd -m venv "$VENV_DIR"
    print_ok "虚拟环境创建完成"
else
    print_ok "虚拟环境已存在"
fi

source "$VENV_DIR/bin/activate"
print_ok "虚拟环境已激活"

pip install --upgrade pip -q 2>/dev/null
pip install -r requirements.txt -q 2>/dev/null
print_ok "依赖安装完成 (pygame)"

echo ""
echo "[3/3] 启动游戏..."
echo ""
echo "=========================================="
echo "  操作说明："
echo "  方向键/WASD  移动飞机"
echo "  空格/自动     射击"
echo "  B            使用炸弹清屏"
echo "  ESC          暂停游戏"
echo "  M            静音切换"
echo "=========================================="
echo ""

export LANG=zh_CN.UTF-8
export LC_ALL=zh_CN.UTF-8

$VENV_DIR/bin/python src/main.py
