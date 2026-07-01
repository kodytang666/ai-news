#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub AI 热门项目日报生成器
每天抓取 GitHub Trending 中 AI 相关项目（取前 20），生成 Markdown 文件
并统计近一个月的 AI 热门项目 star 总数排名
"""

import os
import re
import sys
import glob
import logging
from datetime import datetime, date, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# ── 加载 .env ─────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# ── 配置 ──────────────────────────────────────────────
OUTPUT_DIR = PROJECT_ROOT / "github-trending"
LOG_FILE = PROJECT_ROOT / "scripts" / "logs" / "github_ai_trending.log"

OPENAI_API_URL = os.getenv("OPENAI_API_URL", "https://api.openai.com/v1/chat/completions")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()

MAX_PROJECTS = 20  # 只收录排名前 20 的项目
MONTHLY_TOP_N = 15  # 月度排名展示前 15

# AI 相关关键词（匹配项目名称、描述、topics）
AI_KEYWORDS = [
    "ai", "llm", "gpt", "claude", "gemini", "mistral",
    "machine learning", "deep learning", "neural", "transformer",
    "diffusion", "stable diffusion", "embedding", "rag",
    "agent", "copilot", "chatbot", "nlp", "computer vision",
    "reinforcement learning", "fine-tun", "inference", "multimodal",
    "vector", "langchain", "openai", "huggingface", "vllm",
    "ollama", "lora", "quantiz", "generative", "foundation model",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

TRENDING_URLS = [
    "https://github.com/trending?since=daily&spoken_language_code=",
    "https://github.com/trending/python?since=daily",
    "https://github.com/trending/jupyter-notebook?since=daily",
]
# ─────────────────────────────────────────────────────

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def translate_to_chinese(text: str) -> str:
    if not text:
        return ""

    def translate_with_free_api(source_text: str) -> str:
        try:
            resp = requests.get(
                "https://api.mymemory.translated.net/get",
                params={"q": source_text, "langpair": "en|zh-CN"},
                timeout=20,
            )
            resp.raise_for_status()
            data = resp.json()
            translated = (
                data.get("responseData", {}).get("translatedText", "").strip()
            )
            if "INVALID SOURCE LANGUAGE" in translated.upper():
                return source_text
            return translated if translated else source_text
        except Exception as e:
            logger.warning(f"免费翻译接口失败，保留原文: {e}")
            return source_text

    if not OPENAI_API_KEY:
        return translate_with_free_api(text)

    payload = {
        "model": OPENAI_MODEL,
        "temperature": 0.1,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是专业技术翻译。将用户提供的 GitHub 项目描述翻译为简体中文。"
                    "保留专有名词、框架名、缩写（如 RAG/LLM/GPU）和技术语义，不要添加解释。"
                ),
            },
            {"role": "user", "content": text},
        ],
    }
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        resp = requests.post(
            OPENAI_API_URL,
            headers=headers,
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        translated = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )
        return translated if translated else text
    except Exception as e:
        logger.warning(f"OpenAI 翻译失败，尝试免费翻译接口: {e}")
        return translate_with_free_api(text)


def is_ai_related(name: str, description: str, topics: list[str]) -> bool:
    text = " ".join([name, description] + topics).lower()
    return any(kw in text for kw in AI_KEYWORDS)


def parse_trending_page(url: str) -> list[dict]:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except Exception as e:
        logger.warning(f"请求失败 {url}: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    articles = soup.select("article.Box-row")
    projects = []

    for article in articles:
        try:
            h2 = article.select_one("h2 a")
            if not h2:
                continue
            repo_path = h2.get("href", "").strip("/")
            full_url = f"https://github.com/{repo_path}"
            name = repo_path.replace("/", " / ")

            p = article.select_one("p")
            description = p.get_text(strip=True) if p else ""

            topics = [t.get_text(strip=True) for t in article.select("a.topic-tag")]

            star_el = article.select_one("a[href$='/stargazers']")
            stars = star_el.get_text(strip=True).replace(",", "") if star_el else "0"

            today_el = article.select_one("span.d-inline-block.float-sm-right")
            today_stars = "0"
            if today_el:
                m = re.search(r"([\d,]+)\s+stars today", today_el.get_text())
                today_stars = m.group(1).replace(",", "") if m else "0"

            lang_el = article.select_one("span[itemprop='programmingLanguage']")
            language = lang_el.get_text(strip=True) if lang_el else ""

            projects.append({
                "repo_path": repo_path,
                "name": name,
                "url": full_url,
                "description": description,
                "topics": topics,
                "stars": stars,
                "today_stars": int(today_stars) if today_stars.isdigit() else 0,
                "language": language,
            })
        except Exception as e:
            logger.warning(f"解析项目失败: {e}")
            continue

    return projects


def fetch_ai_projects() -> list[dict]:
    seen = set()
    all_projects = []

    for url in TRENDING_URLS:
        projects = parse_trending_page(url)
        for p in projects:
            if p["repo_path"] not in seen and is_ai_related(
                p["name"], p["description"], p["topics"]
            ):
                seen.add(p["repo_path"])
                all_projects.append(p)

    # 按今日新增 stars 降序，只取前 MAX_PROJECTS 个
    all_projects.sort(key=lambda x: x["today_stars"], reverse=True)
    return all_projects[:MAX_PROJECTS]


# ── 月度统计 ──────────────────────────────────────────

def parse_daily_report(filepath: str) -> list[dict]:
    """从已有日报 Markdown 中解析项目信息"""
    projects = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # 匹配 ## N. [owner / repo](url) 块
        block_pattern = re.compile(
            r"##\s+\d+\.\s+\[(.+?)\]\((https://github\.com/\S+?)\)"
            r".*?"
            r"\|\s*https://github\.com/\S+\s*\|[^|]*\|\s*([\d,]+)\s*\|\s*([+\d,N/A]+)\s*\|",
            re.DOTALL,
        )

        for m in block_pattern.finditer(content):
            name = m.group(1).strip()
            url = m.group(2).strip()
            total_stars_str = m.group(3).replace(",", "").strip()
            today_stars_str = m.group(4).replace(",", "").replace("+", "").strip()

            total_stars = int(total_stars_str) if total_stars_str.isdigit() else 0
            today_stars = int(today_stars_str) if today_stars_str.isdigit() else 0

            projects.append({
                "name": name,
                "url": url,
                "total_stars": total_stars,
                "today_stars": today_stars,
            })
    except Exception as e:
        logger.warning(f"解析日报失败 {filepath}: {e}")

    return projects


def generate_monthly_ranking(today: date) -> str:
    """统计近一个月日报中所有项目的 star 总数排名"""
    one_month_ago = today - timedelta(days=30)

    report_files = sorted(glob.glob(str(OUTPUT_DIR / "*.md")))

    # 汇总：repo_url -> { name, total_stars(最新), appearances }
    repo_stats: dict[str, dict] = {}

    for filepath in report_files:
        filename = os.path.basename(filepath)
        # 提取日期
        date_match = re.match(r"(\d{4}-\d{2}-\d{2})\.md$", filename)
        if not date_match:
            continue
        file_date = date.fromisoformat(date_match.group(1))
        if file_date < one_month_ago or file_date > today:
            continue

        projects = parse_daily_report(filepath)
        for p in projects:
            url = p["url"]
            if url not in repo_stats:
                repo_stats[url] = {
                    "name": p["name"],
                    "url": url,
                    "max_stars": p["total_stars"],
                    "appearances": 0,
                    "total_today_stars": 0,
                }
            stats = repo_stats[url]
            stats["appearances"] += 1
            stats["total_today_stars"] += p["today_stars"]
            # 保留最大的 total_stars 作为最新值
            if p["total_stars"] > stats["max_stars"]:
                stats["max_stars"] = p["total_stars"]

    if not repo_stats:
        return ""

    # 按 max_stars 降序排名
    ranked = sorted(repo_stats.values(), key=lambda x: x["max_stars"], reverse=True)
    ranked = ranked[:MONTHLY_TOP_N]

    lines = [
        "",
        "---",
        "",
        f"## 近一个月 AI 热门项目 Star 总数排名（{one_month_ago.strftime('%m/%d')} ~ {today.strftime('%m/%d')}）",
        "",
        "| 排名 | 项目 | 总 ⭐ | 上榜天数 | 月累计新增 ⭐ |",
        "|:----:|------|------:|:-------:|------------:|",
    ]

    for i, s in enumerate(ranked, 1):
        total_str = f"{s['max_stars']:,}"
        today_sum = f"+{s['total_today_stars']:,}" if s["total_today_stars"] > 0 else "—"
        lines.append(
            f"| {i} | [{s['name']}]({s['url']}) | {total_str} | {s['appearances']} | {today_sum} |"
        )

    lines.append("")
    return "\n".join(lines)


# ── 生成日报 ──────────────────────────────────────────

def generate_markdown(projects: list[dict], today: date) -> str:
    date_str = today.strftime("%Y-%m-%d")
    lines = [
        f"# GitHub AI 热门项目日报 · {date_str}",
        "",
        f"> 数据来源：[GitHub Trending](https://github.com/trending)  ",
        f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"> 共收录 **{len(projects)}** 个 AI 相关项目（取 Trending 前 {MAX_PROJECTS}），按今日新增 ⭐ 排序",
        "",
        "---",
        "",
    ]

    if not projects:
        lines.append("> 今日暂无数据，请检查网络或 GitHub 是否可访问。")
        return "\n".join(lines)

    for i, p in enumerate(projects, 1):
        today_stars = f"+{p['today_stars']:,}" if p["today_stars"] > 0 else "N/A"
        total_stars = f"{int(p['stars']):,}" if p["stars"].isdigit() else p["stars"]

        lines += [
            f"## {i}. [{p['name']}]({p['url']})",
            "",
        ]
        if p["description"]:
            desc_zh = translate_to_chinese(p["description"])
            lines += [f"> {desc_zh}", ""]

        lines += [
            f"| 项目地址 | 编程语言 | 总 ⭐ | 今日新增 ⭐ |",
            f"|---------|---------|------|-----------|",
            f"| [{p['url']}]({p['url']}) | {p['language'] or '—'} | {total_stars} | {today_stars} |",
            "",
        ]

        if p["topics"]:
            tags = " ".join(f"`{t}`" for t in p["topics"])
            lines += [f"**Tags:** {tags}", ""]

        lines.append("---")
        lines.append("")

    # 追加月度排名
    monthly = generate_monthly_ranking(today)
    if monthly:
        lines.append(monthly)

    return "\n".join(lines)


def main():
    logger.info("开始抓取 GitHub AI Trending 项目")
    if OPENAI_API_KEY:
        logger.info("已启用项目描述翻译（OpenAI）")
    else:
        logger.info("未检测到 OPENAI_API_KEY，项目描述将保留原文")

    projects = fetch_ai_projects()
    logger.info(f"共找到 {len(projects)} 个 AI 相关项目（限制前 {MAX_PROJECTS}）")

    today = date.today()
    md_content = generate_markdown(projects, today)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{today.strftime('%Y-%m-%d')}.md"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    logger.info(f"文件已写入：{output_path}")
    print(f"✅ 完成！共收录 {len(projects)} 个项目 → {output_path}")


if __name__ == "__main__":
    main()
