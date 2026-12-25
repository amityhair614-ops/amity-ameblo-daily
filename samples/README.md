# 見本の追加方法

- `samples/html/` … ChatGPTで作ったアメブロ用HTMLの見本。1ファイル1本（例: `2025-06-shampoo.html`）
- `samples/articles/` … 参考にするアメブロ記事の本文（URL・タイトル・本文。例: `01.md`）

追加したら次の毎日の作成から自動で参考にします（CLAUDE.md の手順2）。
装飾のルールそのものを変えたいときは `rules/html_style.md` と `templates/components.html` を直します。

- `samples/new-format/` … 2026-12-25 からの新しい形（今回の記事の大事なポイント・合う人／合わない人・あわせて読みたい）の見本。基準は `rules/ai_affiliate.md`。形だけを参考にし、同じ見出し・同じ文は使わない。まだ公開していない記事なので、同じテーマは毎日の記事で書かない
