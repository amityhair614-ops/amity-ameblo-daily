#!/usr/bin/env python3
"""アメブロの本文を1文ごとに1行あける（2026-12-26 本人の指示）。

使い方: python3 scripts/space_lines.py YYYY-MM-DD
posts/日付/article.html の <p>1文目。<br>2文目。</p> を、空行をはさんだ1文ずつの段落に直す。何回実行しても同じ結果になる。
リンクのある段落・「」の中・LINE から下の部品は変えない。
"""
import re
import sys
from pathlib import Path

BLANK = "<p><br></p>"
ROOT = Path(__file__).resolve().parent.parent


def split_lines(html, sep):
    def one(m):
        if "<a " in m[1]:
            return m[0]
        parts = [x.strip() for x in re.split(r"<br>|(?<=[。！？])(?![」』）<])", m[1]) if x.strip()]
        if len(parts) < 2 or any(x.count("<strong") != x.count("</strong>") or x.count("「") != x.count("」") for x in parts):
            return m[0]
        return sep.join(f"<p>{x}</p>" for x in parts)
    head, line, tail = html.partition("LINEにてご予約")
    return re.sub(r"<p>(.*?)</p>", one, head, flags=re.S) + line + tail


def space(html):
    return split_lines(html, f"\n{BLANK}\n")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        sys.exit("使い方: python3 scripts/space_lines.py YYYY-MM-DD")
    path = ROOT / "posts" / sys.argv[1] / "article.html"
    path.write_text(space(path.read_text(encoding="utf-8")), encoding="utf-8")
    print("OK 1文ごとに1行あけた:", path.relative_to(ROOT))
