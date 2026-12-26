# 季節のおすすめアイテム記事カレンダー（2026-11-27 追加。本人の指示）

本人の声：「季節ごとにすすめたいアイテムを紹介する。髪の乾燥で、流れでリケラエマルジョンを進めるブログみたいな。忘年会シーズンだからシャンプー面倒、やらなくても良い？やらないなら気をつけたいこと、で朝のリセットするシャンプーについてなど。時期、季節に合わせて」

- 1行1記事：「月｜カテゴリ｜メインキーワード｜悩みと話の流れ｜すすめる商品の候補 id（; 区切り）」
- 候補の中から、最近紹介していない商品を1つ（多くて2つ）選ぶ（pick_theme.py が「今回すすめる」を出す。rules/article_types.md「6. 商品のローテーション」）。候補が1つの行は本人の指定
- 記事の型は「季節・行事」（rules/article_types.md）。**その時期の悩み → 家でできること → その流れでおすすめアイテム**の順に書く
- 月の欄は書いてよい月（2〜3週間前から書けるよう、前の月の後半から使ってよい）。pick_theme.py が今月と来月の行を上位に出す
- 商品は data/affiliate_links.json の登録内容（facts・fits・not_claims）の範囲だけで紹介する。効能・使用感・価格は作らない
- 使ったかどうかは theme_history.csv の main_keyword で判定する。毎年同じ時期に使うときは、キーワードと切り口を変えた行を足す

2026-12-25 に1〜11月の行を足した（本人の指示：全部の商品を時期に合わせて回す）。商品がどの月に合うかは、この表の月で決める。

## 12月
12｜シャンプー｜忘年会 シャンプー しない｜飲み会で遅く帰った夜はシャンプーしなくても大丈夫？→ 1晩くらいなら大きな問題になりにくいが、たばこ・食べ物のにおい・汗とスタイリング剤が残ったまま寝る点に気をつける（枕カバー・髪をまとめて寝る・寝る前に水気のない手ぐし）→ 洗えない夜はドライシャンプーでベタつきを抑える → 翌朝は予洗いを長めにして頭皮から洗う朝のリセットシャンプーと、根元から乾かして出かける順番 → 毎晩続けない・頭皮がかゆい赤いときは皮膚科｜diane-dry-shampoo-rakuten;notto-shampoo-rakuten
12｜ダメージ｜冬 髪 乾燥 パサパサ｜暖房の部屋と外の冷たい空気で、冬は毛先がパサついて広がりやすい → お風呂上がりにすぐ乾かす・熱いお湯で洗わない・毛先を乾かしすぎない → 乾かす前に乳液タイプの洗い流さないトリートメントを中間から毛先へ（リケラ エマルジョンの使い方の流れで）→ べたつくときは少量から・傷んだ毛先は元には戻らない点とカットの目安｜rekera-emulsion-amazon
12｜スタイリング｜忘年会 まとめ髪 崩れない｜夜まで崩れないまとめ髪と当日の準備 → 結ぶ前の準備・夕方の直し方 → 毛先をまとめるバーム（11/16 のまとめ髪の崩れ・11/26 のバームの付け方とは別に、忘年会の当日の流れに絞る）｜loa-the-balm;link-original-hair-balm-997;refa-heart-brush
12｜美容室｜年末 美容室 いつ行く｜年末年始に向けて美容室に行く時期と予約の目安 → 年末は混みやすいので早めの相談（LINE）→ 美容室のあと家で形を保つオイル｜napla-n-polish-oil;1dk-hair-oil;track-oil-earl-grey
12｜ギフト｜クリスマス プレゼント ヘアケア 美容師｜家族や友達に贈るヘアケアで外しにくいもの（髪質を選びにくいブラシ・コーム、香りで選ぶオイル）→ 相手の髪の長さと毎日の使い方から選ぶ → 苦手なこと（髪質で合う合わないがあるもの）｜refa-heart-brush;refa-ion-care-brush-premium;lovechrome-pg-tsuki-premium;sinn-purete-multi-benefit-oil;track-oil-earl-grey
12｜白髪｜年末年始 白髪 根元 帰省｜帰省や集まりの前に根元の白髪が気になる → 美容室の予約が取れないときの分け目とつむじの見せ方 → 美容室と美容室の間をつなぐカラートリートメント（11/27 のショートの白髪とは別に、年末年始の予定の前に絞る）｜lpurupuru-color-treatment
12｜ドライヤー｜ドライヤー 買い替え 年末 選び方｜年末の大掃除や初売りで買いかえを考える → 今のドライヤーで困っていること別の選び方（重さ・乾く時間・温度）→ 苦手なこと｜refa-beautech-dryer-se;chemistry-dryer;magnet-dryer-zero-plus-rakuten

