#!/usr/bin/env python3
"""WordPress版の記事を組み立てて確かめる（rules/wordpress.md）。

使い方: python3 scripts/check_wp.py YYYY-MM-DD
wp/日付/body.html（アメブロと同じ部品で書いたもの）から wp/日付/article.html（WordPress に貼るHTML）を作り、
文章・リンク・商品と、同じ日のアメブロの記事・公開済みの記事との重なりを確かめる。
"""
import csv
import json
import re
import sys

import check_post as cp
import space_lines

AD = '<p style="font-size:13px;color:#777777;">※この記事にはアフィリエイト広告を含みます。</p>'
DESC = (80, 130)
SAME_SENTENCE = 0.7      # アメブロの文とこれ以上似ていたら「同じ文」
MAX_SAME = 3             # 同じ文はここまで
WP_LINK = re.compile(r'<a href="https://tomooono\.com/\?p=(\d+)"[^>]*>(.*?)</a>', re.S)
AI_FROM = "2026-12-28"    # この日の記事から AI検索向けの検査をする（rules/wordpress.md「AI検索で見つけてもらうために」）
IMAGE_FROM = "2026-12-28"  # この日の記事から途中のイラストを1枚入れる（rules/wordpress.md「記事の途中のイラスト」）
PAGES = {"5768", "5714"}  # 料金・予約のページ


def build(body, has_product):
    """見出しの飾りと空行は WordPress のテーマに任せる。本文は1文ごとに段落を分ける"""
    out = re.sub(r"<(h[23])\s[^>]*>", r"<\1>", body)
    out = re.sub(r"<p><br></p>\s*", "", out)
    out = space_lines.split_lines(out, "\n")
    if has_product:
        out = out.replace("<p>Amityの小野です。</p>", AD + "\n<p>Amityの小野です。</p>", 1)
    return out.strip() + "\n"


def sentences(html):
    text = re.sub(r"</(p|div|td|h\d)>|<br>", "\n", html.split("LINEにてご予約")[0])
    return [s for s in cp.split_sentences(re.sub(r"<[^>]+>", "", text)) if len(s) >= 15]


