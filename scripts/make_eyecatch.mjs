// 題名の下に入れるアイキャッチ画像を作る（水彩風。外部サービスは使わない）。
// 使い方: node scripts/make_eyecatch.mjs YYYY-MM-DD [wp]  → posts/（wp を付けると wp/）YYYY-MM-DD/eyecatch.jpg（1080×567）
// meta.json の eyecatch: {"main":["1行目","2行目"],"sub":["小さい行"],"hair":"bob|short|long","item":"bottles|comb|brush|dryer|shampoo","scene":"画像AI用の場面の説明"}
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const date = process.argv[2];
if (!/^\d{4}-\d{2}-\d{2}$/.test(date || '')) { console.log('使い方: node scripts/make_eyecatch.mjs YYYY-MM-DD'); process.exit(2); }
const dir = path.join(path.dirname(new URL(import.meta.url).pathname), '..', process.argv[3] === 'wp' ? 'wp' : 'posts', date);
const e = JSON.parse(readFileSync(path.join(dir, 'meta.json'), 'utf8')).eyecatch;
if (!e?.main?.length) { console.log('NG: meta.json に eyecatch.main がない'); process.exit(1); }

let seed = [...date].reduce((a, c) => a * 31 + c.charCodeAt(0) >>> 0, 7);
const rnd = (a, b) => { seed = (seed * 1664525 + 1013904223) >>> 0; return a + (b - a) * seed / 2 ** 32; };
const esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

const leaf = (x, y, r, s, c, o = .8) => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})" opacity="${o}"><path d="M0 0C9 -11 9 -27 0 -40C-9 -27 -9 -11 0 0Z" fill="${c}"/><path d="M0 0V-34" stroke="#fff" stroke-opacity=".45" stroke-width="1"/></g>`;
const greens = ['#8fb287', '#a9c49b', '#6f9c78', '#c2d3a8', '#7da98a'];
const sprig = (x, y, r, s = 1) => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})"><path d="M0 0Q10 -40 2 -92" fill="none" stroke="#7d9a74" stroke-width="2"/>${[0, 1, 2, 3].map(i => leaf(4, -14 - i * 20, i % 2 ? -52 : 52, .62, greens[i])).join('')}${leaf(2, -88, 4, .62, greens[0])}</g>`;

// 後ろ姿の髪。つむじから毛先へ細い線を重ねる
const H = { short: [348, 104, 22], bob: [388, 124, 12], long: [545, 128, -6] }[e.hair] || [388, 124, 12];
const [hem, half, tuck] = H, cx = 730, top = 92;
const outline = `M${cx} ${top}C${cx + 88} ${top} ${cx + half} ${top + 90} ${cx + half} ${top + 175}C${cx + half + 8} ${hem - 60} ${cx + half} ${hem - 20} ${cx + half - tuck} ${hem}Q${cx} ${hem + 24} ${cx - half + tuck} ${hem}C${cx - half} ${hem - 20} ${cx - half - 8} ${hem - 60} ${cx - half} ${top + 175}C${cx - half} ${top + 90} ${cx - 88} ${top} ${cx} ${top}Z`;
let strands = '';
for (let i = 0; i < 170; i++) {
  const t = rnd(-1, 1), w = half * t, c = ['#2f2320', '#5b4438', '#7a5c49', '#46342c', '#8d6d57'][i % 5];
  strands += `<path d="M${cx + t * 26} ${top + 4 + Math.abs(t) * 6}C${cx + w * .92} ${top + 12 + Math.abs(t) * 26} ${cx + w * 1.08} ${top + 130} ${cx + w * 1.03} ${hem - 90}S${cx + w * 1.0} ${hem - 14} ${cx + w * .93} ${hem + rnd(0, 16)}" fill="none" stroke="${c}" stroke-width="${rnd(.8, 2.6).toFixed(1)}" opacity="${rnd(.25, .7).toFixed(2)}"/>`;
}
const person = `<g filter="url(#w)"><path d="M${cx - 34} 330H${cx + 34}V452H${cx - 34}Z" fill="#edc9ae"/><path d="M${cx - 212} 580C${cx - 205} 478 ${cx - 120} 446 ${cx - 40} 428Q${cx} 452 ${cx + 40} 428C${cx + 120} 446 ${cx + 205} 478 ${cx + 212} 580Z" fill="#f3e8d6"/><path d="M${cx - 158} 505Q${cx - 140} 535 ${cx - 146} 580M${cx + 158} 505Q${cx + 140} 535 ${cx + 146} 580M${cx - 42} 430Q${cx} 462 ${cx + 42} 430M${cx - 46} 438Q${cx} 474 ${cx + 46} 438M${cx - 12} 500Q${cx - 6} 540 ${cx - 14} 580M${cx + 34} 520Q${cx + 40} 550 ${cx + 34} 580" fill="none" stroke="#dccab0" stroke-width="2.2"/></g>
<g filter="url(#h)"><path d="${outline}" fill="#4a372e"/><clipPath id="hc"><path d="${outline}"/></clipPath><g clip-path="url(#hc)">${strands}<ellipse cx="${cx - 4}" cy="${top + 112}" rx="${half * .82}" ry="17" fill="#d9b796" opacity=".2" filter="url(#b8)"/></g></g>`;

