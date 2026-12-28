#!/usr/bin/env python3
"""采集「科技爱好者日刊」候选素材：Hacker News 头版 + GitHub Trending + 科技 RSS。

用法：
  python3 scripts/collect_sources.py            # 打印摘要并写 state/candidates.json
  python3 scripts/collect_sources.py --quiet    # 只写文件
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import html as html_lib
import json
import re
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

import requests

from netutil import ensure_network

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "state" / "candidates.json"
CST = timezone(timedelta(hours=8))

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
HEADERS = {"User-Agent": UA, "Accept": "*/*"}

FEEDS = [
    ("少数派", "https://sspai.com/feed", "zh"),
    ("IT之家", "https://www.ithome.com/rss/", "zh"),
    ("爱范儿", "https://www.ifanr.com/feed", "zh"),
    ("Solidot", "https://www.solidot.org/index.rss", "zh"),
    ("The Verge", "https://www.theverge.com/rss/index.xml", "en"),
    ("TechCrunch", "https://techcrunch.com/feed/", "en"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index", "en"),
    ("The Register", "https://www.theregister.com/headlines.atom", "en"),
    ("WIRED", "https://www.wired.com/feed/rss", "en"),
    ("GitHub Blog", "https://github.blog/feed/", "en"),
]

MAX_PER_FEED = 20       # 存 JSON
DIGEST_PER_FEED = 6     # 打印摘要
DIGEST_HN = 18
DIGEST_TRENDING = 15


def clean_text(s: str | None, limit: int = 400) -> str:
    if not s:
        return ""
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html_lib.unescape(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit]


def now_iso() -> str:
    return datetime.now(CST).strftime("%Y-%m-%dT%H:%M:%S+08:00")


def fetch_hn(limit: int = 40) -> list[dict]:
    ids = requests.get(
        "https://hacker-news.firebaseio.com/v0/topstories.json", headers=HEADERS, timeout=20
    ).json()[:limit]

    def get_item(i):
        for _ in range(2):
            try:
                r = requests.get(
                    f"https://hacker-news.firebaseio.com/v0/item/{i}.json",
                    headers=HEADERS,
                    timeout=20,
                )
                return r.json()
            except Exception:
                time.sleep(1)
        return None

    with cf.ThreadPoolExecutor(max_workers=12) as pool:
        items = [x for x in pool.map(get_item, ids) if x]

    out = []
    for it in items:
        if it.get("type") != "story":
            continue
        url = it.get("url") or f"https://news.ycombinator.com/item?id={it.get('id')}"
        out.append(
            {
                "source": "Hacker News",
                "title": it.get("title", ""),
                "url": url,
                "summary": "",
                "meta": f"{it.get('score', 0)} points · {it.get('descendants', 0)} comments · by {it.get('by', '')}",
                "score": it.get("score", 0),
                "time": datetime.fromtimestamp(it.get("time", 0), CST).strftime("%Y-%m-%dT%H:%M:%S+08:00"),
            }
        )
    out.sort(key=lambda x: -x["score"])
    return out


def fetch_github_trending() -> list[dict]:
    r = requests.get(
        "https://github.com/trending?since=daily", headers=HEADERS, timeout=25
    )
    r.raise_for_status()
    blocks = re.findall(r'<article class="Box-row">(.*?)</article>', r.text, re.S)
    out = []
    for b in blocks:
        m = re.search(r'<h2[^>]*>.*?href="(/[^"/]+/[^"/?#]+)"', b, re.S)
        if not m:
            continue
        repo = m.group(1).strip("/")
        dm = re.search(r"<p(?:\s[^>]*)?>(.*?)</p>", b, re.S)
        desc = clean_text(dm.group(1)) if dm else ""
        lm = re.search(r'itemprop="programmingLanguage">\s*([^<]+?)\s*<', b)
        lang = lm.group(1).strip() if lm else ""
        sm = re.search(r"([\d,]+)\s*stars\s*today", b)
        stars_today = sm.group(1) if sm else ""
        out.append(
            {
                "source": "GitHub Trending",
                "title": repo,
                "url": f"https://github.com/{repo}",
                "summary": desc,
                "meta": " · ".join(x for x in [lang, f"+{stars_today} stars today" if stars_today else ""] if x),
                "time": now_iso(),
            }
        )
    return out


def _find_text(el, names):
    for name in names:
        for child in el:
            if child.tag.split("}")[-1].lower() == name:
                if child.text and child.text.strip():
                    return child.text.strip()
    return ""


def _atom_link(el) -> str:
    for child in el:
        if child.tag.split("}")[-1].lower() == "link":
            href = child.attrib.get("href")
            rel = child.attrib.get("rel", "alternate")
            if href and rel == "alternate":
                return href
    return ""


def parse_feed(source: str, url: str, lang: str):
    r = requests.get(url, headers=HEADERS, timeout=25)
    r.raise_for_status()
    root = ET.fromstring(r.content)
    items = []
    tag = root.tag.split("}")[-1].lower()
    if tag == "feed":
        entries = [c for c in root if c.tag.split("}")[-1].lower() == "entry"]
        for e in entries[:MAX_PER_FEED]:
            title = clean_text(_find_text(e, ["title"]), 200)
            link = _atom_link(e)
            summ = clean_text(_find_text(e, ["summary", "content"]), 400)
            date = clean_text(_find_text(e, ["updated", "published"]), 40)
            if title and link:
                items.append({"source": source, "title": title, "url": link, "summary": summ, "meta": date, "lang": lang})
    else:
        channel = root.find("channel")
        entries = [] if channel is None else [c for c in channel if c.tag.split("}")[-1].lower() == "item"]
        for e in entries[:MAX_PER_FEED]:
            title = clean_text(_find_text(e, ["title"]), 200)
            link = _find_text(e, ["link"]) or _find_text(e, ["guid"])
            summ = clean_text(_find_text(e, ["description", "encoded", "summary"]), 400)
            date = clean_text(_find_text(e, ["pubdate", "date"]), 40)
            if title and link:
                items.append({"source": source, "title": title, "url": link, "summary": summ, "meta": date, "lang": lang})
    return items


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    ensure_network()

    all_items = []
    stats = {}

    try:
        hn = fetch_hn(40)
        all_items.extend(hn)
        stats["Hacker News"] = len(hn)
    except Exception as e:  # noqa: BLE001
        stats["Hacker News"] = f"失败: {e}"
        hn = []

    try:
        gh = fetch_github_trending()
        all_items.extend(gh)
        stats["GitHub Trending"] = len(gh)
    except Exception as e:  # noqa: BLE001
        stats["GitHub Trending"] = f"失败: {e}"
        gh = []

    feeds_map = {}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(parse_feed, name, url, lang): name for name, url, lang in FEEDS}
        for fut in cf.as_completed(futs):
            name = futs[fut]
            try:
                items = fut.result()
                all_items.extend(items)
                feeds_map[name] = items
                stats[name] = len(items)
            except Exception as e:  # noqa: BLE001
                stats[name] = f"失败: {e}"

    # 去重（URL 归一化）
    seen = set()
    deduped = []
    for it in all_items:
        key = re.sub(r"[?#].*$", "", it["url"]).rstrip("/").lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(it)

    payload = {"date": datetime.now(CST).strftime("%Y-%m-%d"), "generated_at": now_iso(), "stats": stats, "items": deduped}
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    if args.quiet:
        print(f"wrote {OUT_PATH} ({len(deduped)} items)")
        return 0

    print(f"# 候选素材 {payload['date']} · {len(deduped)} 条")
    print("来源：", " | ".join(f"{k}={v}" for k, v in stats.items()))
    print()
    print("## Hacker News 头版（按分数）")
    for it in hn[:DIGEST_HN]:
        print(f"- [{it['score']}分] {it['title']} | {it['url']}")
    print()
    print("## GitHub Trending 今日")
    for it in gh[:DIGEST_TRENDING]:
        print(f"- {it['title']}（{it['meta']}）— {it['summary'][:100]} | {it['url']}")
    for name, _url, _lang in FEEDS:
        items = feeds_map.get(name, [])
        print()
        print(f"## {name}（{len(items)} 条）")
        for it in items[:DIGEST_PER_FEED]:
            s = f" — {it['summary'][:140]}" if it.get("summary") else ""
            print(f"- {it['title']}{s} | {it['url']}")
    print()
    print(f"完整 JSON：{OUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
