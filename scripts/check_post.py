#!/usr/bin/env python3
"""アメブロ記事の自動チェック。

使い方: python3 scripts/check_post.py YYYY-MM-DD
NG が1つでもあれば終了コード1。NG のまま保存しない。
"""
import csv
import json
import re
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

import space_lines

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_WORDS = ["僕は", "思います", "候補", "先日お客様", "お客様から", "実際に使って"]
# AIっぽい励まし・きれいすぎるまとめ（rules/writing_rules.md「AIっぽい言い回しを使わない」）
AI_PHRASES = ["あなたのせいではありません", "あなたのせいじゃない", "あなたは悪くない", "自分に合ったケア", "今日から変えられ",
              "一緒に考えていきましょう", "いっしょに考えていきましょう", "自分らしく", "きっと変わります"]
# アメブロの HTML 編集で使えるタグだけ
ALLOWED_TAGS = {
    "div", "p", "span", "strong", "b", "em", "br", "hr", "h2", "h3", "h4",
    "table", "thead", "tbody", "tr", "th", "td", "a", "ul", "ol", "li", "img",
}
VOID_TAGS = {"br", "hr", "img"}
ALLOWED_ATTRS = {"style", "href", "target", "rel", "src", "alt", "width", "height", "colspan", "rowspan"}
FORBIDDEN_CSS = ["position", "@media", "javascript:", "expression(", "url(", "display:flex", "display: flex", "grid"]
# 広告表示・購入誘導は自動生成HTMLに入れない（本人が投稿時にアメブロで設定する）
AD_LABEL = re.compile(r"((?<![A-Za-z])PR(?![A-Za-z])|広告|アフィリエイト)")
CTA_WORDS = ["で見る", "商品ページ", "詳細を見る", "詳しく見る", "購入はこちら", "こちらから購入", "購入する", "チェックする▶", "▶"]
PRICE = re.compile(r"[0-9０-９,，]+\s*円")
MAX_CHARS = 7000   # 文字数の下限は決めない（2026-11-03。字数より読みやすさと内容を優先）
MAX_SAME_PRODUCT = 3        # 同じ商品名は記事内で3回まで（2026-11-26 改訂。rules/article_types.md「5.」）
MIN_PRODUCTS, MAX_PRODUCTS = 1, 2  # 1記事1商品以上、多くて2商品（rules/writing_rules.md「商品の紹介」）
# 年代は書かない（rules/writing_rules.md「年代を書かない」）
AGE = re.compile(r"[0-9０-９]+\s*代|年齢を重ね|年齢とともに|加齢|アラサー|アラフォー|アラフィフ")
TITLE_SIMILARITY_LIMIT = 0.5
QA_HEAD = "お客様からの質問"      # 2026-12-27 の記事から。それより前は「よくある質問」
QA_HEAD_FROM = "2026-12-27"
AI_FROM = "2026-12-28"             # この日の記事から AI検索向けの検査をする（rules/ai_affiliate.md「7.」）
PRODUCT_CHECK_FROM = "2026-12-28"  # この日の記事から商品の情報を調べた記録が必要（2026-12-26 本人の指示）
SPACE_FROM = "2026-12-27"         # この日の記事から1文ごとに1行あける（2026-12-26 本人の指示）
# 記事の型と主な解決策（rules/article_types.md）
ARTICLE_TYPES = ["悩み解決", "選び方・比較", "商品の使い方", "美容師のNG集", "季節・行事", "美容室の使い方", "素朴な疑問",
                 "ウソ・ホント", "髪の雑学", "場面別", "タイプ診断", "お楽しみ"]  # 2行目は曜日の企画（rules/daily_plan.md）
PLAN_FROM = "2026-12-29"  # この日の記事から曜日の企画・話題・話の流れを確かめる（2026-12-28 本人の指示）
STYLE_FROM = "2026-12-31"  # この日の記事から話し方・導入・まとめの日替わりを確かめる（2026-12-30 本人の指示。rules/daily_plan.md「2-2.」）
QA_COUNT = (2, 4)
PACE_FROM = "2027-01-02"   # この日の記事からテンポの日を確かめる（2027-01-01 本人の指示。rules/daily_plan.md「2-3.」）
# 1つの見出しの下へ書く文の数（ふつうの見出し, 商品を出す見出し）と、記事の長さ（LINE より前の字数）。長すぎず短すぎず
MAX_FAST, MAX_SLOW = (6, 8), (8, 10)
MID_LENGTH = (1600, 2300)
MOIST = re.compile(r"保湿|乾燥|うるおい")
MAX_MOIST = 12
CLOSING = "是非参考にしてみてください！"
FIXED_LINES = ("Amityの小野です。", "早速クイズです。", "※", "答えは記事の最後に", CLOSING)
BUY_TYPES = {"選び方・比較", "商品の使い方", "季節・行事"}  # 季節・行事は季節のおすすめアイテム記事
MAIN_FIXES = ["知る楽しみ", "乾かし方", "カット", "アイテム選び", "アイテムの使い方", "洗い方", "スタイリング", "毎日の習慣",
              "美容室での相談", "季節の対策"]
