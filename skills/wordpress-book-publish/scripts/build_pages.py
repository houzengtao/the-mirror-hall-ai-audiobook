# -*- coding: utf-8 -*-
"""Build Gutenberg block content with <!--nextpage--> breaks and verify it is verbatim.

The source markdown files are never modified: page breaks, the disclaimer and the
escaping tricks exist only in the generated upload string.
"""

import re
import sys
from html import unescape
from pathlib import Path

import markdown

NEXT_PAGE = "<!-- wp:nextpage -->\n<!--nextpage-->\n<!-- /wp:nextpage -->"
SEP_BLOCK = (
    "<!-- wp:separator -->\n"
    '<hr class="wp-block-separator has-alpha-channel-opacity" />\n'
    "<!-- /wp:separator -->"
)
PART = re.compile(r"<p>.*?</p>|<hr\s*/>|<h[1-6]>.*?</h[1-6]>|<blockquote>.*?</blockquote>", re.S)


def chapter_files(root, pattern):
    root = Path(root)
    files = sorted(root.glob(pattern)) if root.is_dir() else [root]
    if not files:
        sys.exit(f"{root} 裡找不到匹配 {pattern} 的章節檔")
    return files


def escape_year_lines(body):
    # "1978. The construction site." 會被 markdown 當成有序列表，整段吞掉年份
    return re.sub(r"^(\d{1,4})\.\s", r"\1\\. ", body, flags=re.M)


def plain(text):
    text = re.sub(r"<!--[^>]*-->", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", "", unescape(text))


def heading_block(level, text):
    cls = ' class="wp-block-heading"' if level >= 2 else ""
    inner = re.sub(r"<[^>]+>", "", markdown.markdown(text))
    return (
        f'<!-- wp:heading {{"level":{level}}} -->\n'
        f"<h{level}{cls}>{inner}</h{level}>\n"
        "<!-- /wp:heading -->"
    )


def html_to_blocks(html):
    blocks, seen = [], 0
    for match in PART.finditer(html):
        seen += 1
        tag = match.group(0)
        if tag.startswith("<p>"):
            blocks.append(f"<!-- wp:paragraph -->\n{tag}\n<!-- /wp:paragraph -->")
        elif tag.startswith("<hr"):
            blocks.append(SEP_BLOCK)
        elif tag.startswith("<h"):
            blocks.append(heading_block(int(tag[2]), re.sub(r"^<h\d>|</h\d>$", "", tag)))
        else:
            blocks.append(f"<!-- wp:quote -->\n{tag}\n<!-- /wp:quote -->")
    leftovers = PART.sub("", html).strip()
    if leftovers:
        blocks.append(f"<!-- wp:freeform -->\n{leftovers}\n<!-- /wp:freeform -->")
    return blocks, seen


def build(files, disclaimer):
    pages, blocks = [], 0
    for index, path in enumerate(files):
        lines = path.read_text(encoding="utf-8").splitlines()
        title_line = lines[0] if lines and lines[0].startswith("#") else None
        body = "\n".join(lines[1:] if title_line else lines).strip()
        page_blocks, count = html_to_blocks(markdown.markdown(escape_year_lines(body), extensions=["fenced_code", "tables"]))
        blocks += count
        page = []
        if index == 0 and disclaimer:
            page.append(f"<!-- wp:paragraph -->\n<p><em>{disclaimer}</em></p>\n<!-- /wp:paragraph -->")
        if title_line:
            page.append(heading_block(2, title_line.lstrip("# ").strip()))
        page.extend(page_blocks)
        pages.append("\n".join(page))
    content = ("\n" + NEXT_PAGE + "\n").join(pages)
    return pages, content, blocks


def verify(pages, files, disclaimer):
    """逐頁比對渲染結果與源文件，防 markdown 吞字（年份列表、實體轉義等）。"""
    if len(pages) != len(files):
        sys.exit(f"分頁數 {len(pages)} 與章節數 {len(files)} 不符")
    bad = []
    for index, path in enumerate(files):
        source = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip() != "---"]
        expected = plain("\n".join(source)).replace("**", "").replace("#", "").replace("\\", "")
        got = plain(pages[index])
        if index == 0 and disclaimer:
            got = got.replace(plain(disclaimer), "", 1)
        if got != expected:
            bad.append(path.name)
    if bad:
        sys.exit(f"逐字校驗失敗，內文與源文件不一致：{bad[:8]}")
    return len(pages)
