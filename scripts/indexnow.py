#!/usr/bin/env python3
"""把 URL 提交给 IndexNow（Bing / Yandex / Seznam / Naver 等）。

用法：
  python3 scripts/indexnow.py                    # 提交 sitemap 里的全部 URL
  python3 scripts/indexnow.py <url> [<url> ...]  # 只提交指定 URL
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE_URL = "https://lovehin.github.io/tech-daily"
HOST = "lovehin.github.io"
ENDPOINT = "https://api.indexnow.org/indexnow"


def find_key() -> str:
    for p in DOCS.glob("*.txt"):
        if re.fullmatch(r"[0-9a-f]{32}", p.stem) and p.read_text(encoding="utf-8").strip() == p.stem:
            return p.stem
    raise SystemExit("FAIL: 找不到 IndexNow key 文件（docs/<32位hex>.txt）")


def sitemap_urls() -> list[str]:
    text = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    return re.findall(r"<loc>(.*?)</loc>", text)


def main() -> int:
    key = find_key()
    urls = sys.argv[1:] or sitemap_urls()
    urls = [u for u in urls if u.startswith(SITE_URL)]
    if not urls:
        print("FAIL: 没有可提交的 URL")
        return 2
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{SITE_URL}/{key}.txt",
        "urlList": urls,
    }
    r = requests.post(ENDPOINT, json=payload, timeout=30,
                      headers={"User-Agent": "tech-daily-indexnow/1.0"})
    print(f"HTTP {r.status_code} · submitted {len(urls)} url(s)")
    if r.text.strip():
        print(r.text[:300])
    return 0 if r.status_code in (200, 202) else 1


if __name__ == "__main__":
    sys.exit(main())
