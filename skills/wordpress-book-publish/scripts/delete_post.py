# -*- coding: utf-8 -*-
"""Delete a post. Meant for cleaning up test drafts, so it demands the title back."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp_client as wp  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--post", type=int, required=True)
    ap.add_argument("--confirm-title", required=True, help="必須與站上標題完全一致才刪，防止刪錯正式文章")
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args()

    cfg = wp.load_config()
    http = wp.session(cfg)
    data = wp.get_post(http, cfg["base"], args.post)
    title = wp.strip_markup(data["title"]["rendered"])
    if title != args.confirm_title.strip():
        sys.exit(f"標題不符，未刪除。ID {args.post} 的標題是「{title}」，你說要刪的是「{args.confirm_title}」")
    if data["status"] == "publish" and not args.yes:
        sys.exit(f"ID {args.post}「{title}」是已發布文章，確定要刪才加 --yes")
    response = wp.call(http, "delete", f"{cfg['base']}/posts/{args.post}", params={"force": "true"})
    if response.status_code != 200 or not response.json().get("deleted"):
        sys.exit(f"刪除失敗 {response.status_code}：{response.text[:200]}")
    print(f"已刪除 ID {args.post}｜「{title}」｜原狀態 {data['status']}")


if __name__ == "__main__":
    main()
