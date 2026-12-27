#!/usr/bin/env python3
"""今日のテーマ選び。data/theme_pool.md から、過去記事と重ならないテーマを順位付けして出す。

使い方: python3 scripts/pick_theme.py [件数]
1位から順に検討し、過去記事と同じ悩み・同じ結論にならないものを選ぶ（最終判断は CLAUDE.md の「テーマの選び方」）。
テーマの4つ目の欄は記事の型（rules/article_types.md）。書いていないものは「悩み解決」。
"""
import csv
import json
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECENT = 7
SAME_CATEGORY_LIMIT = 3
GENERIC_WORDS = {"髪", "毛先", "春", "夏", "秋", "冬", "梅雨", "新生活"}  # 中心の語として扱わない
NEAR_LIMIT = 0.35  # 過去記事と言葉の重なりがこれ以上なら「近い」
BUY_TYPES = {"選び方・比較", "商品の使い方", "季節・行事"}  # 季節・行事は季節のおすすめアイテム記事
PROBLEM_LIMIT = 3  # 直近7本の「悩み解決」の上限
SEASON_GAP = 10    # 時期に合う商品を優先して出すのは、この本数あけてから
TOPIC_GAP = 3      # 話題のかたまり（TOPICS）が直近3本と同じテーマは後ろに回す（2026-12-28 本人の指示）
QUESTION_TYPE = "素朴な疑問"
# 話題のかたまり。カテゴリが違っても、この言葉が同じなら読む人には似た話に見える
TOPICS = {
    "乾かす": r"乾か|ドライヤー|自然乾燥|タオルドライ|冷風",
    "オイル・乳液・トリートメント": r"オイル|エマルジョン|乳液|トリートメント(?!.*シャンプー)|洗い流さない|クロノロジスト|No\.6",
    "シャンプー・洗い方": r"シャンプー(?!ブラシ)|洗い方|湯シャン|予洗い",
    "頭皮": r"頭皮|スカルプ",
    "白髪・カラー": r"白髪|カラー|退色",
    "くせ・アイロン": r"くせ毛|うねり|うねる|縮毛|アイロン|パーマ",
    "乾燥・傷み": r"パサ|枝毛|切れ毛|静電気|ツヤ|傷",
    "ボブ": r"ボブ", "ショート": r"ショート", "前髪": r"前髪", "まとめ髪": r"まとめ髪|結ぶ|結んだ",
}
PRODUCT_GAP = 3    # 同じ商品（group）は直近3本で使ったら使わない（rules/article_types.md「6.」）


def bigrams(s):
    s = re.sub(r"[\s【】「」『』！？!?、。・｜|（）()～〜0-9０-９]", "", s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def overlap(theme, past, core=""):
    """テーマ側の言葉のうち、過去記事に出てくる割合。中心の語（カテゴリ名以外）が過去記事にあれば 0.5 以上"""
    a, b = bigrams(theme), bigrams(past)
    score = len(a & b) / len(a) if a and b else 0.0
    return max(score, 0.5) if core and core in past else score


def topics(keyword, title=""):
    """メインキーワードから話題のかたまりを出す（キーワードで分からないときだけタイトルも見る）"""
    found = {n for n, rx in TOPICS.items() if re.search(rx, keyword)}
    return found or {n for n, rx in TOPICS.items() if re.search(rx, title)}


def load_pool():
    pool = []
    for line in (ROOT / "data/theme_pool.md").read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("｜")]
        if len(parts) in (3, 4, 5) and all(parts) and not line.startswith(("#", "1行1", "5つ目")):
            pool.append({"category": parts[0], "main_keyword": parts[1], "worry": parts[2],
                         "type": parts[3] if len(parts) > 3 else "悩み解決",
                         "season_products": parts[4].split(";") if len(parts) == 5 else []})
    return pool


def load_calendar(today):
    """data/season_calendar.md のうち今月の行と、15日以降なら来月の行（季節・行事の記事。商品は決まっている）。
    15日以降は来月の行を先に出す（2〜3週間前から書くため）"""
    path = ROOT / "data/season_calendar.md"
    if not path.exists():
        return []
    months = {0, today.month} | ({today.month % 12 + 1} if today.day >= 15 else set())
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("｜")]
        if len(parts) == 5 and parts[0].isdigit() and int(parts[0]) in months:
            rows.append({"category": parts[1], "main_keyword": parts[2], "worry": parts[3],
                         "type": "選び方・比較" if parts[0] == "0" else "季節・行事",
                         "season_products": [x for x in parts[4].split(";") if x],
                         "first": int(parts[0]) == (today.month % 12 + 1 if today.day >= 15 else today.month),
                         "month": int(parts[0])})
    return rows


