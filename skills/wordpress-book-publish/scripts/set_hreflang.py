# -*- coding: utf-8 -*-
"""Write bilingual (zh-CN / en) hreflang alternate tags to paired WordPress posts.

Mirrors the site's own interface (see private-dir/Write_hreflang.py for the reference):
  - meta key: custom_hreflang_tags (registered REST-writable string)
  - for a post in language X: emit <link rel="alternate" hreflang="Y" href="...">
    for every OTHER language in the pair, plus x-default -> English URL
  - never emit a tag pointing at the post's own language
  - POST {"meta": {"custom_hreflang_tags": value}} to /posts/<id>

Credentials are never stored here; wp_client resolves them. Pairs come from a
small JSON file (see --pairs-file) or can be built from two publish manifests
(--from-manifests). Source posts/content are never touched -- only the meta.
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wp_client as wp

META_KEY = "custom_hreflang_tags"
LANGS = ("zh-cn", "en")
DEFAULT_LANG = "en"          # x-default target, per site convention
API_DELAY = 0.5              # avoid rate limiting
TEMP_ROOT = Path(os.environ.get("TEMP", "/tmp"))


def tag(lang, url):
    return '<link rel="alternate" hreflang="%s" href="%s" />' % (lang, url)


def build_tags(current_lang, urls):
    """Skip self, list other languages, then x-default -> English."""
    lines = []
    for lang in LANGS:
        if lang != current_lang and urls.get(lang):
            lines.append(tag(lang, urls[lang]))
    if urls.get(DEFAULT_LANG):
        lines.append(tag("x-default", urls[DEFAULT_LANG]))
    return "\n".join(lines)


def manifest(tag_name):
    path = TEMP_ROOT / ("wp_tech_%s" % tag_name) / "manifest.json"
    if not path.exists():
        sys.exit("找不到 manifest：%s\n  先跑一次 publish_tech.py 的发布；或改用 --pairs-file。" % path)
    return json.loads(path.read_text(encoding="utf-8"))


def pairs_from_manifests(zh_tag, en_tag):
    """Pair entries by the leading NN- of their stem (01<->01, 02<->02 ...)."""
    def indexed(m, cat):
        out = {}
        for e in m["entries"]:
            if cat not in e.get("post_categories", []):
                continue
            match = re.match(r"(\d+)", e["stem"])
            if match:
                out[int(match.group(1))] = e
        return out
    zh = indexed(manifest(zh_tag), 18)
    en = indexed(manifest(en_tag), 5)
    keys = sorted(set(zh) & set(en))
    if not keys:
        sys.exit("两个 manifest 无法按序号配对（中文分类 18 / 英文分类 5）。")
    return [
        {"label": "%02d" % k, "zh-cn": zh[k]["id"], "en": en[k]["id"]}
        for k in keys
    ]


def load_pairs(args):
    if args.pair:
        return [{"label": "%s/%s" % (args.pair[0], args.pair[1]),
                 "zh-cn": int(args.pair[0]), "en": int(args.pair[1])}]
    if args.pairs_file:
        data = json.loads(Path(args.pairs_file).read_text(encoding="utf-8"))
        pairs = data["pairs"] if isinstance(data, dict) else data
    elif args.from_manifests:
        pairs = pairs_from_manifests(args.from_manifests[0], args.from_manifests[1])
    else:
        sys.exit("请用 --pair <中文ID> <英文ID>、--pairs-file 或 --from-manifests 指定配对。")
    for p in pairs:
        for lang in LANGS:
            if lang not in p:
                sys.exit("配对缺少 %s：%r" % (lang, p))
    return pairs


def post_url(http, base, post_id):
    return wp.get_post(http, base, post_id)["link"]


def apply_pairs(http, base, pairs):
    done = 0
    for p in pairs:
        label = p.get("label", "")
        urls, ids = {}, {}
        for lang in LANGS:
            ids[lang] = p[lang]
            urls[lang] = p.get(lang + "_url") or post_url(http, base, p[lang])
        print("==== 配对 %s ====" % label)
        for lang in LANGS:
            value = build_tags(lang, urls)
            post_id = ids[lang]
            resp = wp.call(http, "post", "%s/posts/%s" % (base, post_id),
                           json={"meta": {META_KEY: value.strip()}})
            if resp.status_code != 200:
                sys.exit("写入失败 %s (%s) %s: %s" % (post_id, lang, resp.status_code, resp.text[:300]))
            print("  %-5s id=%s 写入 %d 条 alternate" % (lang, post_id, value.count("<link")))
            done += 1
            time.sleep(API_DELAY)
    return done


def verify_pairs(http, base, pairs):
    all_ok = True
    for p in pairs:
        label = p.get("label", "")
        urls, ids = {}, {}
        for lang in LANGS:
            ids[lang] = p[lang]
            urls[lang] = p.get(lang + "_url") or post_url(http, base, p[lang])
        print("==== 配对 %s ====" % label)
        for lang in LANGS:
            post_id = ids[lang]
            expected = build_tags(lang, urls).strip()
            stored = (wp.get_post(http, base, post_id).get("meta", {}) or {}).get(META_KEY, "") or ""
            ok = stored.strip() == expected
            # front-end: the theme echoes custom_hreflang_tags into <head>
            page = wp.call(http, "get", urls[lang]).text
            missing = [t for t in expected.split("\n") if t not in page]
            front_ok = not missing
            ok = ok and front_ok
            all_ok &= ok
            print("  %-5s id=%s 存库 %s | 前端 %s%s" % (
                lang, post_id,
                "OK" if stored.strip() == expected else "MISMATCH",
                "OK" if front_ok else "MISSING",
                "" if ok else "  -> 检查：%r" % (missing or stored[:120]),
            ))
    print("TOTAL:", "ALL PASS" if all_ok else "HAS FAIL")
    return all_ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pair", nargs=2, metavar=("ZH_ID", "EN_ID"),
                    help="直接指定一对：中文文章 ID + 英文文章 ID（不用写 JSON）")
    ap.add_argument("--pairs-file", help="JSON 文件：{\"pairs\":[{\"label\":\"01\",\"zh-cn\":3163,\"en\":3168}, ...]}")
    ap.add_argument("--from-manifests", nargs=2, metavar=("ZH_TAG", "EN_TAG"),
                    help="从两次发布的 manifest 按序号配对")
    ap.add_argument("--dry-run", action="store_true", help="只生成并打印标签，不联网")
    ap.add_argument("--apply", action="store_true", help="写入 meta（需同时 --yes）")
    ap.add_argument("--yes", action="store_true", help="确认写入")
    ap.add_argument("--verify", action="store_true", help="核验存库 meta 与前端标签")
    args = ap.parse_args()

    pairs = load_pairs(args)

    if args.dry_run:
        for p in pairs:
            print("==== 配对 %s: %s ====" % (
                p.get("label", ""), " ".join("%s=%s" % (l, p[l]) for l in LANGS)))
            urls = {}
            for lang in LANGS:
                urls[lang] = p.get(lang + "_url") or ("<%s URL 发布时由 API 读取>" % lang)
            for lang in LANGS:
                print("  %-5s -> %s" % (lang, build_tags(lang, urls).replace("\n", " | ")))
        print("dry-run：未连线、未写入。")
        return

    cfg = wp.load_config()
    http = wp.session(cfg)
    if args.apply:
        if not args.yes:
            sys.exit("写入需要 --yes 明确确认。")
        count = apply_pairs(http, cfg["base"], pairs)
        print("写入完成：%d 个语言版本。" % count)
    elif args.verify:
        sys.exit(0) if verify_pairs(http, cfg["base"], pairs) else sys.exit(1)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
