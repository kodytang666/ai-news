# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概览

每日抓取 GitHub Trending 中 AI 相关项目，翻译描述后生成中文 Markdown 日报，并附带近一个月的 Star 排名。核心是单个 Python 脚本 [scripts/github_ai_trending.py](scripts/github_ai_trending.py)，无框架、无测试套件。

## 常用命令

```bash
# 安装依赖
pip install requests beautifulsoup4 python-dotenv

# 手动运行（生成 github-trending/YYYY-MM-DD.md）
python scripts/github_ai_trending.py

# 启动本地日报渲染器（浏览/加星/删除，默认 http://127.0.0.1:8765）
python scripts/viewer.py [port]

# 定时任务（macOS launchd，默认每天 10:00）
./scripts/setup_launchd.sh install [HH:MM]
./scripts/setup_launchd.sh status
./scripts/setup_launchd.sh uninstall
```

环境变量在项目根目录 `.env`：`OPENAI_API_KEY`、`OPENAI_MODEL`、`OPENAI_API_URL`。未配置 `OPENAI_API_KEY` 时降级使用 MyMemory 免费翻译接口。

## 架构要点

执行流程（`main`）：`fetch_ai_projects` 抓取并过滤 → `generate_markdown` 生成日报（内部调用翻译与月度统计）→ 写入 `github-trending/`。

**关键耦合：日报格式与月度统计的正则解析互相绑定。** `generate_monthly_ranking` → `parse_daily_report` 用正则（[github_ai_trending.py:225](scripts/github_ai_trending.py#L225)）重新解析历史 `.md` 文件来累计排名，而非存数据库。该正则严格依赖 `generate_markdown`（[github_ai_trending.py:320](scripts/github_ai_trending.py#L320)）输出的 `## N. [name](url)` 标题块和表格列结构。**修改日报的 Markdown 输出格式时，必须同步更新该解析正则，否则历史数据会静默丢失。**

其他要点：
- **AI 项目过滤**：`is_ai_related` 用 `AI_KEYWORDS` 关键词列表匹配项目名/描述/topics；抓取源为 `TRENDING_URLS`（daily 总榜 + python + jupyter）。调整收录范围改这两处。
- **排序与限额**：日报按「今日新增 ⭐」降序取前 `MAX_PROJECTS`(20)；月度排名按累计 `max_stars` 取前 `MONTHLY_TOP_N`(15)，窗口为近 30 天。
- **翻译降级链**：OpenAI 失败 → MyMemory 免费接口 → 保留英文原文，全程不中断生成。
- **路径基准**：所有路径以 `PROJECT_ROOT`（脚本父目录的上级）为基准；`run_github_ai_trending.sh` 含硬编码的绝对路径与 pyenv Python，迁移目录时需更新。
- **日志**：写入 `scripts/logs/`（已 gitignore）。