## 1月
1｜ダメージ｜冬 毛先 静電気 パサつき 対策｜乾燥がいちばん強い時期の毛先のパサつきと広がり（11/15 の静電気とは別に、乾かす前と朝の仕上げの2回のケアに絞る）→ 乳液タイプの洗い流さないトリートメント｜rekera-emulsion-amazon;loa-emulsion;refa-ail-brush
1｜頭皮｜冬 頭皮 乾燥 かゆい｜暖房と乾燥での頭皮のつっぱり・かゆみ → 洗い方とお湯の温度 → 頭皮用ミスト（10/29 のフケ・11/10 のかゆみとは別に、冬の暖房の部屋で過ごす日に絞る）｜careness-scalp-mist-rakuten;adenovital-advanced;hairtime-ses-107d-plus-cura
1｜くせ毛｜マフラー 髪 うねる ボブ｜マフラーを外すと毛先がはねる・うねる → 巻く前の髪のまとめ方と外したあとの直し方 → 少量ずつなじませるクリーム｜olaplex-no6;loa-care-oil
1｜スタイリング｜成人式 髪 準備 前日｜成人式の前日と当日の朝に家族ができる髪の準備 → 洗う時間・つけすぎない → 持ち歩きのお直し｜refa-heart-brush;lovechrome-pg-tsuki-premium
1｜トリートメント｜冬 ヘアオイル 乾かす前 量｜乾燥の時期は乾かす前と仕上げのどちらで足すか → つける場所と量 → オイル｜kerastase-huile-chronologiste;sinn-purete-multi-benefit-oil
1｜シャンプー｜冬 シャンプー つっぱる｜寒い時期に洗ったあと頭皮がつっぱる → お湯の温度とすすぎ → シャンプーの選び直し｜careness-terracare-shampoo-treatment-1000;scalp-d-medicated-shampoo;notto-shampoo-rakuten
1｜ドライヤー｜冬 髪 乾かない 寒い 洗面所｜寒い洗面所で髪がなかなか乾かない → タオルと乾かす場所・順番 → 軽いドライヤー｜chemistry-dryer;refa-beautech-dryer-se;magnet-dryer-zero-plus-rakuten

## 2月
2｜頭皮｜頭皮 乾燥 ニット帽 蒸れ｜帽子やマフラーで蒸れたあと乾燥する冬の頭皮 → 帰ってからのケア → 頭皮用ミスト｜careness-scalp-mist-rakuten;uka-scalp-brush-kenzan;s-heart-s-scalp-brush
2｜スタイリング｜卒業式 入学式 髪型 ママ｜式に出るときの髪の準備と前日の過ごし方 → まとめ髪の毛先を整えるバーム｜loa-the-balm;link-original-hair-balm-997
2｜トリートメント｜冬 細い髪 トリートメント 重い｜乾燥対策を足したら細い髪がぺたんとする → 量と場所を変える → 泡・ミスト｜lucicare-treatment-foam;wella-ultime-repair-mist
2｜スタイリング｜ニット帽 前髪 つぶれる｜帽子を脱ぐと前髪がつぶれる → かぶる前の乾かし方と脱いだあとの直し方 → 持ち歩きのブラシ・コーム｜refa-heart-brush;lovechrome-k24gp-tsuki-gold
2｜ダメージ｜冬 毛先 ツヤ ない｜冬の終わりに毛先のツヤが見えにくい → とかし方と仕上げの量 → 仕上げのオイル｜loa-oil;1dk-hair-oil;track-oil-earl-grey;tsururincho-shampoo-treatment
2｜白髪｜卒業式 前 白髪 根元｜式の前に根元の白髪が気になる → 美容室へ行く時期の目安と間のつなぎ方 → カラートリートメント｜lpurupuru-color-treatment

