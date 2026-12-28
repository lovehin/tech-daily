#!/usr/bin/env python3
"""校验并发布一期「科技爱好者日刊」。

用法：
  python3 scripts/publish_issue.py drafts/2026-12-25.md [--no-push]

约定：
- 草稿第一行：# 科技爱好者日刊（第 N 期）：<话题>
- 第三行（前 8 行内）：2026年12月25日
- 必有小节：今日话题 / 一句话新闻 / 工具 / 言论
- 全文 800–1800 汉字；所有外链必须能打开；30 天内用过的链接不能再用
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

import requests

from netutil import ensure_network

ROOT = Path(__file__).resolve().parents[1]
ISSUES_DIR = ROOT / "issues"
CANDIDATES = ROOT / "state" / "candidates.json"
SITE_URL = "https://lovehin.github.io/tech-daily"
CST = timezone(timedelta(hours=8))

TITLE_RE = re.compile(r"^#\s*科技爱好者日刊（第\s*(\d+)\s*期）：(.+?)\s*$")
DATE_RE = re.compile(r"(\d{4})年(\d{1,2})月(\d{1,2})日")
URL_RE = re.compile(r"https?://[^\s<>()（）【】\[\]\"'`,，。；;]+")
IMG_MD_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
REQUIRED = ["今日话题", "一句话新闻", "工具", "言论"]

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)


def norm_url(u: str) -> str:
    u = u.strip().rstrip(".,;:!?")
    sp = urlsplit(u)
    q = [(k, v) for k, v in parse_qsl(sp.query) if not k.lower().startswith("utm_")]
    return urlunsplit((sp.scheme.lower(), sp.netloc.lower(), sp.path.rstrip("/"), urlencode(q), ""))


def cjk_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def read_issue_meta(path: Path):
    text = path.read_text(encoding="utf-8")
    m = TITLE_RE.match(text.splitlines()[0].strip()) if text else None
    number = int(m.group(1)) if m else None
    date = None
    for line in text.splitlines()[1:8]:
        dm = DATE_RE.search(line)
        if dm:
            date = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
            break
    return number, date, text


def existing_issues():
    out = []
    for p in ISSUES_DIR.glob("issue-*.md"):
        number, date, text = read_issue_meta(p)
        if number is not None:
            out.append({"number": number, "date": date, "path": p, "text": text})
    return sorted(out, key=lambda x: x["number"])


def check_url(url: str):
    """返回 (ok, status_or_error)。"""
    headers = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"}
    last = ""
    for attempt in range(2):
        try:
            r = requests.get(url, headers=headers, timeout=15, allow_redirects=True, stream=True)
            code = r.status_code
            r.close()
            if 200 <= code < 400 or code in (403, 429):
                return True, code
            last = f"HTTP {code}"
            if 404 <= code < 500 and code not in (403, 429):
                return False, last
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {e}"
        time.sleep(1)
    return False, last


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", help="草稿 Markdown 路径")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--date", help="覆盖今天的日期（YYYY-MM-DD，仅测试/补发用）")
    args = ap.parse_args()
    ensure_network()

    draft_path = Path(args.draft)
    if not draft_path.exists():
        print(f"FAIL: 草稿不存在 {draft_path}")
        return 2
    text = draft_path.read_text(encoding="utf-8").strip("\n")
    lines = text.splitlines()

    today = datetime.strptime(args.date, "%Y-%m-%d").date() if args.date else datetime.now(CST).date()
    today_tuple = (today.year, today.month, today.day)

    issues = existing_issues()
    for it in issues:
        if it["date"] == today_tuple:
            print(f"SKIP 今日已发布过：第 {it['number']} 期（{it['path'].name}）")
            return 0

    expected = (issues[-1]["number"] + 1) if issues else 1

    errors = []
    m = TITLE_RE.match(lines[0].strip()) if lines else None
    if not m:
        errors.append("第一行必须是：# 科技爱好者日刊（第 N 期）：<话题>")
        number, topic = expected, ""
    else:
        number = int(m.group(1))
        topic = m.group(2).strip()
        if number != expected:
            errors.append(f"期号不对：草稿写第 {number} 期，应为第 {expected} 期")
        if not topic or len(topic) > 40:
            errors.append("话题标题应为 1–40 字")

    date_line_idx = None
    date_val = None
    for i, line in enumerate(lines[1:10], start=1):
        dm = DATE_RE.search(line)
        if dm:
            date_val = (int(dm.group(1)), int(dm.group(2)), int(dm.group(3)))
            date_line_idx = i
            break
    if date_val is None:
        errors.append("前 10 行里找不到日期（形如 2026年12月25日）")
    elif date_val != today_tuple:
        errors.append(f"日期应为今天 {today.isoformat()}，草稿写的是 {date_val}")

    heads = re.findall(r"^##\s+(.+?)\s*$", text, flags=re.M)
    for sec in REQUIRED:
        if sec not in heads:
            errors.append(f"缺少小节：## {sec}")

    n_cjk = cjk_count(text)
    if n_cjk < 1100:
        errors.append(f"汉字只有 {n_cjk}，太少（目标 1200–1700，下限 1100）")
    if n_cjk > 2600:
        errors.append(f"汉字 {n_cjk}，太长（目标 1200–1700，上限 2600）")

    if re.search(r"(TODO|TBD|待补|占位|XXX)", text):
        errors.append("草稿里还有占位符")

    img_urls = [u.strip() for u in IMG_MD_RE.findall(text)]
    urls = [u.rstrip(".,;:!?") for u in URL_RE.findall(text)]
    urls = list(dict.fromkeys(u for u in urls if u not in img_urls))
    if len(urls) < 5:
        errors.append(f"外链只有 {len(urls)} 个，至少要有 5 个")
    if len(img_urls) < 2:
        errors.append(f"配图只有 {len(img_urls)} 张，至少要有 2 张")
    for iu in img_urls:
        if iu.startswith(SITE_URL + "/"):
            rel = iu[len(SITE_URL) + 1:]
            if not (ROOT / "docs" / rel).exists():
                errors.append(f"图片文件不存在：docs/{rel}")
        elif not iu.startswith("http"):
            errors.append(f"图片地址必须是绝对地址：{iu}")

    # 30 天内用过的链接
    cutoff = today - timedelta(days=30)
    used = set()
    for it in issues:
        if it["date"] and datetime(*it["date"]).date() >= cutoff:
            for u in URL_RE.findall(it["text"]):
                if f"{SITE_URL}/images/" in u:
                    continue
                used.add(norm_url(u))
    dup = [u for u in urls if norm_url(u) in used]

    # 链接可达性
    bad = []
    if urls:
        with cf.ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(check_url, urls))
        for u, (ok, info) in zip(urls, results):
            if not ok:
                bad.append(f"{u} → {info}")

    for d in dup:
        errors.append(f"30 天内用过这个链接：{d}")
    for b in bad:
        errors.append(f"链接打不开：{b}")

    if errors:
        print("FAIL: 校验没过")
        for e in errors:
            print(" -", e)
        return 1

    # 写入正式 issues/
    target = ISSUES_DIR / f"issue-{number:03d}.md"
    if target.exists():
        print(f"FAIL: {target.name} 已经存在")
        return 1
    target.write_text(text + "\n", encoding="utf-8")

    # 建站
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py")], cwd=ROOT, capture_output=True, text=True)
    print((r.stdout or "").strip())
    if r.returncode != 0:
        print("FAIL: build_site.py 出错：", (r.stderr or "")[-500:])
        return 1

    # git commit + push
    subprocess.run(["git", "add", "-A"], cwd=ROOT, check=True)
    cp = subprocess.run(
        ["git", "commit", "-m", f"第 {number} 期：{topic}"], cwd=ROOT, capture_output=True, text=True
    )
    if cp.returncode != 0 and "nothing to commit" not in (cp.stdout + cp.stderr):
        print("FAIL: git commit:", (cp.stdout + cp.stderr)[-500:])
        return 1

    pushed = False
    if not args.no_push:
        def _git_push(extra_args, env=None):
            try:
                return subprocess.run(
                    ["git", *extra_args, "push", "origin", "main"],
                    cwd=ROOT, capture_output=True, text=True, timeout=120, env=env,
                )
            except subprocess.TimeoutExpired:
                return None

        for attempt in range(3):
            pp = _git_push([])
            if pp is not None and pp.returncode == 0:
                pushed = True
                break
            err = "timeout" if pp is None else (pp.stderr or "")[-300:]
            print(f"push 失败（{attempt + 1}/3）：", err)
            time.sleep(15)
        if not pushed:
            # 全局代理抖动时改直连再试（清掉代理环境变量 + git -c http.proxy=）
            env = os.environ.copy()
            for k in ("https_proxy", "http_proxy", "HTTPS_PROXY", "HTTP_PROXY", "all_proxy", "ALL_PROXY"):
                env.pop(k, None)
            for attempt in range(2):
                pp = _git_push(["-c", "http.proxy="], env=env)
                if pp is not None and pp.returncode == 0:
                    pushed = True
                    print("push 成功（直连）")
                    break
                err = "timeout" if pp is None else (pp.stderr or "")[-300:]
                print(f"直连 push 失败（{attempt + 1}/2）：", err)
                time.sleep(10)
        if not pushed:
            print("FAIL: git push 多次都失败（本地已提交）")
            return 1

    # 通知 IndexNow：等 GitHub Pages 部署好（最多 150 秒），失败不影响发布
    if pushed:
        issue_u = f"{SITE_URL}/issue-{number:03d}.html"
        try:
            deadline = time.time() + 150
            live = False
            while time.time() < deadline:
                try:
                    if requests.get(issue_u, timeout=10).status_code == 200:
                        live = True
                        break
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(10)
            if live:
                ix = subprocess.run(
                    [sys.executable, str(ROOT / "scripts" / "indexnow.py"), issue_u, f"{SITE_URL}/"],
                    cwd=ROOT, capture_output=True, text=True, timeout=60,
                )
                print("IndexNow:", (ix.stdout or ix.stderr or "").strip()[:200])
            else:
                print("IndexNow: 页面 150 秒内未上线，跳过（可稍后跑 scripts/indexnow.py 补交）")
        except Exception as e:  # noqa: BLE001
            print("IndexNow 提交出错（已忽略）：", e)

    print(json.dumps({
        "published": number,
        "title": f"科技爱好者日刊（第 {number} 期）：{topic}",
        "url": f"{SITE_URL}/issue-{number:03d}.html",
        "chars": n_cjk,
        "links": len(urls),
        "pushed": pushed,
    }, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
