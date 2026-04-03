# AI News 日报


## 功能

### github-trending
每日自动抓取 [GitHub Trending](https://github.com/trending) 中 AI 相关的热门项目（前 20），生成中文 Markdown 日报，并附带近一个月的 Star 总数排名。

## 快速开始

### 1. 配置环境变量

在项目根目录创建 `.env` 文件：

```bash
# OpenAI / 大模型翻译配置
OPENAI_API_KEY=sk-xxx
OPENAI_MODEL=gpt-4o-mini
OPENAI_API_URL=https://api.openai.com/v1/chat/completions
```

> 如果不配置 `OPENAI_API_KEY`，脚本会使用 MyMemory 免费翻译接口作为降级方案。

### 2. 安装依赖

```bash
pip install requests beautifulsoup4 python-dotenv
```

### 3. 手动运行
- github 今日热门项目日报
```bash
python scripts/github_ai_trending.py
```

生成的日报文件在 `github-trending/YYYY-MM-DD.md`。

## 定时任务（LaunchAgent）

使用 `scripts/setup_launchd.sh` 管理定时任务，默认每天 **10:00** 自动执行，也支持自定义执行时间。

### 安装定时任务

```bash
# 默认每天 10:00
./scripts/setup_launchd.sh install

# 自定义时间（例如每天 8:00）
./scripts/setup_launchd.sh install 08:00

# 每天 23:30 执行
./scripts/setup_launchd.sh install 23:30
```

安装后，即使电脑在指定时间处于休眠状态，唤醒后也会自动补执行。

### 查看状态

```bash
./scripts/setup_launchd.sh status
```

### 移除定时任务

```bash
./scripts/setup_launchd.sh uninstall
```

### 原理

脚本会在 `~/Library/LaunchAgents/` 下创建 plist 文件并通过 `launchctl` 注册。
