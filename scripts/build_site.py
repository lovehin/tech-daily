#!/usr/bin/env python3
"""把 issues/*.md 渲染成 GitHub Pages 静态站点（docs/）与 README 目录。

产出：index.html / issue-NNN.html / about.html / 404.html / feed.xml / feed.json
     / sitemap.xml / robots.txt / llms.txt / llms-full.txt / style.css / favicon.svg / og/site.jpg
用法：python3 scripts/build_site.py
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from pathlib import Path

import markdown
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ISSUES_DIR = ROOT / "issues"
DOCS_DIR = ROOT / "docs"
README = ROOT / "README.md"
ABOUT_MD = ROOT / "content" / "about.md"

SITE_URL = "https://lovehin.github.io/tech-daily"
REPO_URL = "https://github.com/lovehin/tech-daily"
SITE_NAME = "科技爱好者日刊"
TAGLINE = "每天 0 点，记录值得分享的科技内容。"
SITE_DESC = "科技爱好者日刊：每天 0 点更新的中文科技日刊。每期 5–7 分钟：今日话题、一句话新闻、工具与言论，每条附原文链接。"
INTRO = "这里记录每天值得分享的科技内容，午夜发布。"
AUTHOR = "lovehin"
AUTHOR_URL = "https://github.com/lovehin"
ORIGIN = "https://lovehin.github.io"
CST = timezone(timedelta(hours=8))
# IndexNow 校验用 key（文件会生成在 docs/<key>.txt；改动等于换 key，要同步 sitemap 提交）
INDEXNOW_KEY = "f1954791d671775b5ee859a6c9fbe304"

TITLE_RE = re.compile(r"^#\s*科技爱好者日刊（第\s*(\d+)\s*期）：(.+?)\s*$")
DATE_RE = re.compile(r"(\d{4})年(\d{1,2})月(\d{1,2})日")
DATE_ARG_RE = re.compile(r"\d{4}-\d{2}-\d{2}")

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/PingFang.ttc",
]

FAQ = [
    ("《科技爱好者日刊》是什么？",
     "每天 0 点更新的中文科技日刊，每期 5–7 分钟读完，含今日话题、一句话新闻、工具和言论四个栏目。"),
    ("多久更新一次？", "每天北京时间 0:00 更新一期。"),
    ("内容从哪里来？",
     "候选素材来自 Hacker News 头版、GitHub Trending 和多家科技媒体的 RSS 订阅，每期精选，文内附原文链接。"),
    ("《科技爱好者日刊》和《科技爱好者周刊》有关系吗？",
     "栏目结构受阮一峰《科技爱好者周刊》的启发，但内容独立，未经其授权或背书。"),
    ("可以转载吗？",
     "内容采用 CC BY-NC-ND 4.0 授权：可署名转载用于非商业目的，但不得修改或演绎。"),
]

CSS = """\
:root{--fg:#1b1b1b;--muted:#6b7280;--accent:#c2410c;--border:#e7e5e4;--soft:#fafaf9}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-size:17px;line-height:1.85}
.wrap{max-width:720px;margin:0 auto;padding:0 22px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
header.site{padding:36px 0 18px;border-bottom:1px solid var(--border)}
.brand{font-size:22px;font-weight:700;letter-spacing:.06em;color:var(--fg)}
.tagline{margin:4px 0 0;color:var(--muted);font-size:14px}
nav.top{margin-top:12px;display:flex;gap:18px;font-size:14px}
nav.top a{color:var(--muted)}
nav.top a:hover{color:var(--accent)}
main{padding:6px 0 30px}
h1.issue-title{font-size:28px;line-height:1.4;margin:30px 0 8px;letter-spacing:.01em}
.meta{margin:0 0 26px;color:var(--muted);font-size:14px}
article h2{font-size:20px;margin:36px 0 12px;padding-left:10px;border-left:3px solid var(--accent);line-height:1.4}
article h3{font-size:17px;margin:24px 0 8px}
article p{margin:0 0 14px}
article ul,article ol{padding-left:1.4em;margin:0 0 14px}
article li{margin:4px 0}
article blockquote{margin:18px 0;padding:2px 0 2px 14px;border-left:2px solid var(--border);color:#374151}
article blockquote p{margin:0 0 4px}
article code{background:var(--soft);padding:1px 4px;border-radius:4px;font-size:.9em}
article pre{background:var(--soft);padding:12px 14px;border-radius:8px;overflow:auto}
article img{display:block;max-width:100%;height:auto;border-radius:8px;border:1px solid var(--border)}
article p>em:only-child{display:block;color:var(--muted);font-size:13.5px;font-style:normal;margin:-6px 0 18px}
article hr{border:0;border-top:1px solid var(--border);margin:28px 0}
.pager{display:flex;justify-content:space-between;gap:12px;margin:44px 0 0;padding-top:18px;border-top:1px solid var(--border);font-size:14px}
.pager a{color:var(--muted)}
.pager .grow{flex:1}
.pager .next{text-align:right}
.endnote{margin:26px 0 0;color:var(--muted);font-size:13.5px}
footer.site{margin-top:10px;padding:22px 0 46px;border-top:1px solid var(--border);color:var(--muted);font-size:13px}
footer.site a{color:var(--muted)}
/* index */
.hero{padding:44px 0 6px}
.hero h1{font-size:30px;margin:0 0 8px;letter-spacing:.06em}
.hero .tagline{margin:0}
.hero-lead{max-width:38em;margin:12px 0 0;font-size:16px}
.hero-meta{margin:10px 0 0;color:var(--muted);font-size:13px}
.archive h2{font-size:15px;font-weight:600;color:var(--muted);margin:34px 0 8px;letter-spacing:.04em}
.archive ol{list-style:none;margin:0;padding:0;border-top:1px solid var(--border)}
.archive li{display:flex;align-items:flex-start;gap:12px;padding:11px 2px;border-bottom:1px solid var(--border)}
.archive .no{flex:none;width:4.5em;color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums;padding-top:2px}
.archive-main{flex:1;min-width:0}
.archive .t{font-size:16.5px}
.archive .ex{margin:4px 0 0;color:var(--muted);font-size:13.5px;line-height:1.6}
.archive .d{flex:none;color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
.leadbox{margin:26px 0 6px;padding:14px 16px;background:var(--soft);border:1px solid var(--border);border-radius:8px;font-size:14px;color:var(--muted)}
.leadbox a{font-weight:600}
.skip{position:absolute;left:-9999px;top:0}
.skip:focus{left:8px;top:8px;background:#fff;padding:6px 10px;border:1px solid var(--border);z-index:10}
.faq h3{font-size:17px;margin:22px 0 6px}
.faq p{margin:0 0 10px}
@media (max-width:560px){body{font-size:16.5px}h1.issue-title{font-size:24px}.archive .d{display:none}}
"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#c2410c"/><text x="32" y="45" text-anchor="middle" font-size="36" font-weight="700" fill="#ffffff" font-family="'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',sans-serif">日</text></svg>
"""


# ---------------------------------------------------------------- helpers

def cjk_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def issue_url(number: int) -> str:
    return f"{SITE_URL}/issue-{number:03d}.html"


def local_image_size(url: str):
    """把站点图片 URL 映射到本地 docs 文件，读宽高；读不到返回 None。"""
    if url.startswith(SITE_URL + "/"):
        p = DOCS_DIR / url[len(SITE_URL) + 1:]
        try:
            with Image.open(p) as im:
                return im.size
        except Exception:  # noqa: BLE001
            return None
    return None


def jsonld_script(obj) -> str:
    s = json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{s}</script>'


def ld_graph(*objs) -> dict:
    return {"@context": "https://schema.org", "@graph": list(objs)}


# ---------------------------------------------------------------- structured data

PERSON_ID = f"{SITE_URL}/#author"
ORG_ID = f"{SITE_URL}/#organization"
WEBSITE_ID = f"{SITE_URL}/#website"


def person_obj() -> dict:
    return {"@type": "Person", "@id": PERSON_ID, "name": AUTHOR, "url": AUTHOR_URL}


def org_obj() -> dict:
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": SITE_NAME,
        "url": SITE_URL + "/",
        "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/logo.png", "width": 512, "height": 512},
        "founder": {"@id": PERSON_ID},
        "sameAs": [REPO_URL, AUTHOR_URL],
    }


def website_obj() -> dict:
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": SITE_URL + "/",
        "name": SITE_NAME,
        "alternateName": "科技爱好者日刊 · Tech Enthusiast Daily",
        "description": SITE_DESC,
        "inLanguage": "zh-CN",
        "publisher": {"@id": ORG_ID},
    }


def article_obj(issue: dict) -> dict:
    url = issue_url(issue["number"])
    img = issue["images"][0]["url"] if issue["images"] else f"{SITE_URL}/og/site.jpg"
    dt = issue["date_iso"] + "T00:00:00+08:00"
    return {
        "@type": "NewsArticle",
        "@id": url + "#article",
        "url": url,
        "headline": issue["title"],
        "name": issue["title"],
        "description": issue["desc"],
        "image": [img],
        "datePublished": dt,
        "dateModified": dt,
        "inLanguage": "zh-CN",
        "author": {"@id": PERSON_ID},
        "publisher": {"@id": ORG_ID},
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "isPartOf": {"@id": WEBSITE_ID},
        "articleSection": "科技",
        "wordCount": issue["cjk"],
        "keywords": "科技, 科技日刊, 科技爱好者日刊, 今日话题, 一句话新闻",
    }


def breadcrumb_obj(issue: dict) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE_NAME, "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2,
             "name": f"第 {issue['number']} 期：{issue['topic']}", "item": issue_url(issue["number"])},
        ],
    }


def itemlist_obj(issues) -> dict:
    items = []
    for i, it in enumerate(sorted(issues, key=lambda x: x["number"], reverse=True)[:30], start=1):
        items.append({"@type": "ListItem", "position": i, "url": issue_url(it["number"]), "name": it["title"]})
    return {"@type": "ItemList", "name": f"{SITE_NAME} · 往期目录", "numberOfItems": len(items),
            "itemListElement": items}


def faq_obj() -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in FAQ
        ],
    }


# ---------------------------------------------------------------- html processing

def postprocess_html(body_html: str, *, first_image_eager: bool = True) -> tuple[str, list[dict]]:
    """外链 → 新窗口 + nofollow；图片 → 懒加载 / 宽高 / 首图优先。返回 (html, images)。"""

    def a_repl(m):
        href = m.group(1)
        rest = m.group(2)
        if href.startswith(("http://", "https://")) and SITE_URL not in href:
            return f'<a href="{href}"{rest} target="_blank" rel="noopener nofollow">'
        return m.group(0)

    body_html = re.sub(r'<a href="([^"]+)"([^>]*)>', a_repl, body_html)

    images: list[dict] = []

    def img_repl(m):
        tag = m.group(0)
        srcm = re.search(r'src="([^"]+)"', tag)
        altm = re.search(r'alt="([^"]*)"', tag)
        src = srcm.group(1) if srcm else ""
        alt = html.unescape(altm.group(1)) if altm else ""
        size = local_image_size(src)
        idx = len(images)
        images.append({"url": src, "alt": alt, "width": size[0] if size else None,
                       "height": size[1] if size else None})
        tag = re.sub(r'\s(?:loading|fetchpriority|decoding|width|height)="[^"]*"', "", tag)
        if idx == 0 and first_image_eager:
            attrs = ' loading="eager" fetchpriority="high"'
        else:
            attrs = ' loading="lazy"'
        attrs += ' decoding="async"'
        if size:
            attrs += f' width="{size[0]}" height="{size[1]}"'
        if tag.endswith(" />"):
            return tag[:-3] + attrs + " />"
        return tag[:-1] + attrs + ">"

    body_html = re.sub(r"<img [^>]+>", img_repl, body_html)
    return body_html, images


def parse_issue(path: Path) -> dict:
    text = path.read_text(encoding="utf-8").strip("\n")
    lines = text.splitlines()
    if not lines:
        raise ValueError(f"{path.name}: 空文件")
    m = TITLE_RE.match(lines[0].strip())
    if not m:
        raise ValueError(f"{path.name}: 第一行标题格式不对：{lines[0]!r}")
    number = int(m.group(1))
    topic = m.group(2).strip()

    date = None
    date_idx = None
    for i, line in enumerate(lines[1:8], start=1):
        dm = DATE_RE.search(line)
        if dm:
            date = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
            date_idx = i
            break
    if date is None:
        raise ValueError(f"{path.name}: 找不到日期行")

    body = "\n".join(lines[date_idx + 1:]).strip("\n")
    body_html, images = postprocess_html(markdown.markdown(body, extensions=["extra", "sane_lists"]))
    return {
        "path": path,
        "number": number,
        "topic": topic,
        "title": f"科技爱好者日刊（第 {number} 期）：{topic}",
        "date": date,
        "date_str": f"{date[0]}年{date[1]}月{date[2]}日",
        "date_iso": f"{date[0]:04d}-{date[1]:02d}-{date[2]:02d}",
        "body": body,
        "html": body_html,
        "images": images,
        "cjk": cjk_count(body),
    }


def excerpt_of(issue: dict, n: int = 72) -> str:
    """取今日话题正文开头做摘要。"""
    text = issue["body"].replace(INTRO, "", 1)
    text = re.sub(r"^##\s*今日话题\s*$", "", text, flags=re.M)
    text = text.split("## ", 1)[0]
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[#>*_`]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > n:
        text = text[:n].rstrip() + "…"
    return text


# ---------------------------------------------------------------- templates

def head(*, title: str, desc: str, canonical: str, og_type: str = "website",
         og_image: str | None = None, og_image_alt: str | None = None,
         robots: str = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1",
         prev_url: str | None = None, next_url: str | None = None,
         published: str | None = None, modified: str | None = None,
         ld: list | None = None) -> str:
    og_image = og_image or f"{SITE_URL}/og/site.jpg"
    size = local_image_size(og_image)
    lines = [
        "<!doctype html>",
        '<html lang="zh-CN">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{html.escape(title)}</title>",
        f'<meta name="description" content="{html.escape(desc, quote=True)}">',
        f'<meta name="robots" content="{robots}">',
        f'<meta name="author" content="{AUTHOR}">',
        '<meta name="theme-color" content="#c2410c">',
        f'<link rel="canonical" href="{canonical}">',
        f'<link rel="alternate" hreflang="zh-CN" href="{canonical}">',
    ]
    if prev_url:
        lines.append(f'<link rel="prev" href="{prev_url}">')
    if next_url:
        lines.append(f'<link rel="next" href="{next_url}">')
    lines += [
        '<link rel="stylesheet" href="style.css">',
        '<link rel="icon" href="favicon.svg" type="image/svg+xml">',
        '<link rel="manifest" href="manifest.webmanifest">',
        f'<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE_URL}/feed.xml">',
        f'<link rel="alternate" type="application/feed+json" title="{SITE_NAME}" href="{SITE_URL}/feed.json">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        '<meta property="og:locale" content="zh_CN">',
        f'<meta property="og:type" content="{og_type}">',
        f'<meta property="og:title" content="{html.escape(title, quote=True)}">',
        f'<meta property="og:description" content="{html.escape(desc, quote=True)}">',
        f'<meta property="og:url" content="{canonical}">',
        f'<meta property="og:image" content="{og_image}">',
    ]
    if size:
        lines.append(f'<meta property="og:image:width" content="{size[0]}">')
        lines.append(f'<meta property="og:image:height" content="{size[1]}">')
    if og_image_alt:
        lines.append(f'<meta property="og:image:alt" content="{html.escape(og_image_alt, quote=True)}">')
    lines += [
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{html.escape(title, quote=True)}">',
        f'<meta name="twitter:description" content="{html.escape(desc, quote=True)}">',
        f'<meta name="twitter:image" content="{og_image}">',
    ]
    if og_image_alt:
        lines.append(f'<meta name="twitter:image:alt" content="{html.escape(og_image_alt, quote=True)}">')
    if published:
        lines.append(f'<meta property="article:published_time" content="{published}">')
    if modified:
        lines.append(f'<meta property="article:modified_time" content="{modified}">')
        lines.append(f'<meta property="article:author" content="{AUTHOR}">')
        lines.append('<meta property="article:section" content="科技">')
    for obj in (ld or []):
        lines.append(jsonld_script(obj))
    lines.append("</head>")
    return "\n".join(lines)


def site_header() -> str:
    return f"""<header class="site"><div class="wrap">
<a class="brand" href="./">{SITE_NAME}</a>
<p class="tagline">{TAGLINE}</p>
<nav class="top" aria-label="主导航"><a href="./">目录</a><a href="about.html">关于</a><a href="feed.xml">RSS</a><a href="{REPO_URL}">GitHub</a></nav>
</div></header>"""


def site_footer() -> str:
    return f"""<footer class="site"><div class="wrap">
<p>© 2026 {SITE_NAME} · 内容采用 CC BY-NC-ND 4.0 授权 · <a href="{REPO_URL}">开源仓库</a> · <a href="about.html">关于本刊</a></p>
</div></footer>"""


def render_issue(prev_issue, issue, next_issue) -> str:
    n = issue["number"]
    minutes = max(1, round(issue["cjk"] / 400))
    og_image = issue["images"][0]["url"] if issue["images"] else f"{SITE_URL}/og/site.jpg"
    og_alt = issue["images"][0]["alt"] if issue["images"] and issue["images"][0]["alt"] else issue["topic"]

    pager = ['<nav class="pager" aria-label="往期导航">']
    if prev_issue:
        pager.append(f'<a href="issue-{prev_issue["number"]:03d}.html">← 第 {prev_issue["number"]} 期</a>')
    else:
        pager.append('<span class="grow"></span>')
    pager.append('<a href="./">目录</a>')
    if next_issue:
        pager.append(f'<a class="next" href="issue-{next_issue["number"]:03d}.html">第 {next_issue["number"]} 期 →</a>')
    pager.append("</nav>")

    ld = [ld_graph(
        org_obj(), person_obj(), website_obj(), breadcrumb_obj(issue), article_obj(issue),
    )]
    return "\n".join([
        head(
            title=issue["title"], desc=issue["desc"], canonical=issue_url(n),
            og_type="article", og_image=og_image, og_image_alt=og_alt,
            prev_url=issue_url(prev_issue["number"]) if prev_issue else None,
            next_url=issue_url(next_issue["number"]) if next_issue else None,
            published=issue["date_iso"] + "T00:00:00+08:00",
            modified=issue["date_iso"] + "T00:00:00+08:00",
            ld=ld,
        ),
        "<body>",
        '<a class="skip" href="#main">跳到正文</a>',
        site_header(),
        '<main id="main"><div class="wrap"><article>',
        f'<h1 class="issue-title">{html.escape(issue["title"])}</h1>',
        f'<p class="meta"><time datetime="{issue["date_iso"]}">{issue["date_str"]}</time> · 第 {n} 期 · 约 {minutes} 分钟读完</p>',
        issue["html"],
        "</article>",
        "\n".join(pager),
        f'<p class="endnote">这是《科技爱好者日刊》第 {n} 期，每天 0 点更新。'
        '<a href="./feed.xml">RSS 订阅</a> · <a href="./about.html">关于本刊</a></p>',
        "</div></main>",
        site_footer(),
        "</body>",
        "</html>",
    ])


def render_index(issues) -> str:
    latest = issues[-1] if issues else None
    last_date = latest["date_iso"] if latest else "2026-12-25"
    # latest_first
    ordered = sorted(issues, key=lambda x: x["number"], reverse=True)
    ld = [ld_graph(org_obj(), person_obj(), website_obj(), itemlist_obj(issues))]
    out = [
        head(
            title=f"{SITE_NAME} · 每天 0 点更新的中文科技日刊",
            desc=SITE_DESC, canonical=f"{SITE_URL}/", og_type="website",
            og_image=f"{SITE_URL}/og/site.jpg", og_image_alt=SITE_NAME,
            ld=ld,
        ),
        "<body>",
        '<a class="skip" href="#main">跳到正文</a>',
        site_header(),
        '<main id="main"><div class="wrap">',
        '<section class="hero">',
        f'<h1>{SITE_NAME}</h1>',
        '<p class="hero-lead">每天 0 点更新的中文科技日刊。每期 5–7 分钟：今日话题、一句话新闻、工具、言论，每条都附原文链接。</p>',
        f'<p class="hero-meta">已更新 {len(issues)} 期 · 最近更新 <time datetime="{last_date}">{last_date}</time> · <a href="about.html">关于本刊</a></p>',
        "</section>",
    ]
    if latest:
        out.append(
            f'<p class="leadbox">最新一期：<a href="issue-{latest["number"]:03d}.html">第 {latest["number"]} 期 · {html.escape(latest["topic"])}</a></p>'
        )
    groups = {}
    for it in ordered:
        y, m, _ = it["date"]
        groups.setdefault((y, m), []).append(it)
    for (y, m), items in groups.items():
        out.append(f'<section class="archive"><h2>{y} 年 {m} 月</h2><ol>')
        for it in items:
            out.append(
                f'<li><span class="no">第 {it["number"]} 期</span>'
                f'<div class="archive-main"><a class="t" href="issue-{it["number"]:03d}.html">{html.escape(it["topic"])}</a>'
                f'<p class="ex">{html.escape(excerpt_of(it, 56))}</p></div>'
                f'<time class="d" datetime="{it["date_iso"]}">{m:02d}-{it["date"][2]:02d}</time></li>'
            )
        out.append("</ol></section>")
    out.append(
        '<p class="leadbox">RSS 订阅：<a href="feed.xml">feed.xml</a> · JSON Feed：<a href="feed.json">feed.json</a> · 开源仓库：<a href="'
        + REPO_URL
        + '">github.com/lovehin/tech-daily</a></p>'
    )
    out += ["</div></main>", site_footer(), "</body>", "</html>"]
    return "\n".join(out)


def render_about(issues) -> str:
    raw = ABOUT_MD.read_text(encoding="utf-8").strip("\n") if ABOUT_MD.exists() else "# 关于《科技爱好者日刊》\n"
    # 去掉 markdown 里的一级标题，用我们自己的 h1
    body_md = re.sub(r"^# .*\n+", "", raw, count=1)
    body_html, _imgs = postprocess_html(markdown.markdown(body_md, extensions=["extra", "sane_lists"]))
    faq_html = ['<section class="faq" id="faq"><h2>常见问题</h2>']
    for q, a in FAQ:
        faq_html.append(f"<h3>{html.escape(q)}</h3><p>{html.escape(a)}</p>")
    faq_html.append("</section>")
    about_url = f"{SITE_URL}/about.html"
    last = git_last_date("content/about.md") or (issues[-1]["date_iso"] if issues else "2026-12-25")
    ld = [ld_graph(
        org_obj(), person_obj(), website_obj(),
        {"@type": "AboutPage", "@id": about_url + "#about", "url": about_url,
         "name": f"关于《{SITE_NAME}》", "description": "《科技爱好者日刊》是什么、多久更新、谁在写、怎么订阅。",
         "inLanguage": "zh-CN", "isPartOf": {"@id": WEBSITE_ID},
         "dateModified": last + "T00:00:00+08:00"},
        faq_obj(),
    )]
    return "\n".join([
        head(title=f"关于《{SITE_NAME}》", desc="《科技爱好者日刊》是什么、多久更新、谁在写、怎么订阅、如何授权。",
             canonical=about_url, og_type="website", ld=ld),
        "<body>",
        '<a class="skip" href="#main">跳到正文</a>',
        site_header(),
        '<main id="main"><div class="wrap"><article>',
        f'<h1 class="issue-title">关于《{SITE_NAME}》</h1>',
        body_html,
        "\n".join(faq_html),
        "</article>",
        f'<p class="endnote"><a href="./">← 返回目录</a></p>',
        "</div></main>",
        site_footer(),
        "</body>",
        "</html>",
    ])


def rss_item(issue) -> str:
    dt = datetime(issue["date"][0], issue["date"][1], issue["date"][2], 0, 0, tzinfo=CST)
    body = issue["html"].replace("]]>", "]]&gt;")
    return (
        "    <item>\n"
        f"      <title>{html.escape(issue['title'])}</title>\n"
        f"      <link>{issue_url(issue['number'])}</link>\n"
        f'      <guid isPermaLink="true">{issue_url(issue["number"])}</guid>\n'
        f"      <pubDate>{format_datetime(dt)}</pubDate>\n"
        f"      <dc:creator><![CDATA[{AUTHOR}]]></dc:creator>\n"
        "      <category><![CDATA[科技]]></category>\n"
        f"      <description><![CDATA[{body}]]></description>\n"
        "    </item>"
    )


def render_feed(issues) -> str:
    ordered = sorted(issues, key=lambda x: x["number"], reverse=True)
    items = "\n".join(rss_item(it) for it in ordered[:30])
    last = issues[-1]["date"] if issues else (2026, 12, 25)
    dt = datetime(*last, 0, 0, tzinfo=CST)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>{SITE_NAME}</title>
    <link>{SITE_URL}/</link>
    <description>{SITE_DESC}</description>
    <language>zh-CN</language>
    <copyright>© 2026 {SITE_NAME} · CC BY-NC-ND 4.0</copyright>
    <generator>tech-daily build_site.py</generator>
    <image>
      <url>{SITE_URL}/og/site.jpg</url>
      <title>{SITE_NAME}</title>
      <link>{SITE_URL}/</link>
    </image>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
    <lastBuildDate>{format_datetime(dt)}</lastBuildDate>
    <ttl>60</ttl>
{items}
  </channel>
</rss>
"""


def render_json_feed(issues) -> str:
    ordered = sorted(issues, key=lambda x: x["number"], reverse=True)[:30]
    items = []
    for it in ordered:
        item = {
            "id": issue_url(it["number"]),
            "url": issue_url(it["number"]),
            "title": it["title"],
            "summary": it["desc"],
            "content_html": it["html"],
            "date_published": it["date_iso"] + "T00:00:00+08:00",
            "date_modified": it["date_iso"] + "T00:00:00+08:00",
            "language": "zh-CN",
            "authors": [{"name": AUTHOR, "url": AUTHOR_URL}],
        }
        if it["images"]:
            item["image"] = it["images"][0]["url"]
        items.append(item)
    feed = {
        "version": "https://jsonfeed.org/version/1.1",
        "title": SITE_NAME,
        "home_page_url": SITE_URL + "/",
        "feed_url": SITE_URL + "/feed.json",
        "description": SITE_DESC,
        "language": "zh-CN",
        "authors": [{"name": AUTHOR, "url": AUTHOR_URL}],
        "items": items,
    }
    return json.dumps(feed, ensure_ascii=False, indent=2) + "\n"


def git_last_date(rel_path: str) -> str | None:
    """取某个文件最后一次提交的日期（YYYY-MM-DD），不改内容就别动 lastmod。"""
    try:
        out = subprocess.check_output(
            ["git", "log", "-1", "--format=%cs", "--", rel_path],
            cwd=str(ROOT), text=True, stderr=subprocess.DEVNULL,
        ).strip()
        return out or None
    except Exception:  # noqa: BLE001
        return None


def render_sitemap(issues) -> str:
    last = issues[-1]["date_iso"] if issues else "2026-12-25"
    about_last = git_last_date("content/about.md") or last
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
        f"  <url><loc>{SITE_URL}/</loc><lastmod>{last}</lastmod><changefreq>daily</changefreq><priority>1.0</priority></url>",
        f"  <url><loc>{SITE_URL}/about.html</loc><lastmod>{about_last}</lastmod><priority>0.6</priority></url>",
    ]
    for it in sorted(issues, key=lambda x: x["number"], reverse=True):
        lines.append("  <url>")
        lines.append(f"    <loc>{issue_url(it['number'])}</loc>")
        lines.append(f"    <lastmod>{it['date_iso']}</lastmod>")
        lines.append("    <priority>0.8</priority>")
        for im in it["images"]:
            lines.append(
                f"    <image:image><image:loc>{html.escape(im['url'])}</image:loc>"
                f"<image:title>{html.escape(im['alt'] or it['title'])}</image:title></image:image>"
            )
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


ROBOTS = f"""User-agent: *
Allow: /

User-agent: GPTBot
User-agent: ChatGPT-User
User-agent: OAI-SearchBot
User-agent: ClaudeBot
User-agent: Claude-Web
User-agent: PerplexityBot
User-agent: Google-Extended
User-agent: Applebot-Extended
User-agent: CCBot
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""


def render_llms(issues) -> str:
    ordered = sorted(issues, key=lambda x: x["number"], reverse=True)
    lines = [
        f"# {SITE_NAME}",
        "",
        "> 每天 0 点（北京时间）更新的中文科技日刊，每期约 1,200–1,700 字：今日话题、一句话新闻、工具、言论。",
        "",
        "《科技爱好者日刊》每天精选值得分享的科技内容：1 个今日话题、4 条一句话新闻、3 个工具、2 句言论，每条都附原文链接。每天北京时间 0:00 发布，往期全部免费在线阅读。",
        "",
        f"- 网站：{SITE_URL}/",
        f"- 全部往期：{SITE_URL}/",
        f"- RSS：{SITE_URL}/feed.xml",
        f"- JSON Feed：{SITE_URL}/feed.json",
        f"- 关于：{SITE_URL}/about.html",
        f"- GitHub：{REPO_URL}",
        "- 授权：CC BY-NC-ND 4.0（内容） / MIT（代码）",
        "",
        "## 最新一期",
    ]
    if ordered:
        it = ordered[0]
        lines.append(f"- [第 {it['number']} 期：{it['topic']}]({issue_url(it['number'])})")
    lines += ["", "## 往期"]
    for it in ordered:
        lines.append(f"- [第 {it['number']} 期：{it['topic']}]({issue_url(it['number'])})")
    lines.append("")
    return "\n".join(lines)


def render_llms_full(issues) -> str:
    ordered = sorted(issues, key=lambda x: x["number"], reverse=True)
    parts = [
        f"# {SITE_NAME} · 全文",
        "",
        f"> 每天 0 点更新的中文科技日刊。这里是往期全文（最新在前）。网站：{SITE_URL}/",
        "",
    ]
    for it in ordered:
        parts.append("---")
        parts.append("")
        parts.append(f"## 第 {it['number']} 期：{it['topic']}")
        parts.append("")
        parts.append(f"- 日期：{it['date_str']}")
        parts.append(f"- 链接：{issue_url(it['number'])}")
        parts.append("")
        parts.append(it["body"])
        parts.append("")
    return "\n".join(parts) + "\n"


def load_cjk_font(size: int):
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:  # noqa: BLE001
                continue
    return None


def write_logo() -> None:
    """生成 512×512 的 logo.png（Organization logo / manifest 用）。"""
    out = DOCS_DIR / "logo.png"
    im = Image.new("RGB", (512, 512), "#c2410c")
    d = ImageDraw.Draw(im)
    f = load_cjk_font(300)
    if f is None:
        return
    bb = d.textbbox((0, 0), "日", font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((512 - w) / 2 - bb[0], (512 - h) / 2 - bb[1]), "日", font=f, fill="#ffffff")
    im.save(out, "PNG", optimize=True)


def write_manifest() -> None:
    data = {
        "name": SITE_NAME,
        "short_name": "科技日刊",
        "description": SITE_DESC,
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": "#c2410c",
        "icons": [
            {"src": "logo.png", "sizes": "512x512", "type": "image/png"},
            {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"},
        ],
    }
    (DOCS_DIR / "manifest.webmanifest").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def write_site_og() -> None:
    """生成站点默认分享图 docs/og/site.jpg（1200×630）。"""
    out = DOCS_DIR / "og" / "site.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#ffffff")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 16, H], fill="#c2410c")

    font_path = None
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            font_path = p
            break
    if font_path is None:
        return
    f_big = ImageFont.truetype(font_path, 92)
    f_mid = ImageFont.truetype(font_path, 34)
    f_small = ImageFont.truetype(font_path, 28)
    d.text((72, 96), "每天 0 点 · 中文科技日刊", font=f_small, fill="#9a3412")
    d.text((68, 146), SITE_NAME, font=f_big, fill="#1b1b1b")
    d.text((74, 300), "今日话题 · 一句话新闻 · 工具 · 言论", font=f_mid, fill="#6b7280")
    d.text((74, 520), "lovehin.github.io/tech-daily", font=f_small, fill="#9ca3af")
    # 右侧的「日」圆章
    cx, cy, r = 985, 315, 150
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="#f3c7ac", width=5)
    f_seal = ImageFont.truetype(font_path, 150)
    bb = d.textbbox((0, 0), "日", font=f_seal)
    d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), "日", font=f_seal, fill="#c2410c")
    img.save(out, "JPEG", quality=88, optimize=True, progressive=True)


def update_readme(issues) -> None:
    start = "<!-- ISSUES:START -->"
    end = "<!-- ISSUES:END -->"
    lines = [start]
    groups = {}
    for it in sorted(issues, key=lambda x: x["date"], reverse=True):
        groups.setdefault(it["date"][0], []).append(it)
    for year, items in groups.items():
        lines.append(f"## {year}")
        months = {}
        for it in items:
            months.setdefault(it["date"][1], []).append(it)
        for month, m_items in months.items():
            lines.append("")
            lines.append(f"**{month} 月**")
            for it in m_items:
                lines.append(f"- 第 {it['number']} 期：[{it['topic']}](issues/issue-{it['number']:03d}.md)")
        lines.append("")
    lines.append(end)
    block = "\n".join(lines)

    if README.exists():
        text = README.read_text(encoding="utf-8")
        if start in text and end in text:
            pre = text.split(start)[0]
            post = text.split(end)[1]
            text = pre + block + post
        else:
            text = text.rstrip("\n") + "\n\n" + block + "\n"
    else:
        text = default_readme().replace("<!-- ISSUES:PLACEHOLDER -->", block)
    README.write_text(text, encoding="utf-8")


def default_readme() -> str:
    return f"""# {SITE_NAME}

{TAGLINE}

- 在线阅读：<{SITE_URL}/>
- RSS 订阅：<{SITE_URL}/feed.xml>
- 开源仓库：<{REPO_URL}>

## 目录

<!-- ISSUES:PLACEHOLDER -->
"""


def main() -> int:
    paths = sorted(
        (p for p in ISSUES_DIR.glob("issue-*.md")),
        key=lambda p: int(re.search(r"(\d+)", p.stem).group(1)),
    )
    issues = [parse_issue(p) for p in paths]
    for it in issues:
        it["desc"] = excerpt_of(it, 90)
    seen = {}
    for it in issues:
        if it["number"] in seen:
            raise SystemExit(f"期号重复：第 {it['number']} 期（{seen[it['number']]} / {it['path'].name}）")
        seen[it["number"]] = it["path"].name

    DOCS_DIR.mkdir(exist_ok=True)
    (DOCS_DIR / "style.css").write_text(CSS, encoding="utf-8")
    (DOCS_DIR / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS_DIR / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")
    write_logo()
    write_manifest()
    write_site_og()

    for i, it in enumerate(issues):
        prev_issue = issues[i - 1] if i > 0 else None
        next_issue = issues[i + 1] if i + 1 < len(issues) else None
        (DOCS_DIR / f"issue-{it['number']:03d}.html").write_text(
            render_issue(prev_issue, it, next_issue), encoding="utf-8"
        )

    (DOCS_DIR / "index.html").write_text(render_index(issues), encoding="utf-8")
    (DOCS_DIR / "about.html").write_text(render_about(issues), encoding="utf-8")
    (DOCS_DIR / "feed.xml").write_text(render_feed(issues), encoding="utf-8")
    (DOCS_DIR / "feed.json").write_text(render_json_feed(issues), encoding="utf-8")
    (DOCS_DIR / "sitemap.xml").write_text(render_sitemap(issues), encoding="utf-8")
    (DOCS_DIR / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (DOCS_DIR / "llms.txt").write_text(render_llms(issues), encoding="utf-8")
    (DOCS_DIR / "llms-full.txt").write_text(render_llms_full(issues), encoding="utf-8")
    (DOCS_DIR / "404.html").write_text(
        head(
            title="404 · " + SITE_NAME, desc="页面不存在", canonical=f"{SITE_URL}/",
            robots="noindex,follow",
        )
        + '<body><a class="skip" href="#main">跳到正文</a>'
        + site_header()
        + '<main id="main"><div class="wrap"><h1 class="issue-title">404</h1><p>这一页不存在。<a href="./">回到目录</a></p></div></main>'
        + site_footer()
        + "</body></html>",
        encoding="utf-8",
    )
    update_readme(issues)
    print(f"built {len(issues)} issue page(s) → {DOCS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
