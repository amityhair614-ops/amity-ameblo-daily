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
1. 日付は日本時間: `DATE=$(TZ=Asia/Tokyo date +%F)`。posts/$DATE/・wp/$DATE/・inote/$DATE/ が全部あれば記事は作らず、手順11のページだけ確かめて終了し「既に存在するため作成しなかった」と報告する。posts/$DATE/ があって wp/ か inote/ がないときは、アメブロの記事には触れず、ないものだけ作る（手順8-2・8-3）
2. `python3 scripts/update_published.py` で公開済みの一覧を新しくする（失敗しても続ける）。続けて `python3 scripts/update_wp_published.py` と `python3 scripts/check_live.py`（公開ページの見回り。2026-12-31 本人の指示。失敗しても続ける）を動かし、「要確認」を手順12の報告に書く。次を読み直す: rules/ai_affiliate.md（分かりやすさ・アフィリエイト・AI検索。2026-12-25 追加。いちばん優先）、rules/article_types.md（記事の型・クオリティ・収益の基準）、rules/writing_rules.md、rules/story_rules.md、rules/html_style.md、rules/style_analysis.md、rules/profile.json、templates/components.html、data/affiliate_links.json、data/season_calendar.md（季節のおすすめアイテム記事）、data/theme_pool.md、data/theme_history.csv、data/performance.csv、samples/ の見本
3. **`python3 scripts/pick_plan.py` で今日の企画（曜日ごと）を見て、テーマ・話の流れ・話し方（tone）・導入（opening）・まとめ（ending）を選ぶ**（rules/daily_plan.md を読む。2026-12-28 本人の指示。いちばん優先）。直近3本の article.html の見出しと導入を読み、同じ形にしない。前の日の続きや似た話にしない
3-2. **使う商品を決めたら、書く前に公式サイトなどで最新の情報を調べる**（2026-12-26 本人の指示。rules/article_types.md「7.」）。data/affiliate_links.json のその商品の情報を新しくし、meta.json に product_check を書く
4. 記事を書く（組み立ては rules/article_types.md の型ごと。悩み解決なら rules/story_rules.md。文体は rules/writing_rules.md。直近の記事と同じ構成・見出し・導入・解決策にしない）。書いたら rules/article_types.md「4. クオリティの基準」で読み直す。HTMLは templates/components.html の部品だけで組み立てる
5. posts/$DATE/article.html（アメブロに貼る本文HTML）と posts/$DATE/meta.json を作る
   - meta.json: `{"date","title","theme","main_keyword","category","article_type","main_fix","plan","topic","flow","tone","opening","ending","fact_check":[],"search_intent","affiliate_ids":[],"sub_keywords":[],"product_check":{},"eyecatch":{}}`（article_type・plan・topic・flow・tone・opening・ending・fact_check は rules/daily_plan.md と pick_plan.py のとおり、main_fix は rules/article_types.md の言葉か「知る楽しみ」）
   - `node scripts/make_eyecatch.mjs $DATE` で posts/$DATE/eyecatch.jpg を作り、Read で開いて文字切れ・重なりがないかを見る（eyecatch の書き方は rules/ai_affiliate.md「1.」）
   - 商品は登録商品から1つ以上（基本1つ、多くて2つ）。pick_plan.py の「商品の候補」から選び、直近3本と同じ商品にしない。アメブロ・WordPress・美容note で同じ商品を使う（rules/article_types.md「6.」）。合う商品がないときだけ affiliate_ids を空にし、`"no_product_reason"` に理由と追加が必要な商品の種類を書く
