#!/usr/bin/env python3
"""美容アイテムnote用の記事を確かめる（rules/item_note.md）。

使い方: python3 scripts/check_inote.py YYYY-MM-DD
inote/日付/article.txt（1行目がタイトル、3行目から本文。文字だけ）と meta.json を見る。
"""
import json
import re
import sys

import check_post as cp
import check_wp as wp

AD = "※この記事には広告（アフィリエイトリンク）が含まれます。"
TABLE = "（ここに比べる表の画像）"
AMAZON = "（Amazonのリンクを貼ったときは、ここにAmazonの決まりの一文）"
POINT = "【今回の記事の大事なポイント】"
ANSWER = "【クイズの答え】"
LENGTH = (900, 1700)
# 店のお知らせは載せない（2026-12-26 本人の指示）
SHOP = re.compile(r"LINE|ご?予約|出雲|塩冶|住所|営業時間|定休日|電話|Instagram|インスタ|来店|ご来店|料金|あわせて読みたい|https?://")


def check(date):
    ng, warn = [], []
    d, post = cp.ROOT / "inote" / date, cp.ROOT / "posts" / date
    for p in (d / "article.txt", d / "meta.json", post / "article.html", post / "meta.json"):
        if not p.exists():
            return [f"{p.relative_to(cp.ROOT)} がない"], warn
    title, _, body = (d / "article.txt").read_text(encoding="utf-8").strip().partition("\n")
    body = body.strip()
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    a_meta = json.loads((post / "meta.json").read_text(encoding="utf-8"))
    for key in ("date", "title", "main_keyword", "angle", "eyecatch", "table"):
        if not meta.get(key):
            ng.append(f"meta.json に {key} がない")
    if meta.get("date") != date:
        ng.append("meta.json の date がフォルダ名と違う")
    if meta.get("title") != title:
        ng.append("article.txt の1行目と meta.json の title が違う")
    if not 15 <= len(title) <= 45:
        warn.append(f"タイトル {len(title)} 字（15〜45字が目安）")
    for name in ("eyecatch.png", "table.png"):
        if not (d / name).exists():
            ng.append(f"{name} がない（node scripts/make_inote_images.mjs {date}）")

    # 形
    blocks = re.split(r"\n\s*\n", body)
    products = cp.load_products()
    named = {p["id"]: body.count(p["display_name"]) for p in products if p["display_name"] in body}
    head = ([AD] if named else []) + ["Amityの小野です。", "早速クイズです。"]
    if blocks[:len(head)] != head:
        ng.append("冒頭が「" + "」→「".join(head) + "」の順になっていない")
    marks = ["早速クイズです。", "① ", "答えは記事の最後にあります。", POINT, "■ ", TABLE, ANSWER] + ([AMAZON] if named else [])
    order = [body.find(x) for x in marks]
    rest = order[:5] + order[6:]   # 表は大事なポイントより後ろならどこでもよい
    if -1 in order:
        ng.append("部品が足りない: " + "、".join(m for m, i in zip(marks, order) if i < 0))
    elif rest != sorted(rest) or not order[3] < order[5] < order[6]:
        ng.append("部品の順番が違う（クイズ→大事なポイント→■の見出し→クイズの答え→Amazonの一文）")
    heads = [b[2:] for b in blocks if b.startswith("■ ")]
    if not 4 <= len(heads) <= 9:
        ng.append(f"■ の見出しが {len(heads)} 個（4〜9個にする）")
    if not any(re.search(r"[？?]", h) for h in heads):
        ng.append("質問の形の見出しが1つもない")
    if re.search(r"<[a-z/]|\*\*|^#|`", body, re.M):
        ng.append("HTML や Markdown の記号がある（note に文字だけで貼る）")
    for b in blocks:
        if re.match(r"[■【・①▼（※]", b):
            continue
        if len(cp.split_sentences(b)) > 1:
            ng.append(f"1文ごとに1行あいていない: {b[:30]}")
    size = len(re.sub(r"\s", "", body))
    if not LENGTH[0] <= size <= LENGTH[1]:
        ng.append(f"本文が {size} 字（{LENGTH[0]}〜{LENGTH[1]} 字にする）")

    # 文章（アメブロと同じ基準）
    plain = "\n".join(b for b in blocks if not re.match(r"[■【・①▼（※]", b))
    r_ng, r_warn = cp.rhythm(plain)
    ng += r_ng
    warn += r_warn
    whole = title + "\n" + body
    m = SHOP.search(whole)
    if m:
        ng.append(f"店のお知らせ・URL「{m.group()}」がある（載せない）")
    for w in cp.FORBIDDEN_WORDS + cp.AI_PHRASES:
        if w in whole.replace(AD, ""):
            ng.append(f"使わない言葉「{w}」がある")
    for name, rx in (("年代・年齢の表現", cp.AGE), ("価格", cp.PRICE), ("本人が使っていると伝える言い方", cp.OWNER_USE)):
        m = rx.search(whole)
        if m:
            ng.append(f"{name}「{m.group()}」がある")
    words = [w for w in meta.get("main_keyword", "").split()]
    if sum(w.lower() in title.lower() for w in words) < min(2, len(words)):
        ng.append("タイトルに main_keyword の言葉が足りない（2つ以上）")

    # 商品
    if date >= "2026-12-29" and meta.get("main_keyword") != a_meta.get("main_keyword"):
        ng.append(f"main_keyword がアメブロと違う（3つは同じ記事。「{a_meta.get('main_keyword')}」にする）")
    if set(named) != set(a_meta.get("affiliate_ids", [])) and date >= "2026-12-29":
        ng.append("商品がアメブロと同じでない（3つは同じ商品）")
    if set(named) != set(meta.get("affiliate_ids", [])):
        ng.append(f"meta.json の affiliate_ids が本文の商品名と一致しない（本文: {sorted(named)}）")
    if not set(named) <= set(a_meta.get("affiliate_ids", [])):
        ng.append("その日のアメブロの記事にない商品がある")
    if a_meta.get("affiliate_ids") and not named:
        ng.append("商品が入っていない（その日のアメブロと同じ商品を使う）")
    for p in products:
        if p["id"] in named and not re.search(r"^▼ " + re.escape(p["display_name"]) + r"\n（ここに.+のリンク）$", body, re.M):
            ng.append(f"「▼ {p['display_name']}」と次の行の（ここに〇〇のリンク）がない")
    ng += [f"商品名「{k}」が {n} 回（{cp.MAX_SAME_PRODUCT} 回まで）" for k, n in named.items() if n > cp.MAX_SAME_PRODUCT]

    # 同じ日のアメブロ・WordPress、これまでの note との重なり
    mine = [s for s in cp.split_sentences(plain) if len(s) >= 15]
    for label, f, mf in (("アメブロ", post / "article.html", post / "meta.json"),
                         ("WordPress", cp.ROOT / "wp" / date / "body.html", cp.ROOT / "wp" / date / "meta.json")):
        if not (f.exists() and mf.exists()):
            continue
        theirs = wp.sentences(f.read_text(encoding="utf-8"))
        same = [s for s in mine if any(cp.similarity(s, t) >= wp.SAME_SENTENCE for t in theirs)]
        if len(same) > wp.MAX_SAME:
            ng.append(f"同じ日の{label}とほぼ同じ文が {len(same)} 個（{wp.MAX_SAME} 個まで）: " + " / ".join(same[:5]))
        if cp.similarity(title, json.loads(mf.read_text(encoding="utf-8")).get("title", "")) >= cp.TITLE_SIMILARITY_LIMIT:
            ng.append(f"タイトルが同じ日の{label}と似すぎ")
    for f in sorted((cp.ROOT / "inote").glob("*/meta.json")):
        if f.parent.name < date:
            old = json.loads(f.read_text(encoding="utf-8")).get("title", "")
            if cp.similarity(title, old) >= cp.TITLE_SIMILARITY_LIMIT:
                ng.append(f"タイトルが {f.parent.name}「{old}」と似すぎ")
    return ng, warn


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        sys.exit("使い方: python3 scripts/check_inote.py YYYY-MM-DD")
    ng, warn = check(sys.argv[1])
    for x in warn:
        print("注意:", x)
    for x in ng:
        print("NG:", x)
    print(f"NG {len(ng)} 件" if ng else "OK")
    sys.exit(1 if ng else 0)
