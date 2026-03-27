#!/bin/bash
# ────────────────────────────────────────────────────────
# GitHub AI Trending 日报 — LaunchAgent 管理脚本
# 用法:
#   ./setup_launchd.sh install   安装并启用定时任务（每天 10:00 执行）
#   ./setup_launchd.sh uninstall 移除定时任务
#   ./setup_launchd.sh status    查看任务状态
# ────────────────────────────────────────────────────────

set -euo pipefail

LABEL="com.ainews.github-ai-trending"
PLIST_PATH="$HOME/Library/LaunchAgents/${LABEL}.plist"

# 项目路径（脚本所在目录的上一级）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PYTHON_BIN="$(command -v python3)"
MAIN_SCRIPT="${SCRIPT_DIR}/github_ai_trending.py"

LOG_STDOUT="${SCRIPT_DIR}/github_ai_trending_stdout.log"
LOG_STDERR="${SCRIPT_DIR}/github_ai_trending_stderr.log"

# ── 安装 ──────────────────────────────────────────────
install() {
    # 确保 LaunchAgents 目录存在
    mkdir -p "$HOME/Library/LaunchAgents"

    # 如果已存在，先卸载
    if launchctl list 2>/dev/null | grep -q "$LABEL"; then
        echo "⚠️  检测到已有任务，先卸载旧任务..."
        launchctl bootout "gui/$(id -u)/${LABEL}" 2>/dev/null || true
    fi

    # 生成 plist
    cat > "$PLIST_PATH" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>${LABEL}</string>

    <key>ProgramArguments</key>
    <array>
        <string>${PYTHON_BIN}</string>
        <string>${MAIN_SCRIPT}</string>
    </array>

    <key>WorkingDirectory</key>
    <string>${PROJECT_DIR}</string>

    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin</string>
    </dict>

    <!-- 每天 10:00 执行 -->
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>10</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>

    <key>StandardOutPath</key>
    <string>${LOG_STDOUT}</string>

    <key>StandardErrorPath</key>
    <string>${LOG_STDERR}</string>
</dict>
</plist>
EOF

    # 加载任务
    launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH"

    echo "✅ 定时任务已安装并启用"
    echo "   Plist: $PLIST_PATH"
    echo "   计划:  每天 10:00 自动执行"
    echo "   日志:  $LOG_STDOUT"
    echo ""
    echo "提示: 如果电脑在 10:00 处于休眠/关机状态，唤醒后会自动补执行。"
}

# ── 卸载 ──────────────────────────────────────────────
uninstall() {
    if launchctl list 2>/dev/null | grep -q "$LABEL"; then
        launchctl bootout "gui/$(id -u)/${LABEL}" 2>/dev/null || true
        echo "✅ 定时任务已停止"
    else
        echo "ℹ️  定时任务未在运行"
    fi

    if [ -f "$PLIST_PATH" ]; then
        rm "$PLIST_PATH"
        echo "✅ Plist 文件已删除: $PLIST_PATH"
    else
        echo "ℹ️  Plist 文件不存在"
    fi
}

# ── 状态 ──────────────────────────────────────────────
status() {
    echo "── LaunchAgent 状态 ──"
    if [ -f "$PLIST_PATH" ]; then
        echo "Plist: $PLIST_PATH (存在)"
    else
        echo "Plist: 未安装"
        return
    fi

    if launchctl list 2>/dev/null | grep -q "$LABEL"; then
        echo "状态: 已加载运行中"
        launchctl list "$LABEL" 2>/dev/null || true
    else
        echo "状态: 未加载（plist 存在但未启用）"
    fi
}

# ── 入口 ──────────────────────────────────────────────
case "${1:-}" in
    install)
        install
        ;;
    uninstall)
        uninstall
        ;;
    status)
        status
        ;;
    *)
        echo "用法: $0 {install|uninstall|status}"
        exit 1
        ;;
esac
