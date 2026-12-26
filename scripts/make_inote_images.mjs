// 美容アイテムnote用の画像2枚を作る（rules/item_note.md）。外部サービスは使わない。
// 使い方: node scripts/make_inote_images.mjs YYYY-MM-DD → inote/日付/eyecatch.png（1280×670）と table.png（幅1280）
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const date = process.argv[2];
if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) { console.log('使い方: node scripts/make_inote_images.mjs YYYY-MM-DD'); process.exit(2); }
const dir = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'inote', date);
const { eyecatch: e, table: t } = JSON.parse(readFileSync(path.join(dir, 'meta.json'), 'utf8'));
if (!e?.main?.length || !t?.rows?.length || t.rows.some(r => r.length !== t.head.length)) { console.log('NG: meta.json の eyecatch / table が足りないか、表の列の数が合わない'); process.exit(1); }
const h = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
// 日ごとに色を変える [濃い色, 薄い色]
const COLORS = [['#8a4b3c', '#f3e4dc'], ['#3f6b5c', '#e0ece5'], ['#7a5468', '#f2e3ea'], ['#8a6a2f', '#f4ebd6'], ['#456a86', '#e1ebf2']];
const [dark, pale] = COLORS[Math.floor(Date.parse(date) / 864e5) % COLORS.length];
const html = `<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;font-family:"Hiragino Sans","Noto Sans CJK JP","Noto Sans JP",sans-serif;font-weight:700;color:#2b2b2b;word-break:auto-phrase}
#eyecatch{width:1280px;height:670px;background:${pale};display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;overflow:hidden}
#eyecatch *{white-space:nowrap}small{font-size:40px;color:${dark}}h1{font-size:96px;line-height:1.3;margin:22px 0 34px}#eyecatch p{font-size:42px;margin:0;background:${dark};color:#fff;padding:14px 44px}
#table{width:1280px;padding:50px;background:#fff}table{width:100%;border-collapse:collapse;font-size:40px}th,td{border:3px solid ${dark}44;padding:28px 22px;text-align:center;line-height:1.4}th{background:${dark};color:#fff}td:first-child{background:${pale};width:270px}</style>
<div id="eyecatch"><small>${h(e.small || '')}</small><h1>${e.main.map(h).join('<br>')}</h1>${e.band ? `<p>${h(e.band)}</p>` : ''}</div>
<div id="table"><table><tr>${t.head.map(c => `<th>${h(c)}</th>`).join('')}</tr>${t.rows.map(r => `<tr>${r.map(c => `<td>${h(c)}</td>`).join('')}</tr>`).join('')}</table></div>`;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 1600 } });
await page.setContent(html);
// 文字が画像からはみ出すときは自動で小さくする
await page.evaluate(() => { for (const el of document.querySelectorAll('#eyecatch > *')) { let s = parseFloat(getComputedStyle(el).fontSize); while (el.scrollWidth > 1180 || el.getBoundingClientRect().width > 1180) { s -= 2; el.style.fontSize = s + 'px'; } } });
for (const id of ['eyecatch', 'table']) await page.locator('#' + id).screenshot({ path: path.join(dir, id + '.png') });
await browser.close();
console.log('OK', path.join(dir, 'eyecatch.png'), path.join(dir, 'table.png'));
