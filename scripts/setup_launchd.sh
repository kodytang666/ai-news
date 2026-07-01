#!/bin/bash
# ────────────────────────────────────────────────────────
# GitHub AI Trending 日报 — LaunchAgent 管理脚本
# 用法:
#   ./setup_launchd.sh install          安装定时任务（默认每天 10:00）
#   ./setup_launchd.sh install 08:00    安装定时任务（自定义时间）
#   ./setup_launchd.sh uninstall        移除定时任务
#   ./setup_launchd.sh status           查看任务状态
# ────────────────────────────────────────────────────────

set -euo pipefail

LABEL="com.ainews.github-ai-trending"
PLIST_PATH="$HOME/Library/LaunchAgents/${LABEL}.plist"

# 项目路径（脚本所在目录的上一级）
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
MAIN_SCRIPT="${SCRIPT_DIR}/github_ai_trending.py"

LOG_STDOUT="${SCRIPT_DIR}/logs/github_ai_trending_stdout.log"
LOG_STDERR="${SCRIPT_DIR}/logs/github_ai_trending_stderr.log"

# 查找 Python 路径：优先 pyenv，其次系统
find_python() {
    local pyenv_python="$HOME/.pyenv/shims/python3"
    if [ -x "$pyenv_python" ]; then
        # 解析 pyenv 实际路径
        local real_python
        real_python="$(PYENV_VERSION= pyenv which python3 2>/dev/null || true)"
        if [ -n "$real_python" ] && [ -x "$real_python" ]; then
            echo "$real_python"
            return
        fi
    fi
    command -v python3
}

PYTHON_BIN="$(find_python)"

# ── 安装 ──────────────────────────────────────────────
install() {
    local time_arg="${1:-10:00}"

    # 解析 HH:MM 格式
    if [[ ! "$time_arg" =~ ^([0-1]?[0-9]|2[0-3]):([0-5][0-9])$ ]]; then
        echo "❌ 时间格式错误: $time_arg（应为 HH:MM，如 08:00 或 23:30）"
        exit 1
    fi

    local hour=$((10#${BASH_REMATCH[1]}))
    local minute=$((10#${BASH_REMATCH[2]}))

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

    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>${hour}</integer>
        <key>Minute</key>
        <integer>${minute}</integer>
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

    printf "✅ 定时任务已安装并启用\n"
    printf "   Python:  %s\n" "$PYTHON_BIN"
    printf "   Plist:   %s\n" "$PLIST_PATH"
    printf "   计划:    每天 %02d:%02d 自动执行\n" "$hour" "$minute"
    printf "   日志:    %s\n\n" "$LOG_STDOUT"
    echo "提示: 如果电脑在指定时间处于休眠/关机状态，唤醒后会自动补执行。"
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
        install "${2:-10:00}"
        ;;
    uninstall)
        uninstall
        ;;
    status)
        status
        ;;
    *)
        echo "用法: $0 {install [HH:MM]|uninstall|status}"
        echo "  install          安装定时任务（默认 10:00）"
        echo "  install 08:00    自定义执行时间"
        echo "  uninstall        移除定时任务"
        echo "  status           查看任务状态"
        exit 1
        ;;
esac