6. `python3 scripts/space_lines.py $DATE` で1文ごとに1行あけてから、`python3 scripts/check_post.py $DATE` が OK になるまで直す。NG のまま保存しない
7. iPhoneの幅（390px）で表示を確認する: `node scripts/render_check.mjs $DATE` で画像を作り、Read で開いて崩れ・はみ出しがないかを目で見る
8. data/theme_history.csv に1行追加する（status は `created`）
8-2. WordPress版を作る（rules/wordpress.md を読む）。`python3 scripts/update_wp_published.py`（失敗しても続ける）→ アメブロと同じ中身・同じ順番で、文章だけ書き直して（rules/daily_plan.md「0.」）wp/$DATE/body.html と meta.json に書く（アイキャッチ画像は作らない） → 記事の途中に入れるイラスト1枚を `node scripts/make_wp_image.mjs $DATE` で作り、Read で見る（rules/wordpress.md「記事の途中のイラスト」。作れないときは image なしで進む） → `python3 scripts/check_wp.py $DATE` が OK になるまで直す → `node scripts/render_check.mjs $DATE wp` の画像を Read で見る。どうしても OK にならないときは wp/$DATE/ を消してアメブロだけで進む
8-3. 美容アイテムnote用を作る（rules/item_note.md を読む）。アメブロと同じ中身・同じ順番・同じ商品で、文章だけ書き直して（rules/daily_plan.md「0.」）inote/$DATE/article.txt と meta.json に書く → `node scripts/make_inote_images.mjs $DATE` → 画像2枚を Read で見る → `python3 scripts/check_inote.py $DATE` が OK になるまで直す。どうしても OK にならないときは inote/$DATE/ を消して、ほかの2本だけで進む
9. `python3 scripts/build_copy_page.py` で copy/index.html（アメブロ）・copy/wordpress.html・copy/inote.html を作り直す
10. コミットして main に push する（force push・rebase・amend はしない。拒否されたら `git pull --no-rebase origin main` してから再 push。ネットワークエラーは 2・4・8・16秒待って最大4回）
11. コピー用ページを**3つとも**更新する（2026-12-29 本人の指示。Artifacts の一覧にアメブロ・ワードプレス・美容note が別々に並ぶ）。data/copy_page.json のそれぞれの url を Artifact の read で読み、次のファイルをその url に publish する（新しい url を作らない・タイトルを変えない）
    - `url` ← copy/index.html ／ `wordpress_url` ← copy/wordpress.html ／ `inote_url` ← copy/inote.html
    - その日の記事が既にそろっていて作らなかった日も、ページの一番上が今日の日付でなければ更新する。1つ失敗しても残りは続け、どれが失敗したかを報告する
12. 報告の最初に、check_live.py の「要確認」を1行ずつ書く（どの記事の何が抜けているか・公開ページのURL。無ければ書かない）。origin/main に posts/$DATE/article.html と meta.json があることを確認できたときだけ「成功」と報告する（WordPress版は wp/$DATE/article.html、美容note用は inote/$DATE/article.txt も確認し、それぞれタイトルと「成功／失敗」を続けて書く。タイトル・記事の型・テーマ・使った商品と商品名を置いた回数・コピー用ページ3つのURL。商品が無かったときは「追加が必要な商品」も。url が空の商品を使ったときは「Ameba Pick のリンク確認が必要」も。商品の情報で新しく分かったこと・確認できなかったことも1行で。facts_level が「名前から分かる種類だけ」の商品を使ったときは「特徴が未確認の商品」も）

## 失敗したとき
- 途中で止まったら logs/failures.md に「日付・止まった手順・理由」を追記して push し、「失敗」と報告する
- main に push できなかったときだけ daily/$DATE ブランチに push する

## テーマの選び方
- **曜日の企画（rules/daily_plan.md）が先。** `python3 scripts/pick_plan.py` の「○」のテーマから、いちばん読みたくなるものを選ぶ。3つ（アメブロ・WordPress・美容note）は同じテーマで書く
- 同じ話題は直近7本で使わない。同じ話の流れは直近4本で使わない（check_post.py で NG）
- 過去記事と同じ悩み・同じ結論にしない。似たタイトルを公開済みと出たら、別の問いにする（rules/ai_affiliate.md「4.」）
- data/theme_pool.md・data/season_calendar.md・scripts/pick_theme.py は前のやり方。書く話の材料として見るだけにする
- data/performance.csv にクリック・収益の記録があれば、反応の良かった企画と商品の組み合わせを優先する（同じ記事の焼き直しにはしない）
- テーマが少ない企画があれば（pick_plan.py が「追加が必要」と出したとき）、rules/daily_plan.md「テーマが足りないとき」のとおり足す