## 3月
3｜ドライヤー｜新生活 朝 髪 時短｜新しい生活で朝の時間が足りない → 夜のうちに乾かしきる・朝は根元だけ直す → 軽くて早く乾くドライヤー｜magnet-dryer-zero-plus-rakuten;refa-beautech-dryer-se;chemistry-dryer
3｜頭皮｜春 頭皮 紫外線 対策｜春から強くなる紫外線と頭皮・分け目 → 分け目を変える・帽子 → 頭皮用ミスト（日焼け止めの代わりにはならない点も）｜loa-uv-care-spray;careness-scalp-mist-rakuten
3｜頭皮｜花粉 時期 頭皮 かゆい｜花粉の時期に頭皮がむずむずする → 帰ってからの落とし方・こすらない洗い方（続くときは皮膚科）→ 頭皮用ブラシ｜uka-scalp-brush-kenzan;refa-ion-care-brush-premium;s-heart-s-scalp-brush
3｜スタイリング｜春 風 髪 ボサボサ｜風の強い日に髪が乱れる → 出かける前の仕上げ → バーム｜loa-the-balm;link-original-hair-balm-997
3｜美容室｜新生活 前 美容室 いつ｜新生活の前に髪を切る時期と伝え方 → 自分で整えやすい長さの相談 → 仕上げのオイル｜napla-n-polish-oil;track-oil-earl-grey

## 4月
4｜スタイリング｜新生活 髪型 まとまらない 朝｜新しい職場・学校で朝のセットに時間をかけられない → 少ない手順の仕上げ → オイル｜napla-n-polish-oil;1dk-hair-oil;loretta-hard-jelly
4｜ダメージ｜春 カラー 退色 紫外線｜カラーの色が早く抜ける季節の理由 → 洗い方・乾かし方 → 洗い流さないトリートメント｜rekera-emulsion-amazon;wella-ultime-repair-mist;loa-uv-care-spray
4｜ショート｜新生活 ショート 朝 セット 短い時間｜ショートの朝のセットを短くする → 夜の乾かし方と朝の直し方 → スタイリング剤｜loretta-hard-jelly;napla-n-polish-oil
4｜スタイリング｜新生活 持ち歩き ヘアブラシ｜職場や学校で髪を直す場面 → 持ち歩くものの選び方 → コンパクトなブラシ｜refa-heart-brush;lovechrome-pg-tsuki-premium
4｜頭皮｜春 頭皮 べたつく 乾燥｜暖かくなってべたつくのに乾燥もする → 洗い方と洗ったあと → 頭皮用のケア｜hairtime-ses-107d-plus-cura;careness-scalp-mist-rakuten

## 5月
5｜シャンプー｜汗 頭皮 べたつく 春夏｜汗をかき始める時期の夕方のべたつき → 洗い方とすすぎ → 毎日のシャンプーの見直し｜careness-terracare-shampoo-treatment-1000;scalp-d-medicated-shampoo;sublimic-adenovital
5｜頭皮｜分け目 日焼け止め 髪 スプレー｜運動会や外の用事で分け目が焼ける → 帽子・分け目を変える・つけ直し → UVスプレー｜loa-uv-care-spray
5｜くせ毛｜雨の日 髪 うねる 朝｜梅雨の前から雨の日のうねりが気になる → 乾かしきる・触らない → クリーム・乳液｜olaplex-no6;loa-emulsion
5｜ギフト｜母の日 プレゼント ヘアケア｜母の日に贈るヘアケアの選び方 → 相手の毎日の使い方から選ぶ → 苦手なこと｜refa-ail-brush;refa-ion-care-brush-premium;lovechrome-k24gp-tsuki-gold

