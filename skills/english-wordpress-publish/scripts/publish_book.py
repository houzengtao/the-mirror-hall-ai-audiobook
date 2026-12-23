# -*- coding: utf-8 -*-
"""Publish an English markdown book (or one article) to WordPress as a paginated post.

Same builder as the Chinese skill, but English-only by default: category 6, and a
CJK tripwire that refuses to post a Chinese manuscript into the English category.

Local build and verbatim check always run first. Writing to the server requires
--yes, so a dry run can never post by accident.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as bp  # noqa: E402
import wp_client as wp  # noqa: E402

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
CJK_RATIO_LIMIT = 0.002


def language_guard(pages):
    """英文分類只收英文稿；少量引用中文詞放行，整本中文稿攔下。"""
    cjk = sum(len(CJK.findall(page)) for page in pages)
    if not cjk:
        return
    total = sum(len(bp.plain(page)) for page in pages)
    ratio = cjk / max(total, 1)
    if ratio > CJK_RATIO_LIMIT:
        sys.exit(
            f"內文含 {cjk:,} 個中文字（占正文 {ratio:.1%}），這看起來是中文稿。\n"
            "  本 skill 只發英文版（分類 6 / Humanities）。中文稿請改用 wordpress-book-publish（分類 10）。\n"
            "  真要發這篇就先把正文翻成英文，不要繞過這個檢查。"
        )
    print(f"提示：偵測到 {cjk} 個中文字（占正文 {ratio:.3%}），視為英文稿裡的引用，繼續。")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="章節目錄，或單一個 .md 檔案")
    ap.add_argument("--glob", default="[0-9][0-9]_*.md", help="目錄模式，預設 NN_*.md")
    ap.add_argument("--title", help="文章標題（英文）；站上有同名文章時預設更新它")
    ap.add_argument("--post", type=int, help="直接指定文章 ID 更新，跳過同名查找")
    ap.add_argument("--category", type=int, default=6, help="分類 ID，預設 6（英文 Humanities）")
    ap.add_argument("--status", default="publish", choices=["publish", "draft", "pending", "private"])
    ap.add_argument("--disclaimer", default="", help="加在正文最前的英文虛構聲明，預設不加")
    ap.add_argument("--preview", help="預覽檔輸出路徑，預設 <root>/_wp_preview.html")
    ap.add_argument("--dry-run", action="store_true", help="只構建與校驗，絕不連伺服器")
    ap.add_argument("--force-new", action="store_true", help="即使同名也新建一篇")
    ap.add_argument("--yes", action="store_true", help="確認寫入伺服器")
    args = ap.parse_args()

    files = bp.chapter_files(Path(args.root), args.glob)
    pages, content, blocks = bp.build(files, args.disclaimer)
    bp.verify(pages, files, args.disclaimer)
    language_guard(pages)
    preview = Path(args.preview) if args.preview else (files[0].parent / "_wp_preview.html")
    preview.write_text(content, encoding="utf-8")
    size = len(content.encode("utf-8"))
    print(f"逐字校驗 PASS｜章節檔 {len(files)}｜分頁 {len(pages)}｜段落區塊 {blocks}｜{size:,} bytes")
    print(f"分頁頁碼可用：{'是' if len(pages) > 1 else '否（單頁）'}｜預覽：{preview}")

    if args.dry_run:
        print("dry-run：未連線、未上傳")
        return
    if not args.yes:
        sys.exit("加 --yes 才會寫入伺服器（先跑 --dry-run 看預覽與校驗結果）")

    cfg = wp.load_config()
    http = wp.session(cfg)
    base = cfg["base"]

    if args.post:
        target, action, new_category = f"{base}/posts/{args.post}", f"更新 ID {args.post}", None
    else:
        if not args.title:
            sys.exit("--title 與 --post 至少給一個")
        existing = None if args.force_new else wp.find_post_by_title(http, base, args.title)
        if existing:
            target = f"{base}/posts/{existing['id']}"
            action, new_category = f"更新同名文章 ID {existing['id']}（原 {existing['status']}）", None
        else:
            new_category = args.category if args.category is not None else cfg.get("default_category")
            if new_category is None:
                sys.exit("站上是新建文章，必須給 --category（用 check_live.py --categories 查）")
            target, action = f"{base}/posts", f"新建文章，分類 {new_category}"

    payload = {"content": content, "status": args.status}
    if new_category is not None:
        payload["title"] = args.title
        payload["categories"] = [new_category]
    print(f"動作：{action}｜status={args.status}｜憑據來源：{cfg['source']}")
    response = wp.call(http, "post", target, json=payload, timeout=600)
    if response.status_code not in (200, 201):
        detail = wp.strip_markup(response.text)[:200] or response.text[:200]
        sys.exit(f"上傳失敗 {response.status_code}｜{target}\n  {detail}")
    data = response.json()
    print(f"完成｜ID {data['id']}｜{data['status']}｜分類 {data.get('categories')}｜{data['link']}")
    if len(pages) > 1:
        print(f"分頁第 2 頁：{wp.page_url(data['link'], 2)}")


if __name__ == "__main__":
    main()
