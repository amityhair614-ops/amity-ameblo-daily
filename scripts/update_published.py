#!/usr/bin/env python3
"""公開済みの記事の一覧 data/published_posts.csv に、新しく公開された記事を足す。

使い方: python3 scripts/update_published.py [ページ数（1ページ20本。初めは2）]
自分のブログの公開ページ（記事一覧）を見るだけ。ログイン・投稿はしない。
つながらないときは何も変えずに終了コード1。記事作りは続けてよい。
"""
import csv
import json
import re
import sys
import urllib.request
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "data/published_posts.csv"
URL = "https://ameblo.jp/amityhair/entrylist-{}.html"
DATA = re.compile(r"window\.INIT_DATA\s*=\s*(\{.*?\});\s*window", re.S)


def fetch(page):
    req = urllib.request.Request(URL.format(page), headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        m = DATA.search(r.read().decode("utf-8"))
    if not m:
        raise ValueError("記事一覧の形が変わっている")
    entries = json.loads(m[1])["entryState"]["entryMap"]
    return {str(k): (e["entry_created_datetime"][:10], e["entry_title"]) for k, e in entries.items()}


def main():
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    with PATH.open(encoding="utf-8") as f:
        rows = {r["entry_id"]: (r["date"], r["title"]) for r in csv.DictReader(f)}
    before = len(rows)
    try:
        for p in range(1, pages + 1):
            rows.update(fetch(p))
    except (OSError, ValueError, KeyError) as e:
        print(f"公開済みの一覧を更新できなかった（{e}）。今ある一覧のまま続ける")
        sys.exit(1)
    with PATH.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "entry_id", "title"])
        w.writerows(sorted((d, i, t) for i, (d, t) in rows.items()))
    print(f"公開済みの記事 {len(rows)} 本（{len(rows) - before} 本追加）")


if __name__ == "__main__":
    main()