def check(date):
    ng, warn = [], []
    d, post = cp.ROOT / "wp" / date, cp.ROOT / "posts" / date
    for p in (d / "body.html", d / "meta.json", post / "article.html", post / "meta.json"):
        if not p.exists():
            return [f"{p.relative_to(cp.ROOT)} がない"], warn
    body = (d / "body.html").read_text(encoding="utf-8")
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    ameblo = (post / "article.html").read_text(encoding="utf-8")
    a_meta = json.loads((post / "meta.json").read_text(encoding="utf-8"))
    title = meta.get("title", "")
    for key in ("date", "title", "description", "main_keyword", "angle", "affiliate_ids"):
        if not meta.get(key) and key != "affiliate_ids":
            ng.append(f"meta.json に {key} がない")
    if meta.get("date") != date:
        ng.append("meta.json の date がフォルダ名と違う")
    if not DESC[0] <= len(meta.get("description", "")) <= DESC[1]:
        ng.append(f"description が {len(meta.get('description', ''))} 字（{DESC[0]}〜{DESC[1]} 字にする）")
    if not 20 <= len(title) <= 45:
        warn.append(f"タイトル {len(title)} 字（20〜45字が目安）")

    # 形
    c = cp.Collector()
    c.feed(body)
    c.close()
    ng += c.errors + ([f"閉じていないタグ: {c.stack}"] if c.stack else [])
    text = "".join(c.text)
    if not re.match(r"\s*<div[^>]*>\s*<p>Amityの小野です。</p>\s*" + cp.QUIZ_BOX + r"\s*<div[^>]*>\s*<p[^>]*>今回の記事の大事なポイント</p>", body, re.S):
        ng.append("冒頭が「Amityの小野です。」→ クイズ →「今回の記事の大事なポイント」の順になっていない")
    order = [body.find(x) for x in ("早速クイズです。", "今回の記事の大事なポイント", "<h2", ">お客様からの質問", ">まとめ", "クイズの答え</span>", "LINEにてご予約", ">Amity料金に関して", ">Instagramへ")]
    if -1 in order or order != sorted(order):
        ng.append("部品が足りないか順番が違う（クイズ→今回の記事の大事なポイント→h2→お客様からの質問→まとめ→クイズの答え→LINE→店舗→Instagram）")
    if c.tags.count("h2") != 1:
        ng.append("大見出し h2 は1つだけ")
    h2 = cp.plain((re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S) or ["", ""])[1])
    if h2 and cp.plain(title) == h2:
        ng.append("大見出し h2 がタイトルと同じ（WordPress はタイトルが上に出るので、答えや範囲が分かる別の言葉にする）")
    if date >= AI_FROM:
        words = [w.strip("？?") for w in meta.get("main_keyword", "").split()]
        for name, s, need in (("タイトル", title, 2), ("大見出し h2", h2, 1), ("description", meta.get("description", ""), 1)):
            if sum(w.lower() in s.lower() for w in words) < min(need, len(words)):
                ng.append(f"{name}に main_keyword の言葉が足りない（{need} つ以上: {' '.join(words)}）")
        asks = [h for h in re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S) if re.search(r"[？?]", h)]
        if not asks:
            ng.append("質問の形の見出し（〜は？）が1つもない（検索やAIに聞く言葉で1つ以上書く）")
    lead = re.search(r"今回の記事の大事なポイント</p>\s*<p[^>]*>(.*?)</p>", body, re.S)
    if lead and len(cp.plain(lead[1])) > cp.ANSWER_LEAD:
        ng.append(f"「今回の記事の大事なポイント」の結論が {len(cp.plain(lead[1]))} 字（{cp.ANSWER_LEAD} 字まで）")
    fit = len(re.findall(r"<td[^>]*>合う人</td>", body))
    if body.count("<table") - fit - 1 < cp.MIN_VISUALS:
        ng.append(f"本文の表・グラフが足りない（{cp.MIN_VISUALS} つ以上）")
    if "box-sizing:border-box" in body and "目安のイメージ" not in body:
        ng.append("グラフに「目安のイメージ」の注意書きがない")

    # 途中のイラスト（作れなかったときも記事は止めない）
    im = meta.get("image") or {}
    if im:
        after = im.get("after", "")
        if body.count(f">{after}</h3>") != 1 or after in (cp.QA_HEAD, ""):
            ng.append(f"image.after「{after}」が本文の小見出し h3 と同じ文字になっていない")
        if not 10 <= len(im.get("alt", "")) <= 60:
            ng.append("image.alt（絵の説明）は10〜60字")
        if not (d / "image.jpg").exists():
            ng.append("image.jpg がない（node scripts/make_wp_image.mjs で作る）")
        look = lambda x: json.dumps([x.get("type"), x.get("item"), [h.get("kind") for h in x.get("hairs", [])]])
        for old in sorted(x for x in (cp.ROOT / "wp").glob("*/meta.json") if x.parent.name < date)[-3:]:
            if look(json.loads(old.read_text(encoding="utf-8")).get("image") or {}) == look(im):
                warn.append(f"イラストが {old.parent.name} と同じ（別の絵にする）")
    elif date >= IMAGE_FROM:
        warn.append("途中のイラストがない（meta.json の image と image.jpg）")

    # 文章（アメブロと同じ基準）
    para = cp.Paragraphs()
    para.feed(body.split("LINEにてご予約")[0])
    for r_ng, r_warn in (cp.rhythm("\n".join(cp.split_sentences("".join(para.lines)))), cp.readability(body)):
        ng += r_ng
        warn += r_warn
    for w in cp.FORBIDDEN_WORDS + cp.AI_PHRASES:
        if w in text.replace(cp.QA_HEAD, "") or w in title:
            ng.append(f"使わない言葉「{w}」がある")
    for name, rx in (("年代・年齢の表現", cp.AGE), ("価格", cp.PRICE), ("本人が使っていると伝える言い方", cp.OWNER_USE)):
        m = rx.search(text + " " + title + " " + meta.get("description", ""))
        if m:
            ng.append(f"{name}「{m.group()}」がある")

    # 商品（名前だけ。その日のアメブロと同じ商品から選ぶ）
    products = cp.load_products()
    if date >= cp.PACE_FROM:
        ng += cp.pace(date, body)
    named = {p["id"]: text.count(p["display_name"]) for p in products if p["display_name"] in text}
    if set(named) != set(meta.get("affiliate_ids", [])):
        ng.append(f"meta.json の affiliate_ids が本文の商品名と一致しない（本文: {sorted(named)}）")
    if not set(named) <= set(a_meta.get("affiliate_ids", [])):
        ng.append("その日のアメブロの記事にない商品がある")
    if a_meta.get("affiliate_ids") and not named:
        ng.append("商品が入っていない（その日のアメブロと同じ商品を使う）")
    if fit < len(named):
        ng.append("「合う人・合わない人」部品が商品の数より少ない")
    ng += [f"商品名「{k}」が {n} 回（{cp.MAX_SAME_PRODUCT} 回まで）" for k, n in named.items() if n > cp.MAX_SAME_PRODUCT]

    # リンク
    with (cp.ROOT / "data/wp_published.csv").open(encoding="utf-8") as f:
        published = list(csv.DictReader(f))
    titles = {r["id"]: r["title"] for r in published}
    site = set(json.loads((cp.ROOT / "rules/profile.json").read_text(encoding="utf-8")).get("allowed_urls", []))
    related = [(i, t) for i, t in WP_LINK.findall(body) if i not in PAGES]
    for href in c.hrefs:
        m = re.fullmatch(r"https://tomooono\.com/\?p=(\d+)", href)
        if href not in site and not (m and m[1] in titles):
            ng.append(f"登録されていないリンク: {href}")
    for i, label in related:
        if i in titles and cp.plain(label) != cp.plain(titles[i]):
            ng.append(f"関連記事の文字がタイトルと違う: 正しくは {titles[i]}")
    if len(related) > cp.MAX_RELATED:
        ng.append(f"関連記事が {len(related)} 本（{cp.MAX_RELATED} 本まで）")

    # 重なり
    if cp.similarity(title, a_meta.get("title", "")) >= cp.TITLE_SIMILARITY_LIMIT:
        ng.append("タイトルが同じ日のアメブロと似すぎ（中身は同じでよい。タイトルの言葉を変える）")
    theirs = sentences(ameblo)
    same = [s for s in sentences(body) if any(cp.similarity(s, t) >= SAME_SENTENCE for t in theirs)]
    if len(same) > MAX_SAME:
        ng.append(f"同じ日のアメブロとほぼ同じ文が {len(same)} 個（{MAX_SAME} 個まで）: " + " / ".join(same[:5]))
    heads = lambda h: {cp.plain(x) for x in re.findall(r"<h3[^>]*>(.*?)</h3>", h, re.S)} - {cp.QA_HEAD}
    if heads(body) & heads(ameblo):
        ng.append(f"アメブロと同じ見出しがある: {heads(body) & heads(ameblo)}")
    quiz = lambda h: (re.search(r"早速クイズです。</span></div><p[^>]*>(.*?)</p>", h, re.S) or [0, ""])[1]
    if date >= "2026-12-29" and meta.get("main_keyword") != a_meta.get("main_keyword"):
        ng.append(f"main_keyword がアメブロと違う（3つは同じ記事。「{a_meta.get('main_keyword')}」にする）")
    if quiz(body) == quiz(ameblo):
        ng.append("クイズの文がアメブロとまったく同じ（問いと正解は同じでよい。言い方を変える）")
    for r in published:
        if r["date"] < date and cp.similarity(r["title"], title) >= cp.TITLE_SIMILARITY_LIMIT:
            ng.append(f"タイトルが WordPress の公開済み {r['date']}「{r['title']}」と似すぎ")
    (d / "article.html").write_text(build(body, bool(named)), encoding="utf-8")
    return ng, warn


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        sys.exit("使い方: python3 scripts/check_wp.py YYYY-MM-DD")
    ng, warn = check(sys.argv[1])
    for x in warn:
        print("注意:", x)
    for x in ng:
        print("NG:", x)
    print(f"NG {len(ng)} 件" if ng else "OK")
    sys.exit(1 if ng else 0)
