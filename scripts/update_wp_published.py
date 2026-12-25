#!/usr/bin/env python3
"""WordPress（tomooono.com）の公開済み記事の一覧 data/wp_published.csv を新しくする。

使い方: python3 scripts/update_wp_published.py [ページ数（1ページ100本。普段は1）]
公開されている記事一覧（REST API の GET）を見るだけ。ログイン・投稿はしない。
つながらないときは何も変えずに終了コード1。記事作りは続けてよい。
"""
import csv
import html
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "data/wp_published.csv"
URL = "https://tomooono.com/wp-json/wp/v2/posts?per_page=100&page={}&_fields=id,date,title"


def fetch(page):
    req = urllib.request.Request(URL.format(page), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return {str(p["id"]): (p["date"][:10], html.unescape(p["title"]["rendered"]).strip()) for p in json.load(r)}


def main():
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    rows = {}
    if PATH.exists():
        with PATH.open(encoding="utf-8") as f:
            rows = {r["id"]: (r["date"], r["title"]) for r in csv.DictReader(f)}
    before = len(rows)
    try:
        with ThreadPoolExecutor(3) as ex:
            for got in ex.map(fetch, range(1, pages + 1)):
                rows.update(got)
    except (OSError, ValueError, KeyError) as e:
        print(f"WordPress の一覧を更新できなかった（{e}）。今ある一覧のまま続ける")
        sys.exit(1)
    with PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "id", "title"])
        w.writerows(sorted((d, i, t) for i, (d, t) in rows.items()))
    print(f"WordPress の公開済みの記事 {len(rows)} 本（{len(rows) - before} 本追加）")


if __name__ == "__main__":
    main()
