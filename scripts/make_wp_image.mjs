// WordPress版の記事の途中に入れるイラスト1枚を作る（rules/wordpress.md「記事の途中のイラスト」）。外部サービスは使わない。
// 使い方: node scripts/make_wp_image.mjs YYYY-MM-DD → wp/日付/image.jpg（1000×563）
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const date = process.argv[2];
if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) { console.log('使い方: node scripts/make_wp_image.mjs YYYY-MM-DD'); process.exit(2); }
const dir = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'wp', date);
const im = JSON.parse(readFileSync(path.join(dir, 'meta.json'), 'utf8')).image || {};
const fail = m => { console.log('NG: ' + m); process.exit(1); };
const esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);

const day = Math.floor(Date.parse(date) / 864e5);
let seed = day % 2147483647;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
// 日ごとに色を変える [背景1, 背景2, 濃い色, うすい色, 花の色]
const [bg1, bg2, dark, light, petal] = [
  ['#fdf3ec', '#f4ebe2', '#d9ae98', '#f3e0d4', '#f2b8b0'], ['#eef5f0', '#fbeee6', '#9dbba8', '#e2ede5', '#f2b8b0'],
  ['#f8eff4', '#fdf5ec', '#c9a3b8', '#f1e1ea', '#e9b9cf'], ['#faf5e8', '#f3f1ea', '#d3b57c', '#f3e8cf', '#f3c98a'],
  ['#f1eef8', '#fbf1f0', '#aea2c8', '#e6e1f1', '#cdbfe6']][day % 5];

// ---- 髪の束（上でしばった形） ----
const HAIRS = ['#8a6248', '#9c7256', '#7a543d', '#b08a6c', '#a57c5f'];
const hairs = {
  stiff: { n: 150, end: t => t * 74 + (rnd() - .5) * 16, w: () => 0, y: () => (rnd() - .5) * 34 },
  spread: { n: 150, end: t => t * 165 + (rnd() - .5) * 30, w: () => (rnd() - .5) * 34, y: t => (rnd() - .5) * 50 - Math.abs(t) * 50 },
  smooth: { n: 190, end: t => t * 58 + (rnd() - .5) * 4, w: () => 0, y: t => (rnd() - .5) * 8 - Math.abs(t) * 16, shine: true },
  wavy: { n: 170, end: t => t * 92 + (rnd() - .5) * 10, wave: 26, y: t => (rnd() - .5) * 22 - Math.abs(t) * 14 },
  oily: { n: 170, clump: 7, end: t => t * 66, w: () => 0, y: t => -Math.abs(t) * 10 },
};
function tress(cx, kind) {
  const k = hairs[kind]; let o = '';
  for (let i = 0; i < k.n; i++) {
    const t = i / (k.n - 1) * 2 - 1, top = cx + t * 34, mid = cx + t * 78, y = 500 + k.y(t);
    let d;
    if (k.wave) {
      d = `M${top} 118C${cx + t * 60} 165 ${mid + k.wave} 185 ${mid} 235S${mid - k.wave * 2} 300 ${mid} 345S${mid + k.wave * 2} 405 ${cx + t * 85} 445S${cx + k.end(t) - k.wave} 480 ${cx + k.end(t)} ${y}`;
    } else if (k.clump) {
      const c = (Math.round((t + 1) / 2 * (k.clump - 1)) / (k.clump - 1)) * 2 - 1, e = cx + k.end(c) + (t - c) * 14;
      d = `M${top} 118C${cx + t * 50} 180 ${mid} 210 ${cx + t * 70} 280S${e} 400 ${e} ${505 - Math.abs(t - c) * 200 + k.y(c)}`;
    } else if (kind === 'spread') {
      const e = cx + k.end(t), w = k.w();
      d = `M${top} 118C${cx + t * 50} 180 ${mid} 220 ${cx + t * 88} 300S${cx + t * 125 + w} 380 ${cx + t * 140 - w} 430S${e + w} 480 ${e} ${y}`;
    } else {
      const e = cx + k.end(t);
      d = `M${top} 118C${cx + t * 50} 180 ${mid} 230 ${mid} 330S${e} 440 ${e} ${y}`;
    }
    o += `<path d="${d}" fill="none" stroke="${HAIRS[Math.floor(rnd() * 5)]}" stroke-width="${2.2 + rnd() * 2.2}" stroke-linecap="round" opacity=".92"/>`;
  }
  if (k.shine) o += `<path d="M${cx - 70} 262Q${cx} 292 ${cx + 70} 262L${cx + 72} 292Q${cx} 324 ${cx - 72} 292Z" fill="#fff" opacity=".28"/>`;
  return o + `<rect x="${cx - 42}" y="98" width="84" height="30" rx="15" fill="${dark}"/><rect x="${cx - 32}" y="104" width="48" height="6" rx="3" fill="#fff" opacity=".5"/>`;
}

