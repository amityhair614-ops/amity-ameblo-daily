# amity-ameblo-daily

Amity（美容室）のアメブロ用収益記事を毎日1本と、同じテーマのWordPress版（tomooono.com）を1本、美容アイテムnote用を1本、新しく作るリポジトリ。

## 守ること
- 扱うのはこのリポジトリだけ。note・WordPress（amity-wp-blog）・動画編集など他のリポジトリには触れない。WordPress版の記事はこのリポジトリの wp/ に、美容アイテムnote用の記事は inote/ に作る（2026-12-26 本人の指示）。「note に触れない」は、クリエイティブ作品のnote（amity-note-daily）とnoteの投稿画面のこと。inote/ に記事のファイルを作るのは毎日の仕事
- アメブロ・WordPress・noteへのログイン・投稿はしない（公開ページを見るだけ）。有料API・外部サービスは使わない
- 新規記事のみ。過去記事の書き直しや、既存の posts/ の上書きはしない
- リンクは rules/profile.json に登録されたもの（LINE・店舗・Instagram）と、data/published_posts.csv にある自分のブログの公開済み記事だけ（2026-12-25 改訂）。作成・変更しない
- WordPress版のリンクは、profile.json 登録分と data/wp_published.csv にある tomooono.com の公開済み記事だけ。広告表示の1行だけは scripts/check_wp.py が自動で入れる
- 商品は data/affiliate_links.json の display_name を名前だけ書く。アフィリエイトURL・購入ボタン・誘導文・広告表示（PR）は HTML に入れない（本人が投稿時に Ameba Pick のリンクと必要な表示を設定する）
- 商品名・価格・効能・実体験・お客様の声・受賞歴を作らない
- 定期タスクの作成・変更・削除はしない。rules/・scripts/・templates/・CLAUDE.md は変更しない（本人の指示があるときを除く）

## 毎日の手順
1. 日付は日本時間: `DATE=$(TZ=Asia/Tokyo date +%F)`。posts/$DATE/・wp/$DATE/・inote/$DATE/ が全部あれば何も作らずに終了し「既に存在するため作成しなかった」と報告する。posts/$DATE/ があって wp/ か inote/ がないときは、アメブロの記事には触れず、ないものだけ作る（手順8-2・8-3）
2. `python3 scripts/update_published.py` で公開済みの一覧を新しくする（失敗しても続ける）。次を読み直す: rules/ai_affiliate.md（分かりやすさ・アフィリエイト・AI検索。2026-12-25 追加。いちばん優先）、rules/article_types.md（記事の型・クオリティ・収益の基準）、rules/writing_rules.md、rules/story_rules.md、rules/html_style.md、rules/style_analysis.md、rules/profile.json、templates/components.html、data/affiliate_links.json、data/season_calendar.md（季節のおすすめアイテム記事）、data/theme_pool.md、data/theme_history.csv、data/performance.csv、samples/ の見本
3. 記事の型とテーマを1つ選ぶ（下の「テーマの選び方」と rules/article_types.md）。`python3 scripts/pick_theme.py` の上位から検討する。直近3本の article.html の見出しと導入を読み、同じ形にしない
3-2. **使う商品を決めたら、書く前に公式サイトなどで最新の情報を調べる**（2026-12-26 本人の指示。rules/article_types.md「7.」）。data/affiliate_links.json のその商品の情報を新しくし、meta.json に product_check を書く
4. 記事を書く（組み立ては rules/article_types.md の型ごと。悩み解決なら rules/story_rules.md。文体は rules/writing_rules.md。直近の記事と同じ構成・見出し・導入・解決策にしない）。書いたら rules/article_types.md「4. クオリティの基準」で読み直す。HTMLは templates/components.html の部品だけで組み立てる
5. posts/$DATE/article.html（アメブロに貼る本文HTML）と posts/$DATE/meta.json を作る
   - meta.json: `{"date","title","theme","main_keyword","category","article_type","main_fix","search_intent","affiliate_ids":[],"sub_keywords":[],"product_check":{},"eyecatch":{}}`（article_type・main_fix は rules/article_types.md の言葉から）
   - `node scripts/make_eyecatch.mjs $DATE` で posts/$DATE/eyecatch.jpg を作り、Read で開いて文字切れ・重なりがないかを見る（eyecatch の書き方は rules/ai_affiliate.md「1.」）
   - 商品は登録商品から1つ以上（基本1つ、多くて2つ）。pick_theme.py の「今回すすめる」から選び、直近3本と同じ商品にしない（rules/article_types.md「6.」）。合う商品がないときだけ affiliate_ids を空にし、`"no_product_reason"` に理由と追加が必要な商品の種類を書く