## 6月
6｜くせ毛｜梅雨 髪 広がる 対策｜湿気でうねる・広がる → 乾かしきる・乾かす前のひと手間 → 乳液タイプの洗い流さないトリートメントと仕上げのオイル｜rekera-emulsion-amazon;napla-n-polish-oil;olaplex-no6;lucicare-treatment-foam
6｜スタイリング｜梅雨 前髪 べたつく｜湿気で前髪が束になる → つける場所と量を減らす・洗えない日の直し方 → ドライシャンプー｜diane-dry-shampoo-rakuten
6｜頭皮｜梅雨 頭皮 生乾き におい｜乾きにくい時期の頭皮のにおい → 乾かす順番と時間 → ドライヤー・頭皮用ブラシ｜magnet-dryer-zero-plus-rakuten;chemistry-dryer;s-heart-s-scalp-brush
6｜スタイリング｜梅雨 くせ毛 生かす｜湿気の日はくせを生かして動きにする → 乾かし方とつけ方 → ワックス・ジェル｜retouch-wax-wave;loretta-hard-jelly

## 7月
7｜頭皮｜夏 頭皮 におい 汗｜汗のにおいと夏の頭皮 → 洗い方と乾かし残し → シャンプーの見直し（11/18 のにおいとは別に、夏の汗の日に絞る）｜careness-terracare-shampoo-treatment-1000;scalp-d-medicated-shampoo;uka-scalp-brush-kenzan
7｜スタイリング｜夏祭り まとめ髪 崩れない 汗｜汗をかいても崩れにくいまとめ髪 → バーム｜loa-the-balm;link-original-hair-balm-997;imabari-towel-hairband
7｜ダメージ｜プール 海 髪 きしむ｜プールや海のあとに髪がきしむ → すぐ流す・こすらない → 洗い流さないトリートメント｜wella-ultime-repair-mist;loa-care-oil;olaplex-no6
7｜頭皮｜夏 帽子 頭皮 蒸れる｜帽子の中が蒸れる → 休ませ方と帰ってからの洗い方 → 頭皮用のケア｜hairtime-ses-107d-plus-cura;refa-ion-care-brush-premium
7｜スタイリング｜夏 ドライシャンプー 外出先｜汗をかいた日の外出先での直し方 → 使う場所と量 → ドライシャンプー｜diane-dry-shampoo-rakuten

## 8月
8｜ドライヤー｜夏 ドライヤー 暑い 早く乾かす｜暑くてドライヤーがつらい → 乾かす時間を短くする順番と冷風 → 軽くて早く乾くドライヤー｜magnet-dryer-zero-amazon-white;refa-beautech-dryer-se;chemistry-dryer
8｜ダメージ｜夏 髪 紫外線 ダメージ｜海やプールのあと・紫外線で毛先がきしむ → 帰ってからのケア → 洗い流さないトリートメント｜rekera-emulsion-amazon;olaplex-no6;loa-uv-care-spray;wella-ultime-repair-mist
8｜スタイリング｜汗 前髪 崩れる 夏｜汗で前髪がくずれる → 朝の準備と外での直し方 → 前髪を上げるもの・ブラシ｜pokemon-hairband;imabari-towel-hairband;refa-heart-brush
8｜白髪｜夏 白髪染め 色落ち｜汗と紫外線の時期に根元と色が気になる → 洗い方と美容室の間隔 → カラートリートメント｜lpurupuru-color-treatment