// ---- 商品の雰囲気（実際の商品の絵ではない。ロゴ・商品名は入れない） ----
const label = (x, y, w, h) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="#fff" opacity=".8"/><path d="M${x + w / 2} ${y + h * .2}c${h * .15} ${h * .22} ${h * .22} ${h * .32} ${h * .22} ${h * .42}a${h * .22} ${h * .22} 0 0 1-${h * .44} 0c0-${h * .1} ${h * .07}-${h * .2} ${h * .22}-${h * .42}Z" fill="${dark}"/>`;
const tilt = (deg, s) => `<g transform="rotate(${deg} 600 340)">${s}</g>`;
const items = {
  pump: () => `<rect x="500" y="250" width="200" height="335" rx="38" fill="url(#b)"/><rect x="555" y="205" width="90" height="50" rx="8" fill="${dark}"/><rect x="590" y="150" width="20" height="60" fill="${light}"/><path d="M548 128H640a14 14 0 0 1 14 14v16H520a8 8 0 0 1-6-14C522 134 534 128 548 128Z" fill="${dark}"/><rect x="518" y="285" width="10" height="260" rx="5" fill="#fff" opacity=".8"/>${label(535, 360, 130, 120)}`,
  oil: () => `<rect x="505" y="265" width="190" height="320" rx="26" fill="#fff" opacity=".75"/><path d="M517 350H683V555a18 18 0 0 1-18 18H535a18 18 0 0 1-18-18Z" fill="#f2cf8d" opacity=".85"/><rect x="505" y="265" width="190" height="320" rx="26" fill="none" stroke="${dark}" stroke-width="4"/><rect x="560" y="225" width="80" height="42" fill="${light}"/><rect x="545" y="140" width="110" height="92" rx="12" fill="${dark}"/>${label(540, 400, 120, 110)}`,
  mist: () => `<rect x="515" y="280" width="170" height="305" rx="34" fill="url(#b)"/><rect x="560" y="225" width="80" height="58" rx="8" fill="${light}"/><path d="M545 150H640a16 16 0 0 1 16 16v62H560V200H545Z" fill="${dark}"/>${[[490, 150], [455, 125], [450, 175], [415, 150], [405, 105], [402, 195], [370, 130], [365, 172]].map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${9 - i * .6}" fill="#9cc7d8" opacity=".75"/>`).join('')}${label(542, 375, 116, 110)}`,
  tube: () => `<path d="M505 130H695L672 500H528Z" fill="url(#b)"/><rect x="500" y="108" width="200" height="30" rx="5" fill="${light}"/><path d="M515 114v18M540 114v18M565 114v18M590 114v18M615 114v18M640 114v18M665 114v18M685 114v18" stroke="${dark}" stroke-width="3"/><rect x="532" y="500" width="136" height="85" rx="12" fill="${dark}"/>${label(543, 250, 114, 120)}`,
  jar: () => `<rect x="440" y="370" width="320" height="215" rx="34" fill="url(#b)"/><rect x="430" y="300" width="340" height="80" rx="16" fill="${dark}"/><rect x="448" y="314" width="200" height="9" rx="4" fill="#fff" opacity=".5"/>${label(535, 420, 130, 120)}`,
  dryer: () => `<path d="M560 330h105l26 235a18 18 0 0 1-18 20H602a18 18 0 0 1-18-16Z" fill="${dark}"/><rect x="600" y="420" width="42" height="74" rx="12" fill="#fff" opacity=".7"/><circle cx="655" cy="265" r="112" fill="url(#b)"/><path d="M430 200H655V330H430Z" fill="url(#c)"/><rect x="400" y="188" width="42" height="154" rx="10" fill="${dark}"/><circle cx="660" cy="265" r="56" fill="${dark}" opacity=".55"/><circle cx="660" cy="265" r="34" fill="${light}"/>${[215, 265, 315].map(y => `<path d="M370 ${y}q-22-16-44 0t-44 0t-44 0" fill="none" stroke="#9cc7d8" stroke-width="7" stroke-linecap="round"/>`).join('')}`,
  iron: () => tilt(24, [-8, 8].map(a => `<g transform="rotate(${a} 600 585)"><rect x="578" y="270" width="44" height="320" rx="20" fill="${a < 0 ? 'url(#b)' : dark}"/><rect x="582" y="75" width="36" height="215" rx="12" fill="${a < 0 ? light : dark}"/><rect x="${a < 0 ? 610 : 578}" y="85" width="12" height="190" rx="4" fill="#a99a90"/></g>`).join('') + `<circle cx="600" cy="560" r="10" fill="#fff" opacity=".8"/>`),
  brush: () => tilt(28, `<rect x="575" y="330" width="50" height="265" rx="25" fill="${dark}"/><ellipse cx="600" cy="220" rx="98" ry="142" fill="${dark}"/><ellipse cx="600" cy="220" rx="78" ry="120" fill="#fffaf5"/>${Array.from({ length: 45 }, (_, i) => [600 + (i % 5 - 2) * 28, 125 + Math.floor(i / 5) * 24]).filter(([x, y]) => ((x - 600) / 70) ** 2 + ((y - 220) / 108) ** 2 < 1).map(([x, y]) => `<circle cx="${x}" cy="${y}" r="6" fill="#a98d7c"/>`).join('')}`),
  scalpbrush: () => `<path d="M560 330C560 250 520 235 520 190a80 62 0 0 1 160 0c0 45-40 60-40 140Z" fill="${dark}"/><path d="M430 420a170 105 0 0 1 340 0Z" fill="url(#b)"/><rect x="420" y="412" width="360" height="34" rx="17" fill="${dark}"/>${Array.from({ length: 11 }, (_, i) => `<path d="M${436 + i * 31} 446h20l-6 ${100 - Math.abs(i - 5) * 6}a4 4 0 0 1-8 0Z" fill="${light}" stroke="${dark}" stroke-width="2"/>`).join('')}`,
  comb: () => tilt(-18, `<rect x="350" y="250" width="500" height="62" rx="28" fill="${dark}"/>${Array.from({ length: 24 }, (_, i) => `<rect x="${372 + i * 19.4}" y="300" width="9" height="${i % 23 ? 135 : 142}" rx="4.5" fill="${dark}"/>`).join('')}<rect x="380" y="264" width="300" height="9" rx="4" fill="#fff" opacity=".5"/>`),
  towel: () => [[470, 0], [385, 1], [300, 2]].map(([y, i]) => `<rect x="${410 + i * 12}" y="${y}" width="${380 - i * 24}" height="${i ? 82 : 112}" rx="38" fill="${[dark, '#fffaf5', light][i]}" stroke="${dark}" stroke-width="3"/><path d="M${445 + i * 12} ${y + 56}H${755 - i * 12}" stroke="${i ? dark : '#fff'}" stroke-width="4" opacity=".5" stroke-dasharray="10 9"/>`).join(''),
};
const flower = (x, y, s, c) => `<g transform="translate(${x} ${y}) scale(${s})">${[0, 72, 144, 216, 288].map(a => `<ellipse cy="-30" rx="20" ry="30" fill="${c}" transform="rotate(${a})"/>`).join('')}<circle r="13" fill="#f0c56f"/></g>`;
const leaf = (x, y, r, s) => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})"><path d="M0 0C30-40 30-90 0-130C-30-90-30-40 0 0Z" fill="#a9c4ae"/><path d="M0 0V-112" stroke="#8aa991" stroke-width="3"/></g>`;
const drop = (x, y, s) => `<path transform="translate(${x} ${y}) scale(${s})" d="M0-40c18 26 26 38 26 50a26 26 0 0 1-52 0c0-12 8-24 26-50Z" fill="#a9d0de" opacity=".85"/>`;
const leaves = leaf(385, 585, -48, 1.2) + leaf(365, 590, -78, 1.1) + leaf(835, 585, 46, 1.2) + leaf(850, 590, 76, 1.1);
const accents = {
  flower: leaves + flower(320, 555, 1.1, petal) + flower(255, 578, .7, '#fbe3da') + flower(905, 568, .8, petal),
  leaf: leaves + leaf(330, 590, -60, .8) + leaf(890, 590, 60, .8),
  water: drop(300, 520, 1.4) + drop(235, 560, .9) + drop(900, 530, 1.3) + drop(965, 565, .8),
};