def load_csv(name):
    path = ROOT / "data" / name
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def published_same(keyword, published):
    """メインキーワードの言葉が全部タイトルに入っている公開済みの記事（新しい順）"""
    words = [w.strip("？?").lower() for w in keyword.split()]
    return [r for r in reversed(published) if all(w in r["title"].lower() for w in words)]


def category_scores(history, performance):
    """performance.csv の収益・クリックをカテゴリごとに合計"""
    cat_by_date = {r["date"]: r["category"] for r in history}
    links = json.loads((ROOT / "data/affiliate_links.json").read_text(encoding="utf-8"))["links"]
    cat_by_link = {l["id"]: l["category"][0] for l in links if l.get("category")}
    score = Counter()
    for r in performance:
        cat = cat_by_date.get(r.get("date", "")) or cat_by_link.get(r.get("affiliate_id", ""))
        if not cat:
            continue
        def num(k):
            try:
                return float(r.get(k) or 0)
            except ValueError:
                return 0.0
        score[cat] += num("revenue_yen") * 10 + num("clicks")
    return score


def product_usage(history, links):
    """商品（group）ごとに、何本前の記事で使ったか（0 = 前回）。使っていなければ None"""
    group = {l["id"]: l.get("group", l["id"]) for l in links}
    ago = {}
    for n, r in enumerate(reversed(history)):
        for pid in (r.get("affiliate_ids") or "").split(";"):
            g = group.get(pid.strip())
            if g and g not in ago:
                ago[g] = n
    return group, ago


def usable(link):
    return link.get("category") and not any("記事には使わない" in f for f in link.get("facts", []))


def months_ahead(today):
    """いまの記事で考える月。15日以降は来月も入れる（2〜3週間前から書くため）"""
    return {today.month} | ({today.month % 12 + 1} if today.day >= 15 else set())


def season_products(today):
    """season_calendar.md で、いまの時期の行に出てくる商品"""
    return {p for r in load_calendar(today) if r["month"] for p in r["season_products"]}


def rank_products(ids, links, group, ago, season=(), months=()):
    """候補を、時期に合うもの → しばらく使っていない順に。直近 PRODUCT_GAP 本で使ったもの・時期が外れるものは外す。
    時期に合う商品も SEASON_GAP 本以内に使っていたら先には出さない（同じ商品に片寄らないように）"""
    by_id = {l["id"]: l for l in links}
    ok = [i for i in ids if i in by_id and usable(by_id[i]) and ago.get(group[i], 99) >= PRODUCT_GAP
          and not (months and set(months) <= set(by_id[i].get("off_months", [])))]
    season_groups = {group[i] for i in season if i in group}
    boost = {i for i in ok if group[i] in season_groups and ago.get(group[i], 99) >= SEASON_GAP}
    seen, out = set(), []
    for i in sorted(ok, key=lambda i: (i not in boost, -(ago.get(group[i], 99)), ids.index(i))):
        if group[i] not in seen:
            seen.add(group[i])
            out.append(i)
    return out


def recent_types():
    """posts/*/meta.json の article_type（新しい順に7本。書いていない記事は数えない）"""
    types = []
    for d in sorted((ROOT / "posts").iterdir(), reverse=True)[:RECENT]:
        f = d / "meta.json"
        if f.exists():
            t = json.loads(f.read_text(encoding="utf-8")).get("article_type")
            if t:
                types.append(t)
    return types, (sorted((ROOT / "posts").iterdir())[-1] if (ROOT / "posts").exists() else None)


