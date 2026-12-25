# WordPress版（tomooono.com）の作り方（2026-12-26 追加。本人の指示）

本人の声：「アメブロで作ってるような感じの記事をワードプレスにしてくれって感じ」「アメブロと同じタイミング」
アメブロの記事ができたら、続けて**同じテーマを、文章と切り口を変えて**WordPress用に1本書き直す。投稿は本人がする。

## アメブロと同じにすること
- 冒頭（Amityの小野です。→ クイズ →「先に答え」→ h2）、表・グラフ、合う人・合わない人、お客様からの質問、まとめ、クイズの答え、あわせて読みたい、LINE・店舗・Instagram
- 部品は templates/components.html。文体と商品のすすめ方は rules/writing_rules.md・rules/ai_affiliate.md のとおり
- 商品はその日のアメブロと同じもの。display_name で名前だけ書く（リンクは本人が投稿時に入れる）

## 変えること
- **文章は最初から書き直す。** アメブロの文を写さない・語尾だけ変えない。ほぼ同じ文は3つまで（同じ文章が2つのブログにあると、検索で片方が出にくくなるため）
- タイトル・見出し・クイズ・導入の場面・質問・表やグラフの中身を変える
- 切り口の変え方の例：比べる → 質問に答えて決める／原因から → 今夜の手順から／選び方 → 買ったあとの使い方／悩み → よくある失敗から。meta.json の `angle` に「アメブロは○○、WordPressは○○」と書く
- 事実（商品の特徴・使い方）は変えない。違う切り口のために、新しい特徴や体験を作らない
- あわせて読みたいは data/wp_published.csv の記事だけ。リンクは `https://tomooono.com/?p=【id】`、文字はタイトルそのまま、1〜3本
- data/wp_published.csv に同じ問いの記事があれば、別の問いに変える

## 作るもの
- `wp/$DATE/body.html`：アメブロと同じ部品で書いた元の本文（段落の間の空行もアメブロと同じに入れる）
- `wp/$DATE/meta.json`：`{"date","title","description","main_keyword","angle","affiliate_ids":[],"eyecatch":{}}`。description は検索に出る説明文（80〜130字）
- `wp/$DATE/eyecatch.jpg`：`node scripts/make_eyecatch.mjs $DATE wp`
- `wp/$DATE/article.html`：`python3 scripts/check_wp.py $DATE` が作る（手で直さない）。見出しの飾りと空行を外し、商品があれば広告表示の1行を一番上に入れる（WordPressだけ。アメブロには入れない）

## 失敗したとき
- WordPress版が OK にならないときは wp/$DATE/ を残さず、アメブロの記事だけを保存して、報告に「WordPress版は失敗」と理由を書く。アメブロの記事を止めない
