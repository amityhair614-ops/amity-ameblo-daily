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
// アイキャッチは文字だけで、やわらかい感じにする（2026-12-26 本人の指示）。帯・枠・イラストは入れない。
// 角の丸い文字に見えるよう、細い文字に同じ色の丸い線を重ねる
// 日ごとに色を変える [濃い色（表）, 薄い色, アイキャッチの文字の色]
const COLORS = [['#b98472', '#fdeee6', '#8a665b'], ['#6f9484', '#edf4ef', '#55705f'], ['#a07a90', '#f8eef3', '#76596a'], ['#ad8f5a', '#faf4e6', '#7a6847'], ['#9285ab', '#f3eff8', '#6b6080']];
const [dark, pale, ink] = COLORS[Math.floor(Date.parse(date) / 864e5) % COLORS.length];
const two = e.main.length > 1;
const lines = [{ text: e.small || '', y: 175, size: 38, w: .4 }, ...e.main.slice(0, 2).map((text, i) => ({ text, y: two ? 310 + i * 130 : 375, size: 88, w: 1.2 })), { text: e.band || '', y: 560, size: 38, w: .4 }];
const html = `<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;font-family:"Hiragino Sans","Noto Sans CJK JP","Noto Sans JP",sans-serif;font-weight:700;color:#2b2b2b;word-break:auto-phrase}
#eyecatch{display:block}#eyecatch text{font-family:'Hiragino Maru Gothic ProN','Kosugi Maru','IPAPGothic',sans-serif;font-weight:400;text-anchor:middle;fill:${ink};stroke:${ink};stroke-linejoin:round;stroke-linecap:round}
#table{width:1280px;padding:50px;background:#fff}table{width:100%;table-layout:fixed;border-collapse:collapse;font-size:40px}th,td{border:3px solid ${dark}44;padding:28px 22px;text-align:center;line-height:1.4;text-wrap:balance}th:first-child{width:270px}th{background:${dark};color:#fff}td:first-child{background:${pale};width:270px}</style>
<svg id="eyecatch" width="1280" height="670"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${pale}"/><stop offset=".5" stop-color="#fffdfa"/><stop offset="1" stop-color="#fdeee6"/></linearGradient></defs><rect width="1280" height="670" fill="url(#g)"/>${lines.map(l => `<text x="640" y="${l.y}" data-size="${l.size}" letter-spacing=".08em" stroke-width="${l.w}" font-size="${l.size}">${h(l.text)}</text>`).join('')}</svg>
<div id="table"><table><tr>${t.head.map(c => `<th>${h(c)}</th>`).join('')}</tr>${t.rows.map(r => `<tr>${r.map(c => `<td>${h(c)}</td>`).join('')}</tr>`).join('')}</table></div>`;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 1600 } });
await page.setContent(html);
// 文字が画像からはみ出すときは自動で小さくする
await page.evaluate(() => { for (const el of document.querySelectorAll('#eyecatch text')) { let s = +el.dataset.size; while (el.getComputedTextLength() > 1120) { s -= 2; el.setAttribute('font-size', s); } } });
for (const id of ['eyecatch', 'table']) await page.locator('#' + id).screenshot({ path: path.join(dir, id + '.png') });
await browser.close();
console.log('OK', path.join(dir, 'eyecatch.png'), path.join(dir, 'table.png'));
