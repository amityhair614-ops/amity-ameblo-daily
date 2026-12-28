// 題名の下に入れるアイキャッチ画像を作る（文字だけ・淡い色の枠。2026-12-28 本人が選んだ形。外部サービスは使わない）。
// 使い方: node scripts/make_eyecatch.mjs YYYY-MM-DD  → posts/YYYY-MM-DD/eyecatch.jpg（1080×567の2倍で保存）
// meta.json の eyecatch: {"main":["1行目","2行目"],"sub":["小さい行"]}  main は1〜3行、sub は1〜2行（1行につながって入る）
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const date = process.argv[2];
if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) { console.log('使い方: node scripts/make_eyecatch.mjs YYYY-MM-DD'); process.exit(2); }
const dir = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'posts', date);
const e = JSON.parse(readFileSync(path.join(dir, 'meta.json'), 'utf8')).eyecatch;
if (!e?.main?.length) { console.log('NG: meta.json に eyecatch.main がない'); process.exit(1); }

// 日替わりの色 [枠, 大きい文字, 細い線と小さい文字]
const COLORS = [
  ['#e0d1c2', '#5a4a40', '#a9785e'],   // ベージュ
  ['#d3dacb', '#46513f', '#73865f'],   // セージ
  ['#ecd5d2', '#5e4645', '#b0726e'],   // くすみピンク
  ['#d0d9df', '#414e58', '#64808f'],   // ブルーグレー
  ['#dcd3e0', '#51485a', '#86739a'],   // ラベンダーグレー
];
const [frame, ink, accent] = COLORS[Math.floor(Date.parse(date) / 864e5 + 4) % COLORS.length];
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const GAP = .08;   // 文字の間
const width = t => [...t].reduce((a, c) => a + (/[ -~]/.test(c) ? .6 : 1) + GAP, 0);
const fit = (t, max, w) => Math.min(max, w / width(t));
// 文字の間のぶん右へずれるので、半分だけ戻して真ん中にそろえる
const text = (y, s, c, t) => `<text x="${540 + s * GAP / 2}" y="${y}" font-size="${s}" fill="${c}" letter-spacing="${s * GAP}">${esc(t)}</text>`;

const main = e.main.slice(0, 3), sub = (e.sub || []).slice(0, 2).join('');
const sizes = main.map((t, i) => fit(t, [[84], [78, 68], [57, 57, 57]][main.length - 1][i], 800));
const step = main.length === 3 ? 19 : 34;
const height = sizes.reduce((a, s) => a + s, 0) + step * (main.length - 1);
let y = (sub ? 312 : 280) - height / 2, body = '';
sizes.forEach((s, i) => { y += s; body += text(y - s * .12, s, ink, main[i]); y += step; });
const head = sub ? text(140, fit(sub, 25, 800), accent, sub) + `<path d="M518 166H562" stroke="${accent}" stroke-width="2"/>` : '';

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="567" font-family="'IPAPGothic','IPAexGothic','Hiragino Sans',sans-serif" text-anchor="middle">
<rect width="1080" height="567" fill="${frame}"/><rect x="64" y="56" width="952" height="455" fill="#fffdfa"/><rect x="80" y="72" width="920" height="423" fill="none" stroke="${accent}" stroke-width="1.2"/>
${head}${body}${text(466, 20, accent, 'Amity')}</svg>`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 567 }, deviceScaleFactor: 2 });
await page.setContent(`<!doctype html><meta charset="utf-8"><body style="margin:0">${svg}`);
await page.screenshot({ path: path.join(dir, 'eyecatch.jpg'), type: 'jpeg', quality: 90 });
await browser.close();
console.log('OK', path.join(dir, 'eyecatch.jpg'));
