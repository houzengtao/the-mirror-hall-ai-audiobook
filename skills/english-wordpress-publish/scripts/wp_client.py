# -*- coding: utf-8 -*-
"""WordPress REST client: credential resolution and post lookup.

Credentials are never stored in this skill. They come from the environment
(WP_URL / WP_USER / WP_APP_PASSWORD) or, failing that, from the private
reference script on disk whose path is configurable.
"""

import json
import os
import re
import sys
from pathlib import Path

import requests
from requests.auth import HTTPBasicAuth

REF_SCRIPT = Path(os.environ["WP_REF_SCRIPT"]) if os.environ.get("WP_REF_SCRIPT") else None
TIMEOUT = 60


def _from_ref_script(path):
    if path is None or not path.exists():
        return None
    text = path.read_text(encoding="utf-8")

    def grab(name):
        match = re.search(rf'{name}\s*=\s*"([^"]+)"', text)
        return match.group(1) if match else None

    cfg = {
        "url": grab("wp_url"),
        "user": grab("wp_user"),
        "password": grab("wp_password"),
    }
    category = re.search(r"category_id\s*=\s*(\d+)", text)
    cfg["default_category"] = int(category.group(1)) if category else None
    return cfg if all(cfg.values()) else None


def load_config():
    """Return {"base", "user", "password", "default_category", "source"}."""
    env = {
        "url": os.environ.get("WP_URL"),
        "user": os.environ.get("WP_USER"),
        "password": os.environ.get("WP_APP_PASSWORD"),
    }
    if all(env.values()):
        cfg = dict(env, default_category=None, source="env")
    else:
        cfg = _from_ref_script(REF_SCRIPT)
        if not cfg:
            sys.exit(
                "找不到 WordPress 憑據。\n"
                f"  要麼設定環境變量 WP_URL / WP_USER / WP_APP_PASSWORD，\n"
                f"  要麼把 WP_REF_SCRIPT 指向存有 wp_url / wp_user / wp_password 的私有腳本。\n"
                f"  當前查找的參考腳本：{REF_SCRIPT}"
            )
        cfg = dict(cfg, source=str(REF_SCRIPT))
    cfg["base"] = cfg["url"].split("/wp-json")[0].rstrip("/") + "/wp-json/wp/v2"
    return cfg


def session(cfg):
    http = requests.Session()
    http.auth = HTTPBasicAuth(cfg["user"], cfg["password"])
    http.headers["User-Agent"] = "opencode-wordpress-publisher"
    bundle = os.environ.get("WP_CA_BUNDLE")
    if bundle:
        http.verify = bundle
    return http


def explain_ssl_error(url):
    host = re.sub(r"^https?://", "", url).split("/")[0]
    sys.exit(
        f"TLS 憑證驗證失敗：{host}\n"
        f"  原因：憑證鏈裡出現自簽名證書，通常是網路側做了 TLS 攔截（機構過濾、代理、vpn）。\n"
        "  安全做法：\n"
        "    1) 換到不做攔截的網路出口後重跑；或\n"
        "    2) 取得該攔截網路的可信根證書，設 WP_CA_BUNDLE=<ca.pem>（或 REQUESTS_CA_BUNDLE）。\n"
        "  本工具不提供跳過憑證驗證的選項——那等於把應用密碼暴露給中間人。"
    )


def call(http, method, url, **kw):
    """Single exit for HTTP so a filtered network never surfaces as a traceback."""
    kw.setdefault("timeout", TIMEOUT)
    try:
        return getattr(http, method)(url, **kw)
    except requests.exceptions.SSLError:
        explain_ssl_error(url)
    except requests.exceptions.ConnectionError as exc:
        host = re.sub(r"^https?://", "", url).split("/")[0]
        sys.exit(
            f"連不上 {host}：{type(exc).__name__}: {str(exc)[:200]}\n"
            "  先確認網路出口與站點可達；本工具不會繞過網路過濾。"
        )


def whoami(cfg):
    http = session(cfg)
    response = call(http, "get", f"{cfg['base']}/users/me?context=edit")
    if response.status_code != 200:
        sys.exit(f"認證失敗 {response.status_code}：{response.text[:300]}")
    return response.json()


def find_post_by_title(http, base, title, per_page=100):
    """Exact title match across all statuses. Gutenberg may wrap titles in markup."""
    normalized = strip_markup(title).strip()
    page = 1
    while True:
        response = call(
            http,
            "get",
            f"{base}/posts",
            params={
                "search": normalized,
                "per_page": per_page,
                "status": "publish,draft,pending,private,future",
                "_fields": "id,title,status,link,categories",
                "page": page,
            },
        )
        response.raise_for_status()
        found = response.json()
        for item in found:
            if strip_markup(item["title"]["rendered"]).strip() == normalized:
                return item
        if len(found) < per_page:
            return None
        page += 1


def get_post(http, base, post_id):
    response = call(http, "get", f"{base}/posts/{post_id}?context=edit")
    if response.status_code != 200:
        sys.exit(f"讀取文章 {post_id} 失敗 {response.status_code}：{response.text[:300]}")
    return response.json()


def list_categories(http, base):
    response = call(http, "get", f"{base}/categories?per_page=100")
    response.raise_for_status()
    return response.json()


def strip_markup(text):
    return re.sub(r"<[^>]+>", "", text or "").strip()


def page_url(link, number):
    """分頁 URL：固定連結以 / 結尾，草稿連結是 ?p=ID，只能加 &page=N。第 1 頁就是本體。"""
    if number <= 1:
        return link
    if link.endswith("/"):
        return f"{link}{number}/"
    joiner = "&" if "?" in link else "?"
    return f"{link}{joiner}page={number}"
