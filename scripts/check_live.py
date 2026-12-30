#!/usr/bin/env python3
"""公開されたページを見て、投稿のときの抜けを探す（2026-12-31 本人の指示「不具合をチェックして」）。

使い方: python3 scripts/check_live.py [日数(7)]
見るだけ（ログイン・変更はしない）。アメブロ：本文が最後まであるか・商品リンク・同じ題名の2回投稿。WordPress：本文と商品リンク。
見つかったことは毎朝の報告に書く。直すのは本人。つながらない日は飛ばす。
"""
import csv
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
PARTS = ["早速クイズです", "今回の記事の大事なポイント", "お客様からの質問", "まとめ", "クイズの答え", "LINEにてご予約"]
SITES = {"アメブロ": ("posts", "published_posts.csv", "entry_id", "https://ameblo.jp/amityhair/entry-{}.html", r"d\.odsyms15\.com/click"),
         "WordPress": ("wp", "wp_published.csv", "id", "https://tomooono.com/?p={}", r"amzn\.to|af\.moshimo|kaerebaLink|rakuten\.co\.jp|d\.odsyms15|hb\.afl")}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (iPhone)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8", "replace")
    except OSError as e:
        return e


def norm(s):
    return re.sub(r"\s", "", unescape(s))


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    since = (datetime.now(ZoneInfo("Asia/Tokyo")) - timedelta(days=days)).strftime("%Y-%m-%d")
    found = 0
    for site, (folder, table, key, url, link) in SITES.items():
        with (ROOT / "data" / table).open(encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f)]
        metas = [json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / folder).glob("*/meta.json") if p.parent.name >= since]
        jobs = [(m, [r for r in rows if norm(r["title"]) == norm(m["title"])]) for m in sorted(metas, key=lambda m: m["date"])]
        live = [(m, r) for m, rs in jobs for r in rs]
        with ThreadPoolExecutor(4) as ex:
            pages = list(ex.map(lambda x: get(url.format(x[1][key])), live))
        for m, rs in jobs:
            if not rs:
                print(f"{site} {m['date']} まだ投稿が見つからない: {m['title']}")
            if len(rs) > 1:
                found += 1
                print(f"要確認 {site} {m['date']} 同じ題名が {len(rs)} 本ある（1本だけ残す）: " + " / ".join(url.format(r[key]) for r in rs))
        for (m, r), page in zip(live, pages):
            if not isinstance(page, str):
                print(f"{site} {m['date']} 確かめられなかった（{page}）")
                continue
            missing = [x for x in PARTS if x not in page]
            if missing and m["date"] >= "2026-12-27":
                found += 1
                print(f"要確認 {site} {m['date']} 本文に無い部品: {'、'.join(missing)}　{url.format(r[key])}")
            if m.get("affiliate_ids") and not re.search(link, page):
                found += 1
                print(f"要確認 {site} {m['date']} 商品のリンクが見つからない: {url.format(r[key])}")
    print(f"要確認 {found} 件" if found else "公開ページの抜けなし")


if __name__ == "__main__":
    main()
