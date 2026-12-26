#!/usr/bin/env python3
"""アメブロの本文を1文ごとに1行あける（2026-12-26 本人の指示）。

使い方: python3 scripts/space_lines.py YYYY-MM-DD
posts/日付/article.html の <p>1文目。<br>2文目。</p> を、空行をはさんだ1文ずつの段落に直す。何回実行しても同じ結果になる。
あわせて、LINE の枠のすぐ上に「この記事を書いた人」と商品の情報を確かめた日を入れる（rules/ai_affiliate.md「7.」）。
リンクのある段落・「」の中・LINE から下の部品は変えない。
"""
import json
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


def author_box(checked):
    """書いた人と、商品の情報を確かめた日"""
    p = json.loads((ROOT / "rules/profile.json").read_text(encoding="utf-8"))
    pref = re.match(r".+?[都道府県].+?[市区町村]", p["store_info"]["address"])[0]
    lines = ["この記事を書いた人", f"{p['salon_name']}の小野（{pref}の美容室）"]
    if checked:
        y, m, d = map(int, checked.split("-"))
        lines.append(f"商品の情報は{y}年{m}月{d}日に確認しました。")
    first = f'<p style="font-weight:bold;color:#406f61;">{lines[0]}</p>'
    return ('<div style="margin:30px 0;padding:16px 18px;border:1px solid #dce7e3;border-radius:12px;font-size:14px;">'
            + first + "".join(f"<p>{x}</p>" for x in lines[1:]) + "</div>\n")


def checked_day(product_check, ids):
    """使った商品を全部確かめているときだけ、その日（いちばん古い日）を返す"""
    days = [product_check[k]["date"] for k in ids if product_check.get(k, {}).get("urls")]
    return min(days) if days and len(days) == len(ids) else ""


def add_author(html, checked):
    html = re.sub(r"<div[^>]*><p[^>]*>この記事を書いた人</p>.*?</div>\n", "", html)
    at = html.rfind("\n<div", 0, max(html.find("LINEにてご予約"), 0)) + 1
    return html[:at] + author_box(checked) + html[at:] if at else html


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        sys.exit("使い方: python3 scripts/space_lines.py YYYY-MM-DD")
    path = ROOT / "posts" / sys.argv[1] / "article.html"
    meta = json.loads((path.parent / "meta.json").read_text(encoding="utf-8"))
    day = checked_day(meta.get("product_check") or {}, meta.get("affiliate_ids") or [])
    path.write_text(add_author(space(path.read_text(encoding="utf-8")), day), encoding="utf-8")
    print("OK 1文ごとに1行あけた:", path.relative_to(ROOT))
