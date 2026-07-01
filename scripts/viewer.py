#!/usr/bin/env python3
"""本地日报渲染器。

浏览 github-trending/*.md，支持按日期切换、加星、删除（软删除可恢复）。
加星/删除状态存于 github-trending/viewer-state.json，MD 原文不动，
因此不影响 github_ai_trending.py 的月度统计正则解析。

用法：
    python scripts/viewer.py [port]   # 默认 8765，会自动打开浏览器
"""
import json
import re
import sys
import webbrowser
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "github-trending"
STATE_FILE = DATA_DIR / "viewer-state.json"
HTML_FILE = Path(__file__).resolve().parent / "viewer.html"

DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.md$")
# 编号标题块：## N. [name](url)
HEADER_RE = re.compile(
    r"^##\s+(\d+)\.\s+\[(.+?)\]\((https://github\.com/\S+?)\)\s*$", re.M
)
# 数据表行：| [url](url) | 语言 | 总⭐ | 今日新增⭐ |
ROW_RE = re.compile(
    r"\|\s*\[https://github\.com/\S+?\]\([^)]+\)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|"
)
DESC_RE = re.compile(r"^>\s*(.+?)\s*$", re.M)
TAGS_RE = re.compile(r"^\*\*Tags:\*\*\s*(.+?)\s*$", re.M)


def list_dates() -> list[str]:
    dates = []
    for p in DATA_DIR.glob("*.md"):
        m = DATE_RE.match(p.name)
        if m:
            dates.append(m.group(1))
    return sorted(dates, reverse=True)


def parse_report(date_str: str) -> dict:
    """解析单个日报为结构化数据。"""
    path = DATA_DIR / f"{date_str}.md"
    if not path.exists():
        return {"date": date_str, "projects": []}
    content = path.read_text(encoding="utf-8")

    # 切掉月度排名段落（其标题无编号，但避免干扰，截断到该段之前）
    cut = content.find("\n## 近一个月")
    body = content[:cut] if cut != -1 else content

    headers = list(HEADER_RE.finditer(body))
    projects = []
    for i, m in enumerate(headers):
        start = m.end()
        end = headers[i + 1].start() if i + 1 < len(headers) else len(body)
        chunk = body[start:end]

        desc_m = DESC_RE.search(chunk)
        row_m = ROW_RE.search(chunk)
        tags_m = TAGS_RE.search(chunk)

        language = total = today = ""
        if row_m:
            language = row_m.group(1).strip()
            total = row_m.group(2).strip()
            today = row_m.group(3).strip()

        projects.append({
            "rank": int(m.group(1)),
            "name": m.group(2).strip(),
            "url": m.group(3).strip(),
            "desc": desc_m.group(1).strip() if desc_m else "",
            "language": language,
            "total_stars": total,
            "today_stars": today,
            "tags": tags_m.group(1).strip() if tags_m else "",
        })
    return {"date": date_str, "projects": projects}


def compute_ranking(days: int = 30) -> dict:
    """近 N 天积分榜：每天第 r 名得 (31-r) 分，跨天按 URL 去重累加。"""
    dates = list_dates()  # 降序，dates[0] 为最新
    if not dates:
        return {"days": days, "files": [], "projects": []}
    anchor = date.fromisoformat(dates[0])
    start = anchor - timedelta(days=days)

    agg: dict[str, dict] = {}
    used = []
    for d in dates:  # 降序遍历，首次出现即为最新
        fd = date.fromisoformat(d)
        if fd < start or fd > anchor:
            continue
        used.append(d)
        for p in parse_report(d)["projects"]:
            score = max(0, 31 - p["rank"])
            tot_str = p["total_stars"].replace(",", "")
            tot = int(tot_str) if tot_str.isdigit() else 0
            e = agg.get(p["url"])
            if e is None:
                e = agg[p["url"]] = {
                    "name": p["name"], "url": p["url"], "language": p["language"],
                    "desc": p["desc"], "score": 0, "appearances": 0,
                    "best_rank": p["rank"], "max_total_stars": 0, "latest_date": d,
                }
            e["score"] += score
            e["appearances"] += 1
            e["best_rank"] = min(e["best_rank"], p["rank"])
            e["max_total_stars"] = max(e["max_total_stars"], tot)

    ranked = sorted(agg.values(),
                    key=lambda x: (-x["score"], -x["max_total_stars"], x["best_rank"]))
    for i, e in enumerate(ranked, 1):
        e["rank"] = i
    return {"days": days, "files": used, "projects": ranked}


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8"
    )


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code: int = 200) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def log_message(self, *args):  # 静音访问日志
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        route = parsed.path

        if route in ("/", "/index.html"):
            if not HTML_FILE.exists():
                return self._send(500, b"viewer.html missing", "text/plain")
            return self._send(200, HTML_FILE.read_bytes(),
                              "text/html; charset=utf-8")

        if route == "/api/files":
            return self._json(list_dates())

        if route == "/api/report":
            qs = parse_qs(parsed.query)
            date_str = (qs.get("date") or [""])[0]
            return self._json(parse_report(date_str))

        if route == "/api/ranking":
            qs = parse_qs(parsed.query)
            try:
                days = int((qs.get("days") or ["30"])[0])
            except ValueError:
                days = 30
            return self._json(compute_ranking(days))

        if route == "/api/state":
            return self._json(load_state())

        return self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if urlparse(self.path).path != "/api/state":
            return self._send(404, b"not found", "text/plain")
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            key = payload["key"]
            field = payload["field"]  # "starred" | "deleted"
            value = bool(payload["value"])
        except Exception as e:
            return self._json({"error": str(e)}, 400)
        if field not in ("starred", "deleted"):
            return self._json({"error": "bad field"}, 400)

        state = load_state()
        entry = state.setdefault(key, {})
        entry[field] = value
        # 清理全空记录，保持文件干净
        if not entry.get("starred") and not entry.get("deleted"):
            state.pop(key, None)
        save_state(state)
        return self._json({"ok": True})


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"📖 日报渲染器已启动：{url}")
    print("   按 Ctrl+C 停止")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


if __name__ == "__main__":
    main()