MAX_PROBLEM_TYPE_IN_7 = 3
H3_FIXED = ("よくある質問", QA_HEAD, "まとめ")
# 話し言葉のリズム（rules/writing_rules.md「文体の基準」）
DESU_MASU = re.compile(r"(です|ます|ません|ました|でしょう)。$")
MAX_DESU_RATIO = 0.7
MAX_DESU_RUN = 7
MAX_SAME_ENDING_RUN = 4      # 同じ語尾が続く上限（この数で NG）
MAX_EXCLAIM_RUN = 3          # 「！」で終わる文が続く上限（この数で NG）
MAX_EXCLAIM_RATIO = 0.2      # 「！」で終わる文の割合の上限
MAX_HABIT = 6                # 口ぐせ1つあたりの上限
HABITS = ["なんです", "ですよね", "ですよ", "んですよ"]
SAME_LENGTH_RUN, SAME_LENGTH_DIFF = 5, 4
# 読みやすさ（rules/writing_rules.md「文体の基準」）
MAX_COMMAS_IN_SENTENCE = 3   # この数で NG
MAX_SENTENCE_LEN = 50        # これを超えると NG
MAX_COMMA_AVG = 0.35         # 1文あたりの読点の平均（2026-10-30 に 0.5 から下げた。目安は 0.3 以下）
WARN_COMMA_AVG = 0.3
WARN_TWO_COMMAS, WARN_LONG_LEN, WARN_LONG_COUNT = 1, 40, 4
MAX_SENTENCES_IN_PARAGRAPH = 2
SHORT_LINE = 15              # 体言止めを3行並べる段落は、各文がこの字数以下なら可
HARD_WORDS = ["重要", "適切", "推奨", "となります", "において", "該当", "する必要があります", "することができます",
              "を行う", "を行い", "実施", "傾向があります", "可能です",
              "印象", "調整", "量感", "輪郭", "維持", "状態",
              "キューティクル", "置きどころ", "水分が出入り", "静電気"]
BLOCK_TAGS = {"p", "div", "h2", "h3", "h4", "table", "tr", "td", "th", "li", "ul", "ol"}
# 長いものから順に判定する
ENDINGS = ["なんです", "んですよね", "んですよ", "んです", "ですよね", "ですよ", "ですね", "ますよね", "ますよ", "ますね",
           "ましょう", "でしょう", "ません", "ました", "です", "ます", "ください"]


# 分かりやすさ・アフィリエイト・AI検索の基準（rules/ai_affiliate.md）。この日付からの記事に使う
NEW_FORMAT_FROM = "2026-12-26"
# クイズの枠（冒頭のあいさつのすぐ下。選択肢3つ）
QUIZ_BOX = r"<div[^>]*><div[^>]*><span[^>]*>早速クイズです。</span></div><p[^>]*>(?:(?!</p>).)*</p>(?:<div[^>]*>(?:(?!</div>).)*</div>){3}<p[^>]*>答えは記事の最後にあります</p></div>"
ANSWER_CHARS = (40, 130)     # 結論1文＋小さな表
ANSWER_LEAD = 45             # 結論の1文の上限
MIN_VISUALS = 2              # 本文の表・グラフ（今回の記事の大事なポイント・合う人の表は数えない）
MAX_RELATED = 3
# 「美容師の私も使っている」などは書かない（2026-12-26 本人の指示）
OWNER_USE = re.compile(r"美容師の私|私[はも](?:[^。]{0,12})使って|愛用|と感じています")
PRODUCT_BY = 0.6             # 買う前の人向けの型で、最初の商品名を出す位置（本文の割合）
OWN_ENTRY = re.compile(r'<a href="https://ameblo\.jp/amityhair/entry-(\d+)\.html"[^>]*>(.*?)</a>', re.S)


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.errors, self.stack, self.hrefs, self.srcs, self.text = [], [], [], [], []
        self.tags = []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            self.errors.append(f"使えないタグ <{tag}>")
        for name, value in attrs:
            if name not in ALLOWED_ATTRS:
                self.errors.append(f"使えない属性 {name}= （<{tag}>）")
            if name == "style":
                low = (value or "").lower()
                for bad in FORBIDDEN_CSS:
                    if bad in low:
                        self.errors.append(f"使えないCSS「{bad}」（<{tag}>）")
            if name == "href":
                self.hrefs.append(value or "")
            if name == "src":
                self.srcs.append(value or "")
        self.tags.append(tag)
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"タグの閉じ忘れ・順番違い </{tag}>（開いているタグ: {self.stack[-3:]}）")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
            return
        self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


