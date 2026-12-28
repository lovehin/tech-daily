#!/usr/bin/env python3
"""网络小工具：探测环境变量里的代理，若已失效就清掉，让 requests 直连。

（NAS 的 127.0.0.1:7890 代理偶发节点全挂：请求会一直挂着，导致采集/校验/推送全失败。
本模块只在代理明显不通时禁用代理，代理正常时保持原样。）
"""
from __future__ import annotations

import os

import requests

PROXY_KEYS = ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY")


def disabled() -> bool:
    return os.environ.get("TECH_DAILY_NO_PROXY") == "1"


def ensure_network(timeout: float = 3.0) -> bool:
    """返回 True 表示代理仍可用（或本来就没有代理），False 表示已改直连。"""
    if disabled():
        return False
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") or os.environ.get("http_proxy")
    if not proxy:
        return True
    try:
        r = requests.get("http://www.gstatic.com/generate_204",
                         proxies={"http": proxy, "https": proxy}, timeout=timeout)
        if r.status_code in (200, 204):
            return True
    except Exception:  # noqa: BLE001
        pass
    for k in PROXY_KEYS:
        os.environ.pop(k, None)
    print(f"[netutil] 代理 {proxy} 不通，已切直连")
    return False
