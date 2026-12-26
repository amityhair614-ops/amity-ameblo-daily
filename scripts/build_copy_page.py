#!/usr/bin/env python3
"""iPhone からコピーするためのページ copy/index.html を作る。

使い方: python3 scripts/build_copy_page.py
posts/（アメブロ）と wp/（WordPress版）の新しい順に最大7本ずつ載せる。1本目が最新。
"""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = 7
IMAGE_KEEP = 3   # 画像を載せるのは新しい3本（ページを重くしないため）
PROMPT = ("横長（1200×630）のブログのアイキャッチ画像。やわらかい水彩画のイラスト。生成りと淡い緑、自然光の入る窓辺、葉の飾り。"
          "場面：{scene}。左側に余白をとり、濃い緑の明朝体で大きく「{main}」、その下に小さく「{sub}」と日本語を正確に入れる。"
          "商品のロゴや実在の商品名のラベル、実在の人物に似た顔は入れない。")

# Artifact に publish するため <!doctype>・<html>・<head>・<body> は書かない（公開時に付く）
PAGE = """<title>アメブロ記事コピー</title>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="claude:viewport-fit-sides" content="cover">
<style>
:root {{ --bg:#f6f8f6; --card:#fff; --text:#1f2a24; --sub:#5d6b63; --line:#d9e3dc; --accent:#2e7d4f; --accent-text:#fff; }}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{ --bg:#121714; --card:#1b221e; --text:#e6ece8; --sub:#9fb0a6; --line:#2c3a32; --accent:#4caf7a; --accent-text:#08140d; color-scheme:dark; }} }}
:root[data-theme="dark"] {{ --bg:#121714; --card:#1b221e; --text:#e6ece8; --sub:#9fb0a6; --line:#2c3a32; --accent:#4caf7a; --accent-text:#08140d; color-scheme:dark; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--text); font-family:-apple-system,"Hiragino Sans",sans-serif; }}
main {{ max-width:720px; margin:0 auto; padding-block:16px; padding-left:max(16px, env(safe-area-inset-left, 0px)); padding-right:max(16px, env(safe-area-inset-right, 0px)); }}
h1 {{ font-size:18px; margin:4px 0 12px; }}
select {{ width:100%; font-size:16px; padding:10px; border:1px solid var(--line); border-radius:10px; background:var(--card); color:var(--text); }}
.card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:14px; margin-top:12px; }}
.title {{ font-weight:700; font-size:16px; line-height:1.5; }}
.tabs {{ display:flex; gap:8px; margin-bottom:12px; }} .tabs button {{ margin:0; background:transparent; color:var(--accent); border:1px solid var(--accent); }} .tabs button[aria-pressed="true"] {{ background:var(--accent); color:var(--accent-text); }}
[hidden] {{ display:none !important; }}
.meta {{ color:var(--sub); font-size:13px; margin-top:4px; }}
button {{ width:100%; font-size:17px; font-weight:700; padding:14px; margin-top:10px; border:0; border-radius:12px; background:var(--accent); color:var(--accent-text); }}
button.sub {{ background:transparent; color:var(--accent); border:1px solid var(--accent); }}
textarea {{ width:100%; height:120px; font-size:12px; margin-top:10px; border:1px solid var(--line); border-radius:10px; padding:8px; background:var(--bg); color:var(--text); }}
#eye img {{ width:100%; border-radius:10px; display:block; margin-top:8px; }}
.msg {{ text-align:center; font-size:14px; min-height:20px; margin-top:8px; color:var(--accent); }}
.preview {{ background:#fff; color:#333; border-radius:10px; padding:12px; margin-top:12px; overflow-x:auto; }}
.preview p {{ margin:0; padding:0; }}
details summary {{ cursor:pointer; color:var(--sub); font-size:14px; }}
</style>
<main>
<h1>アメブロ・WordPress 記事コピー</h1>
<div class="tabs"><button id="tabA">アメブロ</button><button id="tabW">WordPress</button></div>
<select id="pick"></select>
<div class="card">
  <div class="title" id="t"></div>
  <div class="meta" id="m"></div>
  <button id="copyTitle" class="sub">タイトルをコピー</button>
  <button id="copyHtml">本文HTMLをコピー</button>
  <div class="msg" id="msg"></div>
  <textarea id="src" readonly></textarea>
</div>
<div class="card" id="descCard">
  <div class="title">検索に出る説明文</div>
  <div class="meta" id="desc"></div>
  <div class="meta">ブラウザの投稿画面で、本文の下にある「All in One SEO」の「メタディスクリプション」に貼り付けてください。</div>
  <button id="copyDesc" class="sub">説明文をコピー</button>
  <div class="msg" id="msg3"></div>
</div>
<div class="card" id="eye">
  <div class="title" id="eyeT"></div>
  <div class="meta" id="eyeM"></div>
  <img id="img" alt="アイキャッチ画像">
  <button id="copyPrompt" class="sub">画像AI用の指示文をコピー</button>
  <div class="msg" id="msg2"></div>
</div>
<div class="card">
  <details><summary>表示の確認（プレビュー）</summary><div class="preview" id="pv"></div></details>
</div>
<p class="meta" id="hint"></p>
</main>
<script>
const ALL = {posts}; let POSTS = [], KIND = 'a';
const $ = id => document.getElementById(id);
const TEXT = {{ a: ['題名の下に入れる画像', '画像を長押し →「写真に保存」。アメブロの編集画面で、題名のすぐ下に入れてください。', 'アメブロの「HTML表示」に切り替えてから貼り付けてください。'],
  w: ['', '', 'WordPressの「カスタムHTML」か「テキスト」の画面に貼り付けてください。商品のリンクは投稿時に入れてください。'] }};
function tab(k) {{
  KIND = k; POSTS = ALL.filter(p => p.kind === k); $('pick').textContent = '';
  POSTS.forEach((p, i) => {{ const o = document.createElement('option'); o.value = i; o.textContent = p.date + (i === 0 ? '（最新）' : '') + '　' + p.title; $('pick').appendChild(o); }});
  $('tabA').setAttribute('aria-pressed', k === 'a'); $('tabW').setAttribute('aria-pressed', k === 'w');
  [$('eyeT').textContent, $('eyeM').textContent, $('hint').textContent] = TEXT[k];
  if (POSTS.length) show(0); else $('t').textContent = 'まだ記事がありません';
}}
function show(i) {{ const p = POSTS[i]; $('t').textContent = p.title; $('m').textContent = p.date + '・' + p.theme; $('src').value = p.html; $('pv').innerHTML = p.html; $('msg').textContent = $('msg2').textContent = $('msg3').textContent = ''; $('descCard').hidden = !p.desc; $('desc').textContent = p.desc; $('eye').hidden = !p.image; if (p.image) $('img').src = p.image; }}
async function copy(text, label) {{
  try {{ await navigator.clipboard.writeText(text); $('msg').textContent = label + 'をコピーしました'; return; }} catch (e) {{}}
  const ta = $('src'); const keep = ta.value; ta.value = text; ta.focus(); ta.select(); ta.setSelectionRange(0, text.length);
  let ok = false; try {{ ok = document.execCommand('copy'); }} catch (e) {{}}
  ta.value = keep;
  $('msg').textContent = ok ? label + 'をコピーしました' : '自動コピーできませんでした。下の欄を長押し→「すべてを選択」→「コピー」してください';
  if (!ok) {{ ta.focus(); ta.select(); }}
}}
$('pick').onchange = e => show(+e.target.value);
$('copyHtml').onclick = () => copy(POSTS[+$('pick').value].html, '本文HTML');
$('copyTitle').onclick = () => copy(POSTS[+$('pick').value].title, 'タイトル');
$('copyPrompt').onclick = async () => {{ await copy(POSTS[+$('pick').value].prompt, '指示文'); $('msg2').textContent = $('msg').textContent; }};
$('copyDesc').onclick = async () => {{ await copy(POSTS[+$('pick').value].desc, '説明文'); $('msg3').textContent = $('msg').textContent; }};
$('tabA').onclick = () => tab('a'); $('tabW').onclick = () => tab('w');
tab('a');
</script>
"""