def type_penalty(t, types, last_type):
    """0 がいちばん書くとよい型。前回と同じ型は選ばない"""
    if t == last_type:
        return 3
    if t == "悩み解決" and types.count("悩み解決") >= PROBLEM_LIMIT:
        return 3
    if t in BUY_TYPES and sum(x in BUY_TYPES for x in types) < 2:
        return 0
    # 素朴な疑問 と 商品の記事を交互に（2026-12-28 本人の指示）
    if t == QUESTION_TYPE or (t in BUY_TYPES and last_type == QUESTION_TYPE):
        return 0
    return 1


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    today = datetime.now(ZoneInfo("Asia/Tokyo")).date()
    calendar = load_calendar(today)
    pool, history = calendar + load_pool(), load_csv("theme_history.csv")
    history.sort(key=lambda r: r["date"])
    used = {r["main_keyword"] for r in history}
    published = load_csv("published_posts.csv")
    recent = history[-RECENT:]
    recent_count = Counter(r["category"] for r in recent)
    last_category = history[-1]["category"] if history else ""
    perf = category_scores(history, load_csv("performance.csv"))
    links = json.loads((ROOT / "data/affiliate_links.json").read_text(encoding="utf-8"))["links"]
    group, ago = product_usage(history, links)
    in_season = season_products(today)

    types, last_post = recent_types()
    last_meta = json.loads((last_post / "meta.json").read_text(encoding="utf-8")) if last_post else {}
    last_type = last_meta.get("article_type", "悩み解決")

    rows = []
    for i, t in enumerate(pool):
        if t["main_keyword"] in used:
            continue
        text = t["main_keyword"] + t["worry"]
        core = t["main_keyword"].split()[0]
        core = "" if core == t["category"] or core in GENERIC_WORDS else core
        near = max(((overlap(text, r["title"] + r["theme"] + r["main_keyword"], core), r) for r in history),
                   key=lambda x: x[0], default=(0.0, None))
        products = rank_products(t.get("season_products") or
                                 [l["id"] for l in links if t["category"] in l.get("category", [])], links, group, ago, in_season, months_ahead(today))
        same_topic = {x: r for r in history[-TOPIC_GAP:] for x in topics(r["main_keyword"], r["title"]) & topics(t["main_keyword"])}
        t.update(index=i, same_topic=same_topic, published=published_same(t["main_keyword"], published), near=near[0], near_title=near[1]["title"] if near[1] else "",
                 blocked=recent_count[t["category"]] >= SAME_CATEGORY_LIMIT,
                 same_as_last=t["category"] == last_category, perf=perf[t["category"]],
                 recent=recent_count[t["category"]], products=products,
                 tpen=type_penalty(t["type"], types, last_type),
                 season=0 if t.get("first") else 1 if t.get("month") else 2)
        rows.append(t)

    rows.sort(key=lambda t: (t["blocked"], not t["products"], t["tpen"] >= 3, bool(t["same_topic"]), "【優先】" not in t["worry"], bool(t["published"]), t["near"] >= NEAR_LIMIT and t["season"] == 2, t["tpen"], t["season"], t["same_as_last"], -t["perf"],
                             not t["products"], t["recent"], t["index"]))
    print(f"直近{RECENT}本のカテゴリ: " + "、".join(f"{c}{n}" for c, n in recent_count.most_common()))
    print(f"前回のカテゴリ: {last_category or 'なし'}　未使用テーマ: {len(rows)} 個")
    print(f"直近の記事の型: {'、'.join(types) or 'まだなし（2026-11-28 から記録）'}　前回の型: {last_type}"
          f"（前回: {last_meta.get('main_fix', '解決策の記録なし')}）")
    print("書くとよい型: 季節・行事（季節のおすすめアイテム）か 選び方・比較 か 商品の使い方（直近7本で2本未満）" if sum(x in BUY_TYPES for x in types) < 2
          else "書くとよい型: 前回と違う型（rules/article_types.md）")
    if perf:
        print("反応の良いカテゴリ: " + "、".join(f"{c}({v:g})" for c, v in perf.most_common(3)))
    print()
    for n, t in enumerate(rows[:limit], 1):
        notes = ["本人が指定したテーマ（書ける日は先に選ぶ）"] if "【優先】" in t["worry"] else []
        if t["tpen"] >= 3:
            notes.append(f"型「{t['type']}」は今回は不可（前回と同じか、悩み解決が多い）")
        if t["blocked"]:
            notes.append(f"直近{RECENT}本で{t['category']}が{t['recent']}本のため不可")
        if t["published"]:
            p = t["published"][0]
            notes.append(f"公開済み {len(t['published'])} 本（{p['date']}「{p['title']}」）→ 原則使わない")
        if t["near"] >= NEAR_LIMIT:
            notes.append(f"過去記事に近い（{t['near']:.2f}「{t['near_title']}」）→ 対象か切り口を変える")
        for x, r in t["same_topic"].items():
            notes.append(f"話題「{x}」が {r['date']} の記事と同じ → 今回は選ばない")
        if t["same_as_last"]:
            notes.append("前回と同じカテゴリ")
        if t.get("season_products") and not t["products"]:
            notes.append("候補の商品が直近3本で使用済み（今回は不可）")
        if t["season"] < 2:
            notes.append(f"{t['month']}月の季節のおすすめアイテム記事（data/season_calendar.md）")
        notes.append("今回すすめる（時期に合うもの → しばらく使っていない順）: " + ("、".join(t["products"]) if t["products"] else "なし"))
        print(f"{n}. 【{t['type']}】{t['category']}｜{t['main_keyword']}｜{t['worry']}")
        print("   " + "／".join(notes))
    fresh = [l for l in links if usable(l) and not months_ahead(today) <= set(l.get("off_months", [])) and l.get("group", l["id"]) not in ago]
    seen = set()
    fresh = [l for l in fresh if not (l.get("group", l["id"]) in seen or seen.add(l.get("group", l["id"])))]
    print(f"\nまだ一度も紹介していない商品: {len(fresh)} 個（" + "、".join(l["display_name"] for l in fresh[:12])
          + ("…" if len(fresh) > 12 else "") + "）")
    if len(rows) < 10:
        print("\nテーマの追加が必要（未使用が10個未満）")


if __name__ == "__main__":
    main()