## 9月
9｜頭皮｜秋 抜け毛 多い｜秋に抜け毛が増えたように感じる理由 → 頭皮のケアと受診の目安 → 頭皮用ミスト（髪が生える・抜け毛が止まるわけではない点を必ず）｜careness-scalp-mist-rakuten;adenovital-advanced;sublimic-adenovital;hairtime-ses-107d-plus-cura
9｜ボリューム｜秋 髪 ぺたんこ 根元｜夏のあと根元がつぶれて見える → 洗い方と乾かす向き → ボリュームがほしい髪向けのシャンプー｜sublimic-adenovital
9｜スタイリング｜運動会 髪型 ママ 崩れない｜外で過ごす日のまとめ髪 → 結ぶ前の準備と直し方 → バーム・UVスプレー｜link-original-hair-balm-997;loa-uv-care-spray;loa-the-balm
9｜くせ毛｜秋 台風 湿気 髪｜雨と湿気が続く時期の広がり → 乾かし方 → 乳液タイプ｜rekera-emulsion-amazon;loa-emulsion

## 10月
10｜ダメージ｜秋 髪 パサつき 夏のダメージ｜夏のダメージが秋に出てくる毛先のパサつき → カットの目安と家のケア → 洗い流さないトリートメント｜rekera-emulsion-amazon;kerastase-huile-chronologiste;olaplex-no6;loa-care-oil
10｜スタイリング｜秋 ヘアオイル 香り 重め｜空気が乾きはじめたら仕上げをどう変えるか → 量とつける場所 → オイル｜loa-oil;track-oil-earl-grey;sinn-purete-multi-benefit-oil
10｜頭皮｜秋 頭皮用エッセンス いつから｜夏の終わりから頭皮がつっぱりはじめる → 洗い方を季節で変える・足す時期の目安（かゆみが続くときは皮膚科）→ 頭皮用のケア｜adenovital-advanced;careness-scalp-mist-rakuten;hairtime-ses-107d-plus-cura
10｜美容室｜七五三 髪型 ママ｜七五三で付きそう日の髪の準備と美容室の予約時期 → まとめ髪の毛先｜loa-the-balm;1dk-hair-oil

## 11月
11｜ドライヤー｜寒い 髪 乾かさない 冬｜寒くなると乾かすのがおっくう → 早く乾かす順番 → 軽いドライヤー（11/13 の自然乾燥とは別に、寒い夜の乾かし方に絞る）｜magnet-dryer-zero-plus-rakuten;refa-beautech-dryer-se;chemistry-dryer
11｜ダメージ｜冬 アイロン ブラシ 毛先 傷む｜乾燥の季節に毎朝アイロンとブラシで毛先が傷みやすい → 温度と通し方・とかし方 → ブラシとアイロンの選び方（11/12 のアイロンの温度とは別に、冬のブラッシングに絞る）｜chemistry-straight-iron;refa-ail-brush;wella-ultime-repair-mist;lovechrome-k24gp-tsuki-gold
11｜トリートメント｜冬前 毛先 からまる｜マフラーと乾燥で毛先がからまりはじめる → とかす順番 → ブラシ・乳液｜refa-ail-brush;loa-emulsion;lovechrome-pg-tsuki-premium
11｜シャンプー｜冬 お湯 温度 シャンプー｜寒くて熱いお湯で洗いたくなる → 温度と洗う順番 → シャンプー｜notto-shampoo-rakuten;careness-terracare-shampoo-treatment-1000