def load(folder, kind):
    posts, base = [], ROOT / folder
    for d in sorted(base.iterdir(), reverse=True) if base.exists() else []:
        a, m = d / "article.html", d / "meta.json"
        if a.exists() and m.exists():
            meta = json.loads(m.read_text(encoding="utf-8"))
            e, img = meta.get("eyecatch") or {}, d / "eyecatch.jpg"
            image = ""
            if kind == "a" and img.exists() and len(posts) < IMAGE_KEEP:
                image = "data:image/jpeg;base64," + base64.b64encode(img.read_bytes()).decode()
            prompt = PROMPT.format(scene=e.get("scene", ""), main=" ".join(e.get("main", [])), sub=" ".join(e.get("sub", [])))
            posts.append({"kind": kind, "desc": meta.get("description", ""), "image": image, "prompt": prompt if e else "", "date": meta["date"], "title": meta["title"], "theme": meta.get("theme") or meta.get("angle", ""),
                          "html": a.read_text(encoding="utf-8").strip()})
        if len(posts) == KEEP:
            break
    return posts


def main():
    posts = load("posts", "a") + load("wp", "w")
    data = json.dumps(posts, ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "copy/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(PAGE.format(posts=data), encoding="utf-8")
    print(f"{out} に {len(posts)} 本を書き出し")


if __name__ == "__main__":
    main()
