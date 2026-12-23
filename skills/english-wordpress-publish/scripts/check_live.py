# -*- coding: utf-8 -*-
"""Read-only checks against the live server: credentials, categories, a published post."""

import argparse
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as bp  # noqa: E402
import wp_client as wp  # noqa: E402


def first_diff(want, got):
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, got).get_opcodes():
        if tag != "equal":
            return tag, want[max(0, i1 - 40): i2 + 40], got[max(0, j1 - 40): j2 + 40]
    return None, "", ""


def check_post(http, base, post_id, preview=None):
    data = wp.get_post(http, base, post_id)
    raw = data.get("content", {}).get("raw", "") or ""
    rendered = data.get("content", {}).get("rendered", "") or ""
    print(f"ID {post_id}｜{data['status']}｜分類 {data.get('categories')}｜更新 {data.get('modified_gmt')}Z｜{data.get('link')}")
    print(f"標題：{wp.strip_markup(data['title']['rendered'])}")
    pages = len(re.findall(r"<!--nextpage-->", raw)) + 1
    print(f"存庫分頁 {pages} 頁｜段落 <p> {len(re.findall(r'<p[ >]', rendered))}｜<h2> {len(re.findall(r'<h2', rendered))}｜<ol> {len(re.findall(r'<ol', rendered))}")
    if re.search(r"<ol", rendered):
        print("注意：站上出現 <ol>，很可能是年份開頭段落被 markdown 當成有序列表")
    if preview:
        want, got = bp.plain(preview.read_text(encoding="utf-8")), bp.plain(raw)
        print(f"逐字比對（上傳內容 vs 存庫 raw）：本地 {len(want)} 字 / 線上 {len(got)} 字 → {'一致' if want == got else '不一致'}")
        if want != got:
            tag, a, b = first_diff(want, got)
            print(f"  首處差異 {tag}\n  本地 ...{a}...\n  線上 ...{b}...")
    if pages > 1 and data.get("link"):
        if data["status"] == "publish":
            check_front(http, data["link"], raw, pages)
        else:
            print(f"狀態 {data['status']} 不對外渲染，跳過前端抽檢（發布後再核）")


def check_front(http, link, raw, pages):
    """分頁由主題在瀏覽器端渲染，REST 裡看不到，所以要抓公開頁面逐頁確認。

    判定方式是把站上 raw 按 nextpage 切頁，取每頁正文前 60 字（去標籤、去空白）當
    指紋，確認抓回的那一頁真的含該指紋，而不是只看見導航連結。
    """
    fingerprints = [bp.plain(part)[:60] for part in raw.split("<!--nextpage-->")]
    if len(fingerprints) != pages:
        print(f"警告：raw 切出 {len(fingerprints)} 頁，與 nextpage 計數 {pages} 不符")
    targets = [1, 2, pages] if pages >= 3 else [1, pages]
    for number in dict.fromkeys(targets):
        url = wp.page_url(link, number)
        html = wp.call(http, "get", url).text
        body = bp.plain(html)
        nav = len(set(re.findall(r'href="' + re.escape(link) + r'(\d+)/"', html)))
        want = fingerprints[number - 1]
        mark = "OK" if want and want in body else "錯頁"
        print(f"前端第 {number} 頁：頁碼導航 {nav} 條｜正文指紋 {mark}｜{len(html):,} bytes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--whoami", action="store_true", help="只驗證憑據與站點連通")
    ap.add_argument("--categories", action="store_true", help="列出分類 ID 與名稱")
    ap.add_argument("--post", type=int, help="核對已發布文章")
    ap.add_argument("--preview", type=Path, help="本地預覽檔，用於逐字比對")
    ap.add_argument("--find", help="按標題查站上文章")
    args = ap.parse_args()

    cfg = wp.load_config()
    http = wp.session(cfg)
    if args.whoami:
        me = wp.whoami(cfg)
        print(f"認證 OK｜用戶 {me['name']}（id {me['id']}）｜API {cfg['base']}｜憑據來源 {cfg['source']}")
        return
    if args.categories:
        for cat in wp.list_categories(http, cfg["base"]):
            print(f"{cat['id']:>4}  {cat['name']}  (slug={cat['slug']}, count={cat['count']})")
        return
    if args.find:
        found = wp.find_post_by_title(http, cfg["base"], args.find)
        print(found if found else f"站上沒有標題完全等於「{args.find}」的文章")
        return
    if args.post:
        check_post(http, cfg["base"], args.post, args.preview)
        return
    sys.exit("請指定 --whoami / --categories / --find / --post")


if __name__ == "__main__":
    main()
