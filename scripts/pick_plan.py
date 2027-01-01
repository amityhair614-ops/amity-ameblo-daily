#!/usr/bin/env python3
"""今日の企画とテーマを出す（rules/daily_plan.md・data/plan_pool.md）。毎日ここから選ぶ。

使い方: python3 scripts/pick_plan.py [YYYY-MM-DD]
曜日の企画のうち、まだ書いていない・時期が合う・最近の話題と重ならない・商品が回っているテーマを順に出す。
"""
import csv
import json
import sys
from datetime import date as Date
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pick_theme as pt

ROOT = Path(__file__).resolve().parent.parent
# 月曜から順に。article_type は check_post.py の型の名前
PLANS = [("ウソ？ホント？", "ウソ・ホント"), ("どっち？対決", "選び方・比較"), ("髪のふしぎ", "髪の雑学"), ("こんな日どうする？", "場面別"),
         ("美容室のうら側", "美容室の使い方"), ("髪タイプ診断", "タイプ診断"), ("お楽しみ・ごほうび", "お楽しみ")]
FLOWS = ["答え合わせ", "勝負", "たとえ話", "時間順", "会話", "道案内", "実験", "順位", "お悩み手紙"]
TOPIC_GAP = 7  # 同じ話題は直近7本で使わない
FLOW_GAP = 4   # 同じ話の流れは直近4本で使わない
# 話し方・導入・まとめの日替わり（rules/daily_plan.md「2-2.」。2026-12-30 本人の指示）
STYLES = {
    "tone": (["やさしい", "雑談", "きっぱり", "テンポ", "しみじみ", "じっくり", "聞き役"], 4),
    "opening": (["場面", "言い切り", "問いかけ", "意外な事実", "道具から", "失敗あるある", "相談"], 3),
    "ending": (["やること3つ", "ひとつだけ", "話しかけ", "早見の一言", "美容室での言い方", "余韻"], 3),
}
STYLE_BEFORE = {"tone": "やさしい", "opening": "場面", "ending": "やること3つ"}  # 記録がない 12/30 までの記事


# 検索に出るまで日にちがかかるので、季節のテーマは少し先の月で選ぶ（2026-12-31。初詣の記事を大みそかに出して遅かった）
LEAD_DAYS = 14


def in_season(t, today):
    """月だけのテーマは LEAD_DAYS 日先の月で見る。「12-10〜01-05」と書いた行事は、その期間だけ"""
    if t["window"]:
        a, b = t["window"]
        d = today.strftime("%m-%d")
        return a <= d <= b if a <= b else d >= a or d <= b
    return not t["months"] or (today + timedelta(days=LEAD_DAYS)).month in t["months"]


# 短い話が次々に流れてくる日（週4日。2027-01-01 本人の指示。rules/daily_plan.md「2-3.」）
FAST_PLANS = {"ウソ？ホント？", "どっち？対決", "こんな日どうする？", "髪タイプ診断"}
SLOW_TONES = {"しみじみ", "じっくり"}


def scheduled(day):
    """本人と決めた予定（data/schedule.csv）の main_keyword とメモ。なければ None"""
    path = ROOT / "data/schedule.csv"
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["date"] == day:
                    return r
    return None


def plan_of(day):
    return PLANS[Date.fromisoformat(day).weekday()]


def load_plans():
    keys = ("plan", "topic", "category", "main_keyword", "story", "months", "products")
    rows = []
    for line in (ROOT / "data/plan_pool.md").read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("｜")]
        if len(parts) == len(keys) and parts[0] in {p for p, _ in PLANS}:
            r = dict(zip(keys, parts))
            r["window"] = tuple(r["months"].split("〜")) if "〜" in r["months"] else None
            if r["window"]:
                r["months"] = "-"
            r["months"] = set() if r["months"] == "-" else {int(m) for m in r["months"].split(",")}
            r["products"] = [p for p in r["products"].split(";") if p]
            rows.append(r)
    return rows


def recent(day, key, n):
    """day より前の記事の topic / flow を新しい順に n 本。meta.json にない日は data/topic_log.csv"""
    with (ROOT / "data/topic_log.csv").open(encoding="utf-8") as f:
        log = {r["date"]: r["topic"] for r in csv.DictReader(f)}
    out = []
    for d in sorted((ROOT / "posts").iterdir(), reverse=True):
        if d.name < day and (d / "meta.json").exists():
            meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
            out.append((d.name, meta.get(key) or (log.get(d.name, "") if key == "topic" else STYLE_BEFORE.get(key, ""))))
        if len(out) == n:
            break
    return out