## どの月でも（0 の行。季節を問わない。pick_theme.py は「選び方・比較」と同じ扱いで出す）
0｜スタイリング｜洗顔 前髪 濡れる ヘアバンド｜洗顔やメイクで前髪が濡れて朝のセットがやり直しになる → 前髪を上げる位置と濡れたときの直し方 → ヘアバンド｜imabari-towel-hairband;pokemon-hairband
0｜スタイリング｜パーマ 取れた ワックス つけ方｜パーマが取れたように見える日の乾かし方とつけ方 → パーマ用ワックス｜retouch-wax-wave
0｜ショート｜ショート ハードゼリー 使い方｜ショートの毛先の束感とキープ → つける量と順番 → ハードゼリー｜loretta-hard-jelly
0｜トリートメント｜泡 トリートメント ミスト 違い｜オイルやクリームが重く感じる細い髪 → 泡・ミストタイプの使い分け｜lucicare-treatment-foam;wella-ultime-repair-mist
0｜ダメージ｜ヘアブラシ 選び方 美容師｜からまり・とかし方・持ち歩きで選ぶブラシとコーム｜refa-ail-brush;refa-heart-brush;lovechrome-pg-tsuki-premium;lovechrome-k24gp-tsuki-gold
0｜頭皮｜頭皮ブラシ 使い方 シャンプー｜シャンプーのときに頭皮を洗いにくい → 指と頭皮用ブラシの使い分け・強くこすらない｜uka-scalp-brush-kenzan;s-heart-s-scalp-brush;refa-ion-care-brush-premium
0｜ボリューム｜髪 細い ボリューム シャンプー 選び方｜髪が細くなって根元がぺたんとする → 洗い方と乾かし方 → ボリュームがほしい髪向けのシャンプー｜sublimic-adenovital;scalp-d-medicated-shampoo
0｜トリートメント｜ヘアオイル 香り おすすめ 美容師｜香りで選びたい人に、仕上がりと髪質から選ぶポイント｜track-oil-earl-grey;sinn-purete-multi-benefit-oil;1dk-hair-oil;loa-oil
0｜くせ毛｜縮毛矯正 後 シャンプー 選び方｜縮毛矯正をかけたあと家で何を使えばいいか迷う → 洗い方と乾かし方・かけた部分と伸びた根元の違い → 熱の傷みに注目したシャンプーとトリートメント（くせがまっすぐになるものではない点も）｜tsururincho-shampoo-treatment
0｜ダメージ｜アイロン 毎日 毛先 硬い シャンプー｜毎日のアイロンで毛先が硬く感じる → アイロンの前に乾かしきる・同じ場所に何度も当てない → お風呂のケアの見直し（トリートメントは時間をおかずに流すタイプもある）｜tsururincho-shampoo-treatment
0｜メイク｜ファンデーション 前髪 つく ベタつく｜生え際のファンデーションが前髪について束になる → 先に前髪を上げる・おでこはパフに残った分だけ・前髪をおろす前に確かめる → パフでつけるファンデーション（髪と前髪の話が中心。肌への効果は書かない）｜spicare-v3-foundation
1｜メイク｜成人式 卒業式 メイク 髪 順番｜式の日の朝に髪とメイクのどちらを先にするか迷う → 美容室に確かめること・前髪を上げておく・えりにつけない → 家でするメイクの手順を少なくするファンデーション（はじめて使うものは当日ではなく前もって試す）｜spicare-v3-foundation
0｜シャンプー｜シャンプー 香り 選び方 美容師｜香りで選びたいけれど髪に合うかも気になる → 髪と頭皮の様子を先に見る・香りの系統で選ぶ・香りが苦手な家族がいる場合 → 2つの香りから選べるシャンプーとトリートメント｜careness-jewel-shampoo-treatment
2｜ギフト｜ホワイトデー お返し シャンプー 香り｜お返しにヘアケアを贈るとき香りで迷う → 相手のふだんの香りから考える・香りが苦手な人には向かない → 香りを選べるシャンプーとトリートメント｜careness-jewel-shampoo-treatment
6｜くせ毛｜梅雨 うねり シャンプー 見直し｜湿気の日に髪がうねる → 洗ったあとの乾かし方が先・お風呂のケアの見直し（まっすぐになるものではない点も）→ シャンプーとトリートメント｜careness-jewel-shampoo-treatment;tsururincho-shampoo-treatment