const bottle = (x, y, h, c, pump) => `<g transform="translate(${x} ${y})">${pump ? `<path d="M-4 ${-h - 34}h8v24h-8zM-22 ${-h - 42}h30q6 0 6 9h-36z" fill="#d8cdb8"/>` : `<rect x="-13" y="${-h - 27}" width="26" height="20" rx="4" fill="#cbb996"/>`}<rect x="-12" y="${-h - 12}" width="24" height="14" fill="#e2d8c4"/><rect x="-31" y="${-h}" width="62" height="${h}" rx="13" fill="${c}"/><rect x="-24" y="${-h + 8}" width="8" height="${h - 20}" rx="4" fill="#fff" opacity=".55"/><rect x="-19" y="${-h * .66}" width="40" height="${h * .4}" rx="4" fill="#fffdf6" opacity=".85"/>${leaf(1, -h * .32, 0, .55, '#7da98a')}</g>`;
const items = {
  bottles: bottle(930, 540, 112, '#cfdcc3', true) + bottle(1006, 548, 86, '#ecd9bd', false),
  shampoo: bottle(930, 540, 118, '#cfe0dc', true) + bottle(1004, 546, 104, '#e9dccb', true) + [[880, 536, 13], [898, 548, 9], [1050, 540, 12], [1040, 520, 7]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" stroke="#b9d3d2" stroke-width="2" opacity=".9"/>`).join(''),
  comb: `<g transform="translate(868 520) rotate(-9)"><path d="M0 0Q90 -46 180 0V16H0Z" fill="#c99a62"/>${Array.from({ length: 25 }, (_, i) => `<rect x="${3 + i * 7.2}" y="14" width="3.6" height="32" rx="1.6" fill="#b98750"/>`).join('')}<path d="M22 -4Q90 -34 158 -4" fill="none" stroke="#e8c795" stroke-width="3"/></g>`,
  brush: `<g transform="translate(884 548) rotate(-24)"><rect x="80" y="-15" width="100" height="21" rx="10" fill="#b98750"/><ellipse cx="44" cy="-8" rx="56" ry="31" fill="#c99a62"/><ellipse cx="44" cy="-8" rx="43" ry="21" fill="#f0dcc0"/>${Array.from({ length: 21 }, (_, i) => `<circle cx="${14 + (i % 7) * 10}" cy="${-18 + (i / 7 | 0) * 10}" r="2.5" fill="#7a5c49"/>`).join('')}</g>`,
  dryer: `<g transform="translate(884 452)"><path d="M64 34l34 0l-9 74q-15 8 -29 0z" fill="#b5cbbd"/><path d="M0 -8L40 -20H104Q142 -14 142 14T104 46H40L0 36Z" fill="#cfdfd3"/><rect x="-10" y="-12" width="15" height="52" rx="4" fill="#8fab9a"/><circle cx="106" cy="13" r="18" fill="#e9f0e8"/><path d="M-26 2h-34M-26 14h-48M-26 26h-34" stroke="#b9d0cf" stroke-width="4" stroke-linecap="round"/></g>`,
};
const item = `<g filter="url(#w)">${items[e.item] || items.bottles}</g>`;

let foliage = '';
for (let i = 0; i < 95; i++) foliage += leaf(rnd(905, 1080), rnd(20, 330), rnd(0, 360), rnd(.35, .85), greens[i % 5], rnd(.25, .6));
const washes = [[90, 60, 190, '#dbe6c6'], [430, 520, 170, '#e4ebcf'], [40, 520, 170, '#d3e2c8'], [520, 60, 140, '#f0e6c6'], [560, 330, 150, '#eef0d8']].map(([x, y, r, c]) => `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * .62}" fill="${c}" opacity=".75"/>`).join('');

const fit = (t, max, w) => Math.min(max, w / [...t].reduce((a, c) => a + (/[ -~]/.test(c) ? .6 : 1), 0));
const colors = ['#2f6146', '#2f6146', '#6b4630'];
let y = 150, text = '';
const lines = e.main.slice(0, 3);
if (lines.length === 1) y = 205; else if (lines.length === 3) y = 118;
lines.forEach((t, i) => {
  const s = fit(t, i === 0 ? 84 : 66, 440 - i * 14); y += i ? s + 20 : 0;
  const x = 46 + i * 14, w = Math.min(450, s * [...t].reduce((a, c) => a + (/[ -~]/.test(c) ? .6 : 1), 0));
  text += `<path d="M${x} ${y + 13}Q${x + w * .5} ${y + 3} ${x + w} ${y + 12}Q${x + w * .5} ${y + 13} ${x} ${y + 24}Z" fill="${i % 2 ? '#ecd6a0' : '#bfd6ad'}" opacity=".85" filter="url(#w)"/><text x="${x}" y="${y}" font-size="${s}" fill="${colors[i]}" stroke="${colors[i]}" stroke-width="${s * .035}" stroke-linejoin="round">${esc(t)}</text>`;
});
y += 72;
(e.sub || []).slice(0, 2).forEach((t, i) => { const s = fit(t, 29, 430); text += `<text x="76" y="${y + i * 42}" font-size="${s}" fill="#4c6b52" stroke="#4c6b52" stroke-width=".5">${esc(t)}</text>`; });

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="567" viewBox="0 0 1080 567" font-family="'Hiragino Mincho ProN','Shippori Mincho','IPAPGothic','IPAexGothic',sans-serif">
<defs><filter id="w" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="3" seed="4"/><feDisplacementMap in="SourceGraphic" scale="7"/></filter>
<filter id="h" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter><filter id="b8"><feGaussianBlur stdDeviation="14"/></filter><filter id="b30" x="-50%" y="-50%" width="200%" height="200%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="3" seed="9"/><feDisplacementMap in="SourceGraphic" scale="70"/><feGaussianBlur stdDeviation="16"/></filter>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="3" seed="2"/><feColorMatrix values="0 0 0 0 .45  0 0 0 0 .38  0 0 0 0 .25  0 0 0 .55 -.2"/></filter>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dcebf0"/><stop offset="1" stop-color="#eef3df"/></linearGradient></defs>
<rect width="1080" height="567" fill="#fcf8ec"/><g filter="url(#b30)">${washes}</g>
<g filter="url(#w)"><rect x="905" y="-10" width="190" height="372" fill="url(#sky)"/>${foliage}<path d="M905 -10V362M1000 -10V362M896 362H1090" stroke="#efe3cb" stroke-width="10" fill="none"/><path d="M820 -10H926Q900 150 928 380Q880 372 836 380Q850 180 820 -10Z" fill="#fbf4e4"/><path d="M846 0Q870 180 856 372M874 0Q892 170 880 374M902 0Q900 170 906 372" stroke="#e4d5b8" stroke-width="3" fill="none"/>
<path d="M830 500H1090V580H820Z" fill="#ecdcc0"/><path d="M830 500H1090" stroke="#d8c29b" stroke-width="3"/></g>
${person}${item}
<g transform="rotate(-3 270 280)">${text}</g>${sprig(500, 455, 28, .95)}${sprig(46, 505, -18, .8)}${sprig(82, 520, 24, .6)}
<rect width="1080" height="567" filter="url(#paper)" opacity=".28" style="mix-blend-mode:multiply"/></svg>`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 567 }, deviceScaleFactor: 1 });
await page.setContent(`<!doctype html><meta charset="utf-8"><body style="margin:0">${svg}`);
await page.screenshot({ path: path.join(dir, 'eyecatch.jpg'), type: 'jpeg', quality: 88 });
await browser.close();
console.log('OK', path.join(dir, 'eyecatch.jpg'));