def options(day):
    """今日の企画の未使用テーマ。使えるものを先に、理由つきで返す"""
    plan, _ = plan_of(day)
    today = Date.fromisoformat(day)
    history = sorted((r for r in pt.load_csv("theme_history.csv") if r["date"] < day), key=lambda r: r["date"])
    used = {r["main_keyword"] for r in history}
    links = json.loads((ROOT / "data/affiliate_links.json").read_text(encoding="utf-8"))["links"]
    group, ago = pt.product_usage(history, links)
    topics = {t for _, t in recent(day, "topic", TOPIC_GAP)}
    published = pt.load_csv("published_posts.csv")
    rows = []
    for i, t in enumerate(r for r in load_plans() if r["plan"] == plan and r["main_keyword"] not in used):
        if not in_season(t, today):
            continue
        t["ok_products"] = pt.rank_products(t["products"], links, group, ago, (), {today.month})
        t["ng"] = ([f"話題「{t['topic']}」は直近{TOPIC_GAP}本で使った"] if t["topic"] in topics else []) \
            + ([] if t["ok_products"] else ["候補の商品が直近3本で使用済み"])
        # 2つの商品で比べるテーマは、両方そろう日だけ
        if "の2つで書く" in t["story"] and len(t["ok_products"]) < 2:
            t["ng"].append("比べる2つの商品がそろわない")
        t["published"] = pt.published_same(t["main_keyword"], published)
        # 使える順 → 公開済みが似ていない → 書ける時期が短いもの → 商品がしばらく出ていない順 → 並び順
        rest = max((ago.get(group[p], 99) for p in t["ok_products"]), default=0)
        t["sort"] = (len(t["ng"]) > 0, bool(t["published"]), 1 if t["window"] else len(t["months"]) or 99, -rest, i)
        rows.append(t)
    return sorted(rows, key=lambda t: t["sort"])


def main():
    day = sys.argv[1] if len(sys.argv) > 1 else datetime.now(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d")
    plan, a_type = plan_of(day)
    print(f"{day}（{'月火水木金土日'[Date.fromisoformat(day).weekday()]}）の企画: {plan}　article_type: {a_type}")
    print("最近の話題（使わない）: " + "、".join(t for _, t in recent(day, "topic", TOPIC_GAP) if t))
    flows = [f for _, f in recent(day, "flow", FLOW_GAP) if f]
    print("選べる話の流れ: " + "、".join(f for f in FLOWS if f not in flows))
    for key, label in (("tone", "話し方"), ("opening", "導入"), ("ending", "まとめ")):
        names, gap = STYLES[key]
        used = {v for _, v in recent(day, key, gap)} | (SLOW_TONES if key == "tone" and plan in FAST_PLANS else set())
        print(f"選べる{label}（{key}）: " + "、".join(x for x in names if x not in used))
    print("今日の進み方: " + ("さくさく（1つの見出しは3〜5文。rules/daily_plan.md「2-3.」）" if plan in FAST_PLANS else "ふつう（静かな日・じっくりの日にしてよい）"))
    s = scheduled(day)
    if s:
        print(f"★ 本人と決めた予定: {s['main_keyword']}（{s['memo']}）→ これで書く")
    print()
    rows = options(day)
    good = [t for t in rows if not t["ng"]]
    for n, t in enumerate(rows, 1):
        print(f"{n}. {'×' if t['ng'] else '○'} 話題「{t['topic']}」｜{t['category']}｜{t['main_keyword']}\n   {t['story']}")
        notes = list(t["ng"])
        if t["published"]:
            notes.append(f"似たタイトルを公開済み（{t['published'][0]['date']}「{t['published'][0]['title']}」）→ 別の問いにする")
        print("   " + "／".join(notes + ["商品の候補（しばらく使っていない順）: " + ("、".join(t["ok_products"]) or "なし")]))
    left = sum(r["main_keyword"] not in {h["main_keyword"] for h in pt.load_csv("theme_history.csv")} for r in load_plans())
    print(f"\n残りのテーマ: {left} 個")
    if not good:
        print("使えるテーマがない → rules/daily_plan.md「テーマが足りないとき」")
    if len(rows) <= 3:
        print(f"「{plan}」のテーマの追加が必要（残り {len(rows)} 個）")


if __name__ == "__main__":
    main()
