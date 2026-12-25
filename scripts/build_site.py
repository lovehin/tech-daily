#!/usr/bin/env python3
"""把 issues/*.md 渲染成 GitHub Pages 静态站点（docs/）与 README 目录。

用法：python3 scripts/build_site.py
"""
from __future__ import annotations

import html
import re
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
ISSUES_DIR = ROOT / "issues"
DOCS_DIR = ROOT / "docs"
README = ROOT / "README.md"

SITE_URL = "https://lovehin.github.io/tech-daily"
REPO_URL = "https://github.com/lovehin/tech-daily"
SITE_NAME = "科技爱好者日刊"
TAGLINE = "每天 0 点，记录值得分享的科技内容。"
INTRO = "这里记录每天值得分享的科技内容，午夜发布。"
AUTHOR = "lovehin"
CST = timezone(timedelta(hours=8))

TITLE_RE = re.compile(r"^#\s*科技爱好者日刊（第\s*(\d+)\s*期）：(.+?)\s*$")
DATE_RE = re.compile(r"(\d{4})年(\d{1,2})月(\d{1,2})日")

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
footer.site{margin-top:10px;padding:22px 0 46px;border-top:1px solid var(--border);color:var(--muted);font-size:13px}
footer.site a{color:var(--muted)}
/* index */
.hero{padding:44px 0 6px}
.hero h1{font-size:30px;margin:0 0 8px;letter-spacing:.06em}
.hero p{margin:0;color:var(--muted)}
.archive h2{font-size:15px;font-weight:600;color:var(--muted);margin:34px 0 8px;letter-spacing:.04em}
.archive ol{list-style:none;margin:0;padding:0;border-top:1px solid var(--border)}
.archive li{display:flex;align-items:baseline;gap:12px;padding:11px 2px;border-bottom:1px solid var(--border)}
.archive .no{flex:none;width:4.5em;color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
.archive .t{flex:1;font-size:16.5px}
.archive .d{flex:none;color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
.leadbox{margin:26px 0 6px;padding:14px 16px;background:var(--soft);border:1px solid var(--border);border-radius:8px;font-size:14px;color:var(--muted)}
.leadbox a{font-weight:600}
@media (max-width:560px){body{font-size:16.5px}h1.issue-title{font-size:24px}.archive .d{display:none}}
"""


def transform_html(body_html: str) -> str:
    """外链：新窗口打开 + nofollow；图片：懒加载。"""

    def a_repl(m):
        href = m.group(1)
        rest = m.group(2)
        if href.startswith(("http://", "https://")) and SITE_URL not in href:
            return f'<a href="{href}"{rest} target="_blank" rel="noopener nofollow">'
        return m.group(0)

    body_html = re.sub(r'<a href="([^"]+)"([^>]*)>', a_repl, body_html)

    def img_repl(m):
        tag = m.group(0)
        if "loading=" in tag:
            return tag
        if tag.endswith(" />"):
            return tag[:-3] + ' loading="lazy" />'
        return tag[:-1] + ' loading="lazy">'

    return re.sub(r"<img [^>]+>", img_repl, body_html)


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#c2410c"/><text x="32" y="45" text-anchor="middle" font-size="36" font-weight="700" fill="#ffffff" font-family="'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans CJK SC',sans-serif">日</text></svg>
"""


def parse_issue(path: Path):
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
    return {
        "path": path,
        "number": number,
        "topic": topic,
        "title": f"科技爱好者日刊（第 {number} 期）：{topic}",
        "date": date,
        "date_str": f"{date[0]}年{date[1]}月{date[2]}日",
        "date_iso": f"{date[0]:04d}-{date[1]:02d}-{date[2]:02d}",
        "body": body,
        "html": transform_html(markdown.markdown(body, extensions=["extra", "sane_lists"])),
    }


def issue_url(number: int) -> str:
    return f"{SITE_URL}/issue-{number:03d}.html"


def head(title: str, desc: str, canonical: str, extra: str = "") -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="style.css">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE_URL}/feed.xml">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{canonical}">
{extra}</head>"""


def site_header() -> str:
    return f"""<header class="site"><div class="wrap">
<a class="brand" href="./">{SITE_NAME}</a>
<p class="tagline">{TAGLINE}</p>
<nav class="top"><a href="./">目录</a><a href="feed.xml">RSS</a><a href="{REPO_URL}">GitHub</a></nav>
</div></header>"""


def site_footer() -> str:
    return f"""<footer class="site"><div class="wrap">
<p>© 2026 {SITE_NAME} · 内容采用 CC BY-NC-ND 4.0 授权 · <a href="{REPO_URL}">开源仓库</a></p>
</div></footer>"""


def excerpt_of(issue: dict, n: int = 72) -> str:
    """取今日话题正文开头做摘要。"""
    text = issue["body"]
    text = re.sub(r"^##\s*今日话题\s*$", "", text, flags=re.M)
    text = text.split("## ", 1)[0]
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[#>*_`]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > n:
        text = text[:n] + "…"
    return text


def render_issue(prev_issue, issue, next_issue) -> str:
    pager = ['<nav class="pager">']
    if prev_issue:
        pager.append(f'<a href="issue-{prev_issue["number"]:03d}.html">← 第 {prev_issue["number"]} 期</a>')
    else:
        pager.append('<span class="grow"></span>')
    pager.append('<a href="./">目录</a>')
    if next_issue:
        pager.append(f'<a class="next" href="issue-{next_issue["number"]:03d}.html">第 {next_issue["number"]} 期 →</a>')
    pager.append("</nav>")
    desc = excerpt_of(issue)
    return "\n".join([
        head(issue["title"], desc, issue_url(issue["number"])),
        "<body>",
        site_header(),
        '<main><div class="wrap"><article>',
        f'<h1 class="issue-title">{html.escape(issue["title"])}</h1>',
        f'<p class="meta">{issue["date_str"]}</p>',
        issue["html"],
        "</article>",
        "\n".join(pager),
        "</div></main>",
        site_footer(),
        "</body>",
        "</html>",
    ])


def render_index(issues) -> str:
    out = [
        head(f"{SITE_NAME} · 目录", TAGLINE, f"{SITE_URL}/"),
        "<body>",
        site_header(),
        '<main><div class="wrap">',
        '<section class="hero"><h1>科技爱好者日刊</h1><p>每天 0 点，记录值得分享的科技内容。</p></section>',
    ]
    if issues:
        latest = issues[-1]
        out.append(
            f'<p class="leadbox">最新一期：<a href="issue-{latest["number"]:03d}.html">第 {latest["number"]} 期 · {html.escape(latest["topic"])}</a></p>'
        )
    groups = {}
    for it in sorted(issues, key=lambda x: x["date"], reverse=True):
        y, m, _ = it["date"]
        groups.setdefault((y, m), []).append(it)
    for (y, m), items in groups.items():
        out.append(f'<section class="archive"><h2>{y} 年 {m} 月</h2><ol>')
        for it in items:
            out.append(
                f'<li><span class="no">第 {it["number"]} 期</span>'
                f'<a class="t" href="issue-{it["number"]:03d}.html">{html.escape(it["topic"])}</a>'
                f'<span class="d">{m:02d}-{it["date"][2]:02d}</span></li>'
            )
        out.append("</ol></section>")
    out.append(
        '<p class="leadbox">RSS 订阅：<a href="feed.xml">feed.xml</a> · 开源仓库：<a href="'
        + REPO_URL
        + '">github.com/lovehin/tech-daily</a></p>'
    )
    out += ["</div></main>", site_footer(), "</body>", "</html>"]
    return "\n".join(out)


def rss_item(issue) -> str:
    dt = datetime(issue["date"][0], issue["date"][1], issue["date"][2], 0, 0, tzinfo=CST)
    body = issue["html"].replace("]]>", "]]&gt;")
    return (
        "    <item>\n"
        f"      <title>{html.escape(issue['title'])}</title>\n"
        f"      <link>{issue_url(issue['number'])}</link>\n"
        f'      <guid isPermaLink="true">{issue_url(issue["number"])}</guid>\n'
        f"      <pubDate>{format_datetime(dt)}</pubDate>\n"
        f"      <description><![CDATA[{body}]]></description>\n"
        "    </item>"
    )


def render_feed(issues) -> str:
    items = "\n".join(rss_item(it) for it in sorted(issues, key=lambda x: x["date"], reverse=True)[:30])
    last = issues[-1]["date"] if issues else (2026, 12, 25)
    dt = datetime(*last, 0, 0, tzinfo=CST)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{SITE_NAME}</title>
    <link>{SITE_URL}/</link>
    <description>{TAGLINE}</description>
    <language>zh-CN</language>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>
    <lastBuildDate>{format_datetime(dt)}</lastBuildDate>
{items}
  </channel>
</rss>
"""


def render_sitemap(issues) -> str:
    urls = [f"  <url><loc>{SITE_URL}/</loc></url>"]
    for it in sorted(issues, key=lambda x: x["date"], reverse=True):
        urls.append(f"  <url><loc>{issue_url(it['number'])}</loc></url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )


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
    seen = {}
    for it in issues:
        if it["number"] in seen:
            raise SystemExit(f"期号重复：第 {it['number']} 期（{seen[it['number']]} / {it['path'].name}）")
        seen[it["number"]] = it["path"].name

    DOCS_DIR.mkdir(exist_ok=True)
    (DOCS_DIR / "style.css").write_text(CSS, encoding="utf-8")
    (DOCS_DIR / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")

    for i, it in enumerate(issues):
        prev_issue = issues[i - 1] if i > 0 else None
        next_issue = issues[i + 1] if i + 1 < len(issues) else None
        (DOCS_DIR / f"issue-{it['number']:03d}.html").write_text(
            render_issue(prev_issue, it, next_issue), encoding="utf-8"
        )

    (DOCS_DIR / "index.html").write_text(render_index(issues), encoding="utf-8")
    (DOCS_DIR / "feed.xml").write_text(render_feed(issues), encoding="utf-8")
    (DOCS_DIR / "sitemap.xml").write_text(render_sitemap(issues), encoding="utf-8")
    (DOCS_DIR / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    (DOCS_DIR / "404.html").write_text(
        head("404 · " + SITE_NAME, "页面不存在", f"{SITE_URL}/")
        + "<body>"
        + site_header()
        + '<main><div class="wrap"><h1 class="issue-title">404</h1><p>这一页不存在。<a href="./">回到目录</a></p></div></main>'
        + site_footer()
        + "</body></html>",
        encoding="utf-8",
    )
    update_readme(issues)
    print(f"built {len(issues)} issue page(s) → {DOCS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