def bigrams(s):
    s = re.sub(r"[\s【】「」『』！？!?、。・｜|]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def similarity(a, b):
    x, y = bigrams(a), bigrams(b)
    return len(x & y) / len(x | y) if x and y else 0.0


def ending(sentence):
    """文末の形（「なんです」「ですよね」など）。決まった形でなければ最後の2字"""
    body = sentence.rstrip("。！？!?")
    for e in ENDINGS:
        if body.endswith(e):
            return e
    return body[-2:]


def longest_run(items, same):
    run = best = 0
    prev = None
    for x in items:
        run = run + 1 if prev is not None and same(prev, x) else 1
        best, prev = max(best, run), x
    return best


def rhythm(text):
    """単調さと不自然な繰り返しを調べる。記号の最低回数は決めない"""
    ng, warn = [], []
    parts = re.split(r"(?<=[。！？!?])", text)
    sentences = [x.strip() for x in parts if len(x.strip()) >= 4 and x.strip()[-1] in "。！？!?"]
    if not sentences:
        return ng, warn
    total = len(sentences)

    # です・ます止めばかりの説明書のような文章
    desu = [bool(DESU_MASU.search(x)) for x in sentences]
    ratio = sum(desu) / total
    # 注意として表示するだけ。数を合わせるために文を不自然に切らない（rules/writing_rules.md「文体の基準」）
    if ratio >= MAX_DESU_RATIO:
        warn.append(f"「です・ます」で終わる文が {ratio:.0%}（説明調が続いていないか読み直す）")
    run = longest_run(desu, lambda a, b: a and b) if any(desu) else 0
    if run >= MAX_DESU_RUN:
        warn.append(f"「です・ます」で終わる文が {run} 文続く箇所がある（説明調が続いていないか読み直す）")

    # 同じ語尾の連続（「〜なんです。〜なんです。〜なんです。」など）
    ends = [ending(x) for x in sentences]
    run = longest_run(ends, lambda a, b: a == b)
    if run >= MAX_SAME_ENDING_RUN:
        word = next(e for i, e in enumerate(ends) if longest_run(ends[i:i + run], lambda a, b: a == b) == run)
        ng.append(f"同じ語尾「{word}」が {run} 文続く箇所がある（{MAX_SAME_ENDING_RUN - 1} 文まで）")

    # 「！」の多用
    excl = [x[-1] in "！!" for x in sentences]
    run = longest_run(excl, lambda a, b: a and b) if any(excl) else 0
    if run >= MAX_EXCLAIM_RUN:
        ng.append(f"「！」で終わる文が {run} 文続く箇所がある（{MAX_EXCLAIM_RUN - 1} 文まで。「！」は必要なところだけ）")
    if sum(excl) / total > MAX_EXCLAIM_RATIO:
        ng.append(f"「！」で終わる文が {sum(excl) / total:.0%}（2割まで。「！」は必要なところだけ）")

    # 口ぐせの使いすぎ
    for habit in HABITS:
        count = sum(ending(x) == habit for x in sentences)
        if count > MAX_HABIT:
            ng.append(f"語尾「〜{habit}」が {count} 回（{MAX_HABIT} 回まで。言い回しを変える）")

    # 長さがそろった文の連続
    lengths = [len(x) for x in sentences]
    for i in range(total - SAME_LENGTH_RUN + 1):
        window = lengths[i:i + SAME_LENGTH_RUN]
        if max(window) - min(window) <= SAME_LENGTH_DIFF:
            warn.append(f"長さがほぼ同じ文が {SAME_LENGTH_RUN} 文続く（「{sentences[i][:12]}…」から）")
            break
    return ng, warn


class Paragraphs(HTMLParser):
    """包みの div の直下の並び（段落・空行・枠や見出し）と、改行で区切ったテキストを集める"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.items = []          # ("p", テキスト) / ("blank", "") / ("block", タグ名)
        self.current = None
        self.lines = []

    def handle_starttag(self, tag, attrs):
        if tag in BLOCK_TAGS or tag == "br":
            self.lines.append("\n")
        if tag == "br":
            return
        if tag in ("img", "hr"):
            return
        if self.depth == 1:
            if tag == "p":
                self.current = []
            else:
                self.items.append(("block", tag))
        self.depth += 1

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS:
            self.lines.append("\n")
        if tag in ("br", "img", "hr"):
            return
        self.depth -= 1
        if self.depth == 1 and tag == "p" and self.current is not None:
            body = "".join(self.current).strip()
            self.items.append(("p", body) if body else ("blank", ""))
            self.current = None

    def handle_data(self, data):
        self.lines.append(data)
        if self.current is not None:
            self.current.append(data)


def split_sentences(text):
    out = []
    for line in text.split("\n"):
        for x in re.split(r"(?<=[。！？!?])", line):
            x = x.strip()
            if len(x) >= 4 and x[-1] in "。！？!?":
                out.append(x)
    return out


def readability(html):
    """読点・文の長さ・段落と空行・硬い言葉を調べる（末尾の LINE・店舗は除く）"""
    ng, warn = [], []
    body = html.split("LINEにてご予約")[0]
    parser = Paragraphs()
    parser.feed(body)
    sentences = split_sentences("".join(parser.lines))
    if not sentences:
        return ng, warn

    commas = [x.count("、") for x in sentences]
    for x, c in zip(sentences, commas):
        if c >= MAX_COMMAS_IN_SENTENCE:
            ng.append(f"読点が {c} 個の文（「。」で分ける）: {x}")
        if len(x) > MAX_SENTENCE_LEN:
            ng.append(f"{len(x)} 字の長い文（分ける）: {x}")
    avg = sum(commas) / len(sentences)
    if avg > MAX_COMMA_AVG:
        ng.append(f"読点が1文あたり平均 {avg:.2f} 個（{MAX_COMMA_AVG} 個以下にする。「、」が無くても伝わる文に書き直す。ぶつ切りにはしない）")
    elif avg > WARN_COMMA_AVG:
        warn.append(f"読点が1文あたり平均 {avg:.2f} 個（目安は {WARN_COMMA_AVG} 個以下）")
    two = [x for x, c in zip(sentences, commas) if c == 2]
    if len(two) > WARN_TWO_COMMAS:
        warn.append(f"読点2個の文が {len(two)} 個（分けられないか見直す）: " + " / ".join(two[:3]))
    long = [x for x in sentences if len(x) > WARN_LONG_LEN]
    if len(long) > WARN_LONG_COUNT:
        warn.append(f"{WARN_LONG_LEN} 字を超える文が {len(long)} 個: " + " / ".join(long[:3]))
    hard = [w for w in HARD_WORDS if w in body]
    if hard:
        warn.append("硬い言葉: " + "、".join(hard) + "（日常の言葉に言いかえる。rules/writing_rules.md「やさしい言葉にする」）")

    # 段落と空行
    prev = None
    for kind, text in parser.items:
        if kind == "p":
            ss = split_sentences(text)
            if len(ss) > MAX_SENTENCES_IN_PARAGRAPH and not all(len(x) <= SHORT_LINE for x in ss):
                ng.append(f"{len(ss)} 文の段落（1〜2文にする）: {text[:30]}…")
            if prev == "p":
                ng.append(f"段落の間に空行 <p><br></p> がない: {text[:30]}…")
        if kind == "blank" and prev == "blank":
            ng.append("空行 <p><br></p> が2つ以上続いている")
        prev = kind
    return ng, warn


def load_products():
    return json.loads((ROOT / "data/affiliate_links.json").read_text(encoding="utf-8")).get("links", [])


def load_history(date):
    """比べる過去記事。この日の自分の行（status=created）だけ除く"""
    path = ROOT / "data/theme_history.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [row for row in csv.DictReader(f)
                if not (row.get("date") == date and row.get("status") == "created")]


def recent_posts(date, n):
    """date より前の記事（posts/*/meta.json と h3）を新しい順に n 本"""
    rows = []
    for d in sorted((ROOT / "posts").iterdir(), reverse=True):
        if d.name >= date or not (d / "meta.json").exists():
            continue
        meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
        html = (d / "article.html").read_text(encoding="utf-8") if (d / "article.html").exists() else ""
        rows.append((d.name, meta, h3_texts(html)))
        if len(rows) >= n:
            break
    return rows


def h3_texts(html):
    heads = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<h3[^>]*>(.*?)</h3>", html, re.S)]
    return [h for h in heads if not h.startswith(H3_FIXED)]


def h3_shape(heads):
    """見出しの数と、問い（？で終わる）か答えかの並び。例: 問答問答答"""
    return "".join("問" if h.endswith(("？", "?")) else "答" for h in heads)


def daily_plan(date, meta):
    """曜日の企画どおりか、話題と話の流れが最近の記事と重ならないか（rules/daily_plan.md）"""
    import pick_plan as pp
    ng = []
    plan, a_type = pp.plan_of(date)
    if meta.get("plan") != plan or meta.get("article_type") != a_type:
        ng.append(f"今日の企画は「{plan}」（meta.json の plan を「{plan}」、article_type を「{a_type}」にする）")
    row = next((r for r in pp.load_plans() if r["main_keyword"] == meta.get("main_keyword")), None)
    if not row or row["plan"] != plan:
        ng.append("main_keyword が data/plan_pool.md の今日の企画にない（python3 scripts/pick_plan.py から選ぶ）")
    else:
        if meta.get("topic") != row["topic"]:
            ng.append(f"meta.json の topic を「{row['topic']}」にする")
        if not set(meta.get("affiliate_ids", [])) <= set(row["products"]):
            ng.append(f"テーマの候補にない商品がある（候補: {'、'.join(row['products'])}）")
    for d, t in pp.recent(date, "topic", pp.TOPIC_GAP):
        if t and row and t == row["topic"]:
            ng.append(f"話題「{t}」は {d} に書いたばかり（直近{pp.TOPIC_GAP}本で同じ話題を使わない）")
    flow = meta.get("flow")
    if plan in ("ウソ？ホント？", "髪のふしぎ") and not any(str(c.get("url", "")).startswith("http") and c.get("claim") for c in meta.get("fact_check") or []):
        ng.append("meta.json の fact_check がない（調べて確かめたことと見たページを1つ以上。rules/daily_plan.md「4.」）")
    if flow not in pp.FLOWS:
        ng.append(f"meta.json の flow が「{flow}」（{'・'.join(pp.FLOWS)} のどれか）")
    for d, f in pp.recent(date, "flow", pp.FLOW_GAP):
        if f and f == flow:
            ng.append(f"話の流れ「{f}」は {d} に使ったばかり（直近{pp.FLOW_GAP}本で同じ流れにしない）")
    return ng


def body_parts(html):
    """日替わりにする所を本文から数える：質問の数・まとめのリスト・決まった締め・心の声の枠・「ただし」の枠・文"""
    body = html.split("LINEにてご予約")[0]
    matome = re.split(r">まとめ", body)[-1].split("クイズの答え")[0] if ">まとめ" in body else ""
    lines = Paragraphs()
    lines.feed(body)
    return {"qa": len(re.findall(r">Q\. ?", body)),
            "list": len(re.findall(r">\s*・|<li", matome)) >= 2,
            "決まった締め「是非参考に〜」": CLOSING in body,
            "黄色の枠（心の声）": "background:#fff8e9" in body,
            "赤い枠の「ただし〜」": bool(re.search(r"background:#fff2f2[^>]*text-align:center[^>]*>\s*ただし", body)),
            "lines": {x for x in split_sentences("".join(lines.lines)) if len(x) >= 12 and not x.startswith(FIXED_LINES)}}


def pace(date, html):
    """1つの見出しの下の文（枠・表の中は数えない）と、記事全体の長さ"""
    import pick_plan as pp
    ng, limits = [], MAX_FAST if pp.plan_of(date)[0] in pp.FAST_PLANS else MAX_SLOW
    product_names = [p["display_name"] for p in load_products()]
    size = len(plain(html.split("LINEにてご予約")[0]))
    if not MID_LENGTH[0] <= size <= MID_LENGTH[1]:
        ng.append(f"記事が {size} 字（{MID_LENGTH[0]}〜{MID_LENGTH[1]} 字。長いときは同じ話をけずり、短いときは具体的な場面や見分け方を足す）")
    for part in re.split(r"(?=<h3)", html.split("LINEにてご予約")[0])[1:]:
        head = plain(re.search(r"<h3[^>]*>(.*?)</h3>", part, re.S)[1])
        if head.startswith(H3_FIXED):
            continue
        p = Paragraphs()
        p.feed("<div>" + part)
        n = sum(len(split_sentences(t)) for k, t in p.items if k == "p")
        limit = limits[any(x in part for x in product_names)]
        if n > limit:
            ng.append(f"「{head[:20]}」の下が {n} 文（{limit} 文まで。けずるか、見出しを分けて次へ進む）")
    return ng


def daily_style(date, meta, html):
    """話し方・導入・まとめが最近の記事と同じ形にならないか（rules/daily_plan.md「2-2.」）"""
    import pick_plan as pp
    ng = []
    for key, (names, gap) in pp.STYLES.items():
        v = meta.get(key)
        if v not in names:
            ng.append(f"meta.json の {key} が「{v}」（{'・'.join(names)} のどれか）")
        for d, old in pp.recent(date, key, gap):
            if v == old:
                ng.append(f"{key}「{v}」は {d} に使ったばかり（直近{gap}本で同じにしない）")
    now = body_parts(html)
    if not QA_COUNT[0] <= now["qa"] <= QA_COUNT[1]:
        ng.append(f"お客様からの質問が {now['qa']} 個（{QA_COUNT[0]}〜{QA_COUNT[1]} 個）")
    if now["list"] != (meta.get("ending") == "やること3つ"):
        ng.append("まとめの形が ending と合わない（点のリストは「やること3つ」の日だけ）")
    past = [(d, body_parts((ROOT / "posts" / d / "article.html").read_text(encoding="utf-8"))) for d, _, _ in recent_posts(date, 7)]
    if past:
        d, old = past[0]
        if now["qa"] == old["qa"]:
            ng.append(f"お客様からの質問の数（{now['qa']} 個）が前の記事（{d}）と同じ。足すための質問は作らず、2〜4個の中で変える")
        ng += [f"{k}が前の記事（{d}）にもある（2日続けて使わない）" for k in now if isinstance(now[k], bool) and k != "list" and now[k] and old[k]]
    for d, old in past:
        ng += [f"{d} の記事とまったく同じ文がある（言い方を変える）: {x}" for x in sorted(now["lines"] & old["lines"])]
    return ng


def variety(date, meta, html):
    """型・解決策・見出し・タイトルの形が直近の記事と同じにならないか（rules/article_types.md）"""
    ng, warn = [], []
    recent = recent_posts(date, 7)
    a_type, fix = meta.get("article_type"), meta.get("main_fix")
    if a_type not in ARTICLE_TYPES:
        ng.append(f"meta.json の article_type が「{a_type}」（{'・'.join(ARTICLE_TYPES)} のどれか）")
    if fix not in MAIN_FIXES:
        ng.append(f"meta.json の main_fix が「{fix}」（{'・'.join(MAIN_FIXES)} のどれか）")
    if a_type and recent and recent[0][1].get("article_type") == a_type:
        ng.append(f"article_type「{a_type}」が前の記事（{recent[0][0]}）と同じ（前の日と同じ型にしない）")
    # article_type を書くようになった 2026-11-28 以降の記事だけ数える
    types = [m["article_type"] for _, m, _ in recent[:6] if m.get("article_type")] + [a_type]
    if types.count("悩み解決") > MAX_PROBLEM_TYPE_IN_7:
        ng.append(f"直近7本で「悩み解決」が {types.count('悩み解決')} 本（{MAX_PROBLEM_TYPE_IN_7} 本まで）")
    if len(types) >= 7 and not BUY_TYPES & set(types):
        ng.append("直近7本に「選び方・比較」「商品の使い方」「季節・行事」が1本もない（2〜3本にする）")
    fixes = [m.get("main_fix") for _, m, _ in recent[:2]]
    if fix and fix in fixes:
        warn.append(f"main_fix「{fix}」が直近2本と同じ（主な解決策を変える）")
    heads = h3_texts(html)
    shape = h3_shape(heads)
    for d, _, past in recent[:3]:
        if shape == h3_shape(past):
            ng.append(f"見出しの数と形（問い／答えの並び {shape}）が {d} の記事と同じ。組み立てを変える")
    ends = [h[-1] for h in heads if h]
    if ends and ends.count("？") > len(ends) * 0.6:
        warn.append(f"見出し {len(ends)} 個のうち {ends.count('？')} 個が「？」（答えが分かる見出しを混ぜる）")
    if date >= PLAN_FROM:
        ng += daily_plan(date, meta)
    if date >= STYLE_FROM:
        ng += daily_style(date, meta, html)
    if date >= PACE_FROM:
        import pick_plan as pp
        if pp.plan_of(date)[0] in pp.FAST_PLANS:
            if meta.get("tone") in pp.SLOW_TONES:
                ng.append(f"さくさくの日に tone「{meta['tone']}」は使わない")
        ng += pace(date, html)
        s = pp.scheduled(date)
        if s and s["main_keyword"] != meta.get("main_keyword"):
            warn.append(f"本人と決めた予定「{s['main_keyword']}」と違うテーマ（書けない理由を報告に書く）")
        n = len(MOIST.findall(plain(html.split("LINEにてご予約")[0])))
        if n > MAX_MOIST:
            warn.append(f"「保湿・乾燥・うるおい」が合わせて {n} 回（しつこくなる。{MAX_MOIST} 回くらいまでに減らす）")
    title = meta.get("title", "")
    if "なぜ？" in title and sum("なぜ？" in m.get("title", "") for _, m, _ in recent[:3]) >= 2:
        ng.append("タイトルの「なぜ？」が直近3本で2本以上ある（タイトルの形を変える）")
    return ng, warn


def load_published():
    path = ROOT / "data/published_posts.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def plain(html):
    return re.sub(r"\s", "", unescape(re.sub(r"<[^>]+>", "", html)))


def new_format(date, meta, html, products):
    """今回の記事の大事なポイント・合う人／合わない人・関連記事・公開済みとの重なり（rules/ai_affiliate.md）"""
    ng, warn = [], []
    body = plain(html.split("LINEにてご予約")[0])
    m = re.match(r"\s*<div[^>]*>\s*<p>Amityの小野です。</p>\s*" + QUIZ_BOX + r"\s*<div[^>]*>\s*<p[^>]*>今回の記事の大事なポイント</p>(.*?)</div>", html, re.S)
    if "ポジティブな雰囲気" in body or 'alt="オノ"' in html:
        ng.append("廃止した自己紹介・提案スタイルの枠が入っている（冒頭は1行だけ）")
    if not m:
        ng.append("記事の冒頭が「Amityの小野です。」の1行 → クイズ →「今回の記事の大事なポイント」の順になっていない（部品をそのまま使う）")
    else:
        n = len(plain(m[1]))
        if not ANSWER_CHARS[0] <= n <= ANSWER_CHARS[1]:
            ng.append(f"「今回の記事の大事なポイント」が {n} 字（{ANSWER_CHARS[0]}〜{ANSWER_CHARS[1]} 字にする）")
        lead = re.search(r"<p[^>]*>(.*?)</p>", m[1], re.S)
        if lead and len(plain(lead[1])) > ANSWER_LEAD:
            ng.append(f"「今回の記事の大事なポイント」の結論が {len(plain(lead[1]))} 字（{ANSWER_LEAD} 字までの1文にする）")
        body = body.replace(plain(m[0]), "", 1)
    if date >= AI_FROM:
        words = [w.strip("？?").lower() for w in meta.get("main_keyword", "").split()]
        has = lambda s: sum(w in s.lower() for w in words)
        quiz = re.search(r"早速クイズです。</span></div><p[^>]*>(.*?)</p>", html, re.S)
        lead = re.search(r"<p[^>]*>(.*?)</p>", m[1], re.S) if m else None
        for name, s, need in (("タイトル", meta.get("title", ""), 2), ("クイズの問い", plain(quiz[1]) if quiz else "", 1),
                              ("「今回の記事の大事なポイント」の結論", plain(lead[1]) if lead else "", 1)):
            if has(s) < min(need, len(words)):
                ng.append(f"{name}に main_keyword の言葉が足りない（{need} つ以上: {' '.join(words)}）")
        if not re.search(r"<h3[^>]*>[^<]*[？?][^<]*</h3>", html):
            ng.append("質問の形の見出し（〜は？）が1つもない（検索やAIに聞く言葉で1つ以上書く）")
    q, a, matome = html.find("早速クイズです。"), html.find("クイズの答え</span>"), html.find(">まとめ")
    if q >= 0 and not (0 < matome < a < html.find("LINEにてご予約")):
        ng.append("「クイズの答え」が記事の最後（まとめのあと・LINE の前）にない")
    if q >= 0 and a >= 0 and not re.search(r"正解は\s*[①②③]", html[a:a + 400]):
        ng.append("「クイズの答え」に「正解は ①〜③」がない")
    if not re.search(r"</h2>\s*<p><br></p>", html):
        ng.append("大見出し h2 のすぐ下に、アイキャッチ画像を入れる空行 <p><br></p> がない")
    if not (meta.get("eyecatch") or {}).get("main"):
        ng.append("meta.json に eyecatch がない（scripts/make_eyecatch.mjs の説明どおりに書く）")
    elif not (ROOT / "posts" / date / "eyecatch.jpg").exists():
        ng.append("eyecatch.jpg がない（node scripts/make_eyecatch.mjs で作る）")
    visuals = html.count("<table") - len(re.findall(r"<td[^>]*>合う人</td>", html)) - (m[1].count("<table") if m else 0)
    if visuals < MIN_VISUALS:
        ng.append(f"本文の表・グラフが {visuals} つ（{MIN_VISUALS} つ以上にする）")
    if "box-sizing:border-box" in html and "目安のイメージ" not in html:
        ng.append("グラフに「目安のイメージ」の注意書きがない")
    names = [plain(p["display_name"]) for p in products if p["id"] in meta.get("affiliate_ids", [])]
    fit = len(re.findall(r"<td[^>]*>合う人</td>", html))
    unfit = len(re.findall(r"<td[^>]*>ほかのものが合う人</td>", html))
    if min(fit, unfit) < len(names):
        ng.append(f"「合う人・合わない人」部品が商品の数（{len(names)}）より少ない")
    places = [body.find(x) for x in names if x in body]
    if meta.get("article_type") in {"選び方・比較", "商品の使い方"} and places and min(places) > len(body) * PRODUCT_BY:
        warn.append(f"最初の商品名が本文の {min(places) / len(body):.0%} の位置（{PRODUCT_BY:.0%} までに出す）")

    m = OWNER_USE.search(body)
    if m:
        ng.append(f"本人が使っていると伝える言い方「{m.group()}」がある（自然な流れですすめる。rules/ai_affiliate.md「3.」）")
    for p in products:
        if p["id"] in meta.get("affiliate_ids", []) and int(date[5:7]) in p.get("off_months", []):
            ng.append(f"商品「{p['id']}」は {int(date[5:7])} 月は時期が合わない（off_months）")

    published = load_published()
    titles = {r["entry_id"]: r["title"] for r in published}
    related = OWN_ENTRY.findall(html)
    if not related:
        warn.append("「あわせて読みたい」がない（関係のある公開済みの記事があれば1〜3本つなぐ）")
    if len(related) > MAX_RELATED:
        ng.append(f"関連記事が {len(related)} 本（{MAX_RELATED} 本まで）")
    for eid, label in related:
        if eid in titles and plain(label) != plain(titles[eid]):
            ng.append(f"関連記事の文字がタイトルと違う: {plain(label)} ／ 正しくは {titles[eid]}")

    words = [w.strip("？?").lower() for w in meta.get("main_keyword", "").split()]
    for r in published:
        if r["date"] >= date:   # 自分の記事が公開されたあとに確かめ直すとき
            continue
        if similarity(r["title"], meta.get("title", "")) >= TITLE_SIMILARITY_LIMIT:
            ng.append(f"タイトルが公開済みの {r['date']}「{r['title']}」と似すぎ")
        elif words and all(w in r["title"].lower() for w in words):
            warn.append(f"公開済みの {r['date']}「{r['title']}」とキーワードが同じ（別の問いに変える）")
    return ng, warn


def check(date):
    ng, warn = [], []
    post = ROOT / "posts" / date
    html_path, meta_path = post / "article.html", post / "meta.json"
    if not html_path.exists() or not meta_path.exists():
        return [f"{post} に article.html と meta.json の両方が必要"], warn

    html = html_path.read_text(encoding="utf-8")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for key in ["date", "title", "theme", "main_keyword", "category", "affiliate_ids"]:
        if key not in meta:
            ng.append(f"meta.json に {key} がない")
    if meta.get("date") != date:
        ng.append("meta.json の date がフォルダ名と違う")

    parser = Collector()
    parser.feed(html)
    parser.close()
    ng += parser.errors
    if parser.stack:
        ng.append(f"閉じていないタグ: {parser.stack}")
    text = "".join(parser.text)

    meta_words = " ".join([meta.get("title", ""), meta.get("main_keyword", "")] + list(meta.get("sub_keywords", [])))
    for where, src in (("本文", text), ("meta.json", meta_words)):
        m = AGE.search(src)
        if m:
            ng.append(f"{where}に年代・年齢の表現「{m.group()}」がある（年代は書かない。髪の悩み・髪質を中心にする）")
    for word in AI_PHRASES:
        if word in text:
            ng.append(f"AIっぽい言い回し「{word}」がある（励ましすぎ・きれいにまとめすぎない）")
    for word in FORBIDDEN_WORDS:
        if word in text.replace(QA_HEAD, "") or word in meta.get("title", ""):
            ng.append(f"使わない言葉「{word}」がある")
    # 最後の LINE・店舗・Instagram は決まった文なので、リズムの確認から外す
    lines = Paragraphs()
    lines.feed(html.split("LINEにてご予約")[0])
    r_ng, r_warn = rhythm("\n".join(split_sentences("".join(lines.lines))))
    ng += r_ng
    warn += r_warn
    r_ng, r_warn = readability(html)
    ng += r_ng
    warn += r_warn
    if date >= SPACE_FROM and space_lines.space(html) != html:
        ng.append("1文ごとに1行あいていない段落がある（python3 scripts/space_lines.py 日付 で直す）")
    n = len(re.sub(r"\s", "", text))
    if n > MAX_CHARS:
        ng.append(f"本文 {n} 字（{MAX_CHARS} 字までにする）")
    heads = [plain(h) for h in re.findall(r"<h3[^>]*>(.*?)</h3>", html, re.S)]
    for need in [QA_HEAD if date >= QA_HEAD_FROM else "よくある質問", "まとめ"]:
        if not any(h.startswith(need) for h in heads):
            ng.append(f"「{need}」の見出しがない")
    if PRICE.search(text):
        ng.append(f"価格の記載がある（「{PRICE.search(text).group()}」）。価格はリンク先で確認と書く")

    profile = json.loads((ROOT / "rules/profile.json").read_text(encoding="utf-8"))
    site = {u for u in profile.get("allowed_urls", []) if u}
    images = set(profile.get("allowed_images", []))
    for src in parser.srcs:
        if src not in images:
            ng.append(f"登録されていない画像: {src}")
    if parser.tags.count("h2") != 1:
        ng.append(f"大見出し h2 は1つだけ（今 {parser.tags.count('h2')} 個）")

    # リンクは LINE・店舗・Instagram だけ。商品リンク（アフィリエイトURL）は入れない
    products = load_products()
    affiliate = {item["url"] for item in products}
    own = {f"https://ameblo.jp/amityhair/entry-{r['entry_id']}.html" for r in load_published()}
    for href in parser.hrefs:
        if href in affiliate or "odsyms15" in href:
            ng.append(f"アフィリエイトURLが入っている（投稿時に本人が設定する）: {href}")
        elif href not in site and href not in own:
            ng.append(f"登録されていないリンク: {href}")
    for key in ["line_url", "instagram_url"]:
        url = profile.get(key)
        if url and url not in parser.hrefs:
            ng.append(f"{key} の案内リンクがない")
    m = AD_LABEL.search(text)
    if m:
        ng.append(f"広告表示「{m.group()}」がある（自動生成HTMLには入れない）")
    for word in CTA_WORDS:
        if word in text:
            ng.append(f"購入への誘導文「{word}」がある（商品は名前だけ）")

    # 商品は display_name で名前だけ。meta.json の affiliate_ids と一致させる
    named = {item["id"]: text.count(item["display_name"]) for item in products if item["display_name"] in text}
    for pid, count in named.items():
        if count > MAX_SAME_PRODUCT:
            ng.append(f"商品名「{pid}」が {count} 回（{MAX_SAME_PRODUCT} 回まで）")
    if len(named) < MIN_PRODUCTS:
        if meta.get("no_product_reason"):
            warn.append(f"商品なし（理由: {meta['no_product_reason']}）。報告で追加が必要な商品を伝える")
        else:
            ng.append("商品が入っていない（1記事1商品以上。合う登録商品がないときは meta.json に no_product_reason を書く）")
    if len(named) > MAX_PRODUCTS:
        ng.append(f"商品が {len(named)} 個（{MAX_PRODUCTS} 商品まで。基本は1商品）")
    # 書く日に商品の情報を調べた記録（rules/article_types.md「7.」）
    if date >= PRODUCT_CHECK_FROM:
        for pid in named:
            c = (meta.get("product_check") or {}).get(pid) or {}
            if c.get("date") != date or not c.get("result"):
                ng.append(f"商品「{pid}」の情報を今日調べた記録がない（meta.json の product_check。rules/article_types.md「7.」）")
            elif not c.get("urls"):
                if "確認できず" in c["result"]:
                    warn.append(f"商品「{pid}」の最新情報を確認できていない（登録済みの facts だけで書き、報告で伝える）")
                else:
                    ng.append(f"商品「{pid}」の product_check に見たページの urls がない")
    # 商品のローテーション（rules/article_types.md「6.」）。同じ商品（group）は直近3本で使わない
    by_id = {item["id"]: item for item in products}
    group = {pid: by_id[pid].get("group", pid) for pid in by_id}
    past = load_history(date)
    past.sort(key=lambda r: r["date"])
    for pid in named:
        if any("記事には使わない" in f for f in by_id[pid].get("facts", [])):
            ng.append(f"商品「{pid}」は種類が未確認のため記事に使わない（data/affiliate_links.json の to_confirm）")
        for r in past[-3:]:
            if group[pid] in {group.get(x.strip()) for x in (r.get("affiliate_ids") or "").split(";")}:
                ng.append(f"商品「{pid}」は {r['date']} の記事で使ったばかり（直近3本で同じ商品を使わない）")
                break
    if set(named) != set(meta.get("affiliate_ids", [])):
        ng.append(f"meta.json の affiliate_ids が本文の商品名と一致しない（本文: {sorted(named)}）")

    for row in load_history(date):
        if row.get("main_keyword") and row["main_keyword"] == meta.get("main_keyword"):
            ng.append(f"メインキーワード「{row['main_keyword']}」は {row['date']} に使用済み")
        t = similarity(row.get("theme", ""), meta.get("theme", ""))
        if t >= TITLE_SIMILARITY_LIMIT:
            ng.append(f"テーマが {row['date']}「{row['theme']}」と似すぎ（{t:.2f}）")
        s = similarity(row.get("title", ""), meta.get("title", ""))
        if s >= TITLE_SIMILARITY_LIMIT:
            ng.append(f"タイトルが {row['date']}「{row['title']}」と似すぎ（{s:.2f}）")
        elif s >= 0.35:
            warn.append(f"タイトルが {row['date']}「{row['title']}」とやや近い（{s:.2f}）")
    if date >= NEW_FORMAT_FROM:
        n_ng, n_warn = new_format(date, meta, html, products)
        ng += n_ng
        warn += n_warn
    v_ng, v_warn = variety(date, meta, html)
    ng += v_ng
    warn += v_warn
    title_len = len(meta.get("title", ""))
    if not 20 <= title_len <= 45:
        warn.append(f"タイトル {title_len} 字（20〜45字が目安）")
    return ng, warn


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        print("使い方: python3 scripts/check_post.py YYYY-MM-DD")
        sys.exit(2)
    ng, warn = check(sys.argv[1])
    for w in warn:
        print("注意:", w)
    for e in ng:
        print("NG:", e)
    print("OK" if not ng else f"NG {len(ng)} 件")
    sys.exit(1 if ng else 0)


if __name__ == "__main__":
    main()
