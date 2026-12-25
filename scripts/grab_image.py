#!/usr/bin/env python3
"""下载一期的配图到 docs/images/issue-NNN/，压缩后输出可写入 Markdown 的地址。

用法：
  python3 scripts/grab_image.py <页面URL或图片URL> <期号> <slug>
  python3 scripts/grab_image.py gh:<owner/repo> <期号> <slug>

说明：
  - 传页面 URL 时，会自动读取 og:image / twitter:image。
  - 传 gh:owner/repo 时，用 GitHub 的 Open Graph 预览图。
  - 图片统一转 JPG、最长边缩到 1280 以内，保存到 docs/images/issue-NNN/<slug>.jpg。
"""
from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE_URL = "https://lovehin.github.io/tech-daily"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
HEADERS = {"User-Agent": UA, "Accept": "text/html,image/*,*/*;q=0.8"}
MAX_PIXELS = 1280


def og_image_from_html(text: str, base: str) -> str | None:
    for m in re.finditer(r"<meta\b[^>]*>", text, re.I):
        tag = m.group(0)
        if re.search(r'(?:property|name)\s*=\s*["\'](?:og:image(?::url)?|twitter:image)["\']', tag, re.I):
            cm = re.search(r'content\s*=\s*["\']([^"\']+)["\']', tag, re.I)
            if cm:
                return urljoin(base, cm.group(1).strip())
    return None


def looks_like_image(url: str) -> bool:
    path = urlparse(url).path.lower()
    return path.endswith((".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"))


def resolve_image(url: str) -> str:
    r = requests.get(url, headers=HEADERS, timeout=30, allow_redirects=True)
    ct = (r.headers.get("content-type") or "").lower()
    if r.status_code == 200 and ct.startswith("image/"):
        return url
    if r.status_code != 200:
        raise SystemExit(f"页面打不开：HTTP {r.status_code} {url}")
    img = og_image_from_html(r.text, url)
    if not img:
        raise SystemExit(f"没找到 og:image：{url}")
    return img


def save_image(img_url: str, number: int, slug: str) -> Path:
    r = requests.get(img_url, headers=HEADERS, timeout=45, allow_redirects=True)
    if r.status_code != 200:
        raise SystemExit(f"图片下载失败：HTTP {r.status_code} {img_url}")
    if len(r.content) > 15 * 1024 * 1024:
        raise SystemExit("图片超过 15MB，放弃")
    im = Image.open(io.BytesIO(r.content))
    im.load()
    if im.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        rgba = im.convert("RGBA")
        bg.paste(rgba, mask=rgba.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    if max(im.size) > MAX_PIXELS:
        im.thumbnail((MAX_PIXELS, MAX_PIXELS), Image.LANCZOS)

    out_dir = DOCS / "images" / f"issue-{number:03d}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{slug}.jpg"
    im.save(out, "JPEG", quality=82, optimize=True, progressive=True)
    print(f"saved {out.relative_to(ROOT)}  ({im.width}x{im.height}, {out.stat().st_size // 1024} KB)")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url", help="页面 URL、图片 URL，或 gh:<owner/repo>")
    ap.add_argument("number", type=int, help="期号，例如 1")
    ap.add_argument("slug", help="文件名 slug，例如 glasses")
    args = ap.parse_args()

    if args.url.startswith("gh:"):
        img_url = f"https://opengraph.githubassets.com/1/{args.url[3:]}"
    else:
        img_url = args.url if looks_like_image(args.url) else resolve_image(args.url)

    out = save_image(img_url, args.number, args.slug)
    rel = out.relative_to(DOCS).as_posix()
    print(f"{SITE_URL}/{rel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