let art;
if (im.type === 'hair') {
  if (im.hairs?.length !== 2 || im.hairs.some(x => !hairs[x.kind] || !x.label)) fail(`image.hairs は2つ。kind は ${Object.keys(hairs).join('|')}、label は絵の下の文字`);
  art = im.hairs.map((x, i) => { const cx = 330 + i * 540; return `<circle cx="${cx}" cy="315" r="250" fill="#fff" opacity=".6"/>${tress(cx, x.kind)}<text class="t" x="${cx}" y="632" font-size="44">${esc(x.label)}</text>`; }).join('');
} else if (im.type === 'item') {
  if (!items[im.item] || !accents[im.accent || 'leaf']) fail(`image.item は ${Object.keys(items).join('|')}、accent は ${Object.keys(accents).join('|')}`);
  art = `<circle cx="600" cy="320" r="270" fill="#fff" opacity=".6"/><ellipse cx="600" cy="590" rx="400" ry="24" fill="#d9c7b8" opacity=".45"/>${accents[im.accent || 'leaf']}${items[im.item]()}`;
} else fail('meta.json の image.type は hair か item');

const stops = `<stop offset="0" stop-color="${light}"/><stop offset=".35" stop-color="#fffdfa"/><stop offset="1" stop-color="${light}"/>`;
const svg = `<svg width="1000" height="563" viewBox="0 0 1200 675" preserveAspectRatio="xMidYMid slice" style="display:block"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${bg1}"/><stop offset="1" stop-color="${bg2}"/></linearGradient><linearGradient id="b" x1="0" x2="1">${stops}</linearGradient><linearGradient id="c" x1="0" y1="0" x2="0" y2="1">${stops}</linearGradient></defs><rect width="1200" height="675" fill="url(#g)"/>${art}</svg>`;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1000, height: 563 } });
await page.setContent(`<!doctype html><meta charset="utf-8"><style>body{margin:0}.t{font-family:'Hiragino Maru Gothic ProN','Kosugi Maru','IPAPGothic',sans-serif;fill:#6b5a50;stroke:#6b5a50;stroke-width:.8;text-anchor:middle}</style>${svg}`);
// 文字がとなりの絵にかからないよう、長いときは自動で小さくする
await page.evaluate(() => { for (const el of document.querySelectorAll('.t')) { let s = 44; while (el.getComputedTextLength() > 500 && s > 20) el.setAttribute('font-size', s -= 2); } });
await page.screenshot({ path: path.join(dir, 'image.jpg'), type: 'jpeg', quality: 80 });
await browser.close();
console.log('OK', path.join(dir, 'image.jpg'));