6. `python3 scripts/space_lines.py $DATE` で1文ごとに1行あけてから、`python3 scripts/check_post.py $DATE` が OK になるまで直す。NG のまま保存しない
7. iPhoneの幅（390px）で表示を確認する: `node scripts/render_check.mjs $DATE` で画像を作り、Read で開いて崩れ・はみ出しがないかを目で見る
8. data/theme_history.csv に1行追加する（status は `created`）
8-2. WordPress版を作る（rules/wordpress.md を読む）。`python3 scripts/update_wp_published.py`（失敗しても続ける）→ 同じテーマを文章と切り口を変えて wp/$DATE/body.html と meta.json に書く（アイキャッチ画像は作らない） → 記事の途中に入れるイラスト1枚を `node scripts/make_wp_image.mjs $DATE` で作り、Read で見る（rules/wordpress.md「記事の途中のイラスト」。作れないときは image なしで進む） → `python3 scripts/check_wp.py $DATE` が OK になるまで直す → `node scripts/render_check.mjs $DATE wp` の画像を Read で見る。どうしても OK にならないときは wp/$DATE/ を消してアメブロだけで進む
8-3. 美容アイテムnote用を作る（rules/item_note.md を読む）。同じテーマ・同じ商品を、アメブロともWordPressとも文章と切り口を変えて inote/$DATE/article.txt と meta.json に書く → `node scripts/make_inote_images.mjs $DATE` → 画像2枚を Read で見る → `python3 scripts/check_inote.py $DATE` が OK になるまで直す。どうしても OK にならないときは inote/$DATE/ を消して、ほかの2本だけで進む
9. `python3 scripts/build_copy_page.py` で copy/index.html を作り直す
10. コミットして main に push する（force push・rebase・amend はしない。拒否されたら `git pull --no-rebase origin main` してから再 push。ネットワークエラーは 2・4・8・16秒待って最大4回）
11. コピー用ページを更新する: data/copy_page.json の url を Artifact の read で読み、copy/index.html をその url に publish する（新しい url を作らない）
12. origin/main に posts/$DATE/article.html と meta.json があることを確認できたときだけ「成功」と報告する（WordPress版は wp/$DATE/article.html、美容note用は inote/$DATE/article.txt も確認し、それぞれタイトルと「成功／失敗」を続けて書く。タイトル・記事の型・テーマ・使った商品と商品名を置いた回数・コピー用ページのURL。商品が無かったときは「追加が必要な商品」も。url が空の商品を使ったときは「Ameba Pick のリンク確認が必要」も。商品の情報で新しく分かったこと・確認できなかったことも1行で。facts_level が「名前から分かる種類だけ」の商品を使ったときは「特徴が未確認の商品」も）

## 失敗したとき
- 途中で止まったら logs/failures.md に「日付・止まった手順・理由」を追記して push し、「失敗」と報告する
- main に push できなかったときだけ daily/$DATE ブランチに push する

## テーマの選び方
- まず型を決める（前の日と同じ型にしない。「素朴な疑問」と商品をすすめる型を1日おきに交互が基本。直近7本で「選び方・比較」「商品の使い方」を2〜3本。rules/article_types.md）
- 話題を広げる（2026-12-28 本人の指示）。直近3本と話題のかたまり（乾かす・オイルやトリートメント・シャンプー・頭皮 など）が同じテーマは選ばない。収益が軸で、必ず髪の悩みにつながる話にする
- data/theme_pool.md から、theme_history.csv で未使用のキーワードを選ぶ（status が published の行はアメブロに公開済みの記事。created と同じく使用済みとして扱う）
- `scripts/pick_theme.py` が「公開済み」と出したテーマは原則使わない（rules/ai_affiliate.md「4.」）
- `scripts/pick_theme.py` が「過去記事に近い」と出したテーマは、使うなら対象（年代・髪質・場面）か切り口を変え、meta.json の theme にその違いを書く
- 直近7本と同じカテゴリ（ショート・ボブ・白髪・くせ毛・ダメージ・シャンプー・トリートメント・ドライヤー・頭皮 等）が3本以上なら、別のカテゴリにする
- 過去記事と同じ悩み・同じ結論にしない。近いテーマのときは、対象（年代・髪質・場面）か切り口を変える
- data/performance.csv にクリック・収益の記録があれば、反応の良かったカテゴリと商品の組み合わせを優先する（同じ記事の焼き直しにはしない）
- theme_pool の未使用が10個を切ったら、報告の最後に「テーマの追加が必要」と書く
