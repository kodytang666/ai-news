# AI News 日报


## 功能

### github-trending
每日自动抓取 [GitHub Trending](https://github.com/trending) 中 AI 相关的热门项目（前 20），生成中文 Markdown 日报，并附带近一个月的 Star 总数排名。

### 本地渲染器（viewer）
一个零依赖的本地网页，用于浏览日报：支持按日期切换、加星 / 删除（状态永久保留）、以及「近 30 天积分榜」。详见下文 [本地渲染器](#本地渲染器浏览--加星--排行榜)。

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
# 或
npm run ai_trending
```

生成的日报文件在 `github-trending/YYYY-MM-DD.md`。

## 本地渲染器（浏览 / 加星 / 排行榜）

启动一个本地网页来浏览所有日报：

```bash
python scripts/viewer.py        # 默认 http://127.0.0.1:8765，会自动打开浏览器
python scripts/viewer.py 8900   # 指定端口
# 或
npm run preview
```

功能：

- **日期切换**：顶部下拉框选择任意一天的日报查看。
- **加星 / 删除**：每个项目可加星（★）或删除（🗑，软删除可恢复）。状态保存在 `github-trending/viewer-state.json`，**永久保留、可随 git 同步**，不会改动日报原文（因此不影响月度统计）。
- **筛选**：「只看加星」「显示已删除」。
- **近 30 天积分榜**：以最新数据日期为锚点，统计近 30 天日报；每天第 1 名记 30 分、第 2 名 29 分……依次递减，跨天按项目去重并累加分数。支持三种排序：
  - **最近上榜**（默认）：按最近一次上榜日期，同日按积分
  - **最高积分**：按累计总分
  - **最高 Star**：按历史最高总 ⭐

## 定时任务（LaunchAgent）

使用 `scripts/setup_launchd.sh` 管理定时任务，默认每天 **10:00** 自动执行，也支持自定义执行时间。

### 安装定时任务

```bash
# 默认每天 10:00
./scripts/setup_launchd.sh install

# 自定义时间（例如每天 8:00）
./scripts/setup_launchd.sh install 08:00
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
