// Thumbnail T5 (owner's revised brief 2026-12-18): one continuous night scene; Rehana (pale-grey sari) on the right
// in a tight medium close-up, lit only by the phone (masked to her), a warm rim; gossiping silhouettes behind; headline top-left.
// node thumb_t5.js <storyDir> <out.png> [x y scale]
const { chromium } = require('playwright');
const path = require('path');
const film = require('./film.js'), core = require('./core.js'), GATE = require('./gate.js');
const [, , dirArg, out, RX = '1450', RY = '2850', RS = '4.4'] = process.argv;
const rx = +RX, ry = +RY, rs = +RS;
const F = film.load(path.resolve(dirArg));
const sil = (c, x, turn, tilt, sc, extra = {}) => ({ c, x, y: 930, s: sc, turn, tilt, sil: true, expr: 'closed', ...extra });
const bg = film.shotSVG({ dur: 10, start: 0, gate: { nasir: 'none', pt: 0 }, cam: { z: 1.0, x: 960, y: 540 },
  actors: [] }, 0, F);
const SX = +(process.env.SX || 330), SS = +(process.env.SS || 0.72);
const sils = [sil('woman1', SX, 0.6, 0.2, SS), sil('neighbour', SX + 110, 0.1, -0.06, SS * 0.94), sil('woman2', SX + 220, -0.7, -0.22, SS * 1.03, { arms: { r: { e: [40, 30], h: [96, -14] } } })]
  .map(a2 => { const st2 = film.actorState(a2, 0, { start: 0, dur: 10 }, F); return film.drawActor(a2, st2, core.camAt({ z: 1, x: 960, y: 540 }, 0, 10)); }).join('').replace(/url\(#sil\)/g, 'url(#sil2)');
const cam = core.camAt({ z: 1, x: 960, y: 540 }, 0, 10);
const ARM = { e: [14, 80], h: [-36, 6] };
const a = { c: 'rehanaSari', x: rx, y: ry, s: rs, turn: -0.25, expr: 'dread', lookY: 3.2, lookX: -0.5, arms: { l: ARM, r: ARM }, hold: { r: 'phone' } };
const st = film.actorState(a, 0, { start: 0, dur: 10 }, F); st.blink = 1; st.mouth = 0;
const body = film.drawActor(a, st, cam);
const whiteBody = `<g filter="url(#whiteA)"><rect x="1352" y="668" width="216" height="100"/>${body}</g>`;
// phone position (hand) in screen space, approx: shoulder line + arm preset
const px = +(process.env.PX || 1490), py = +(process.env.PY || 740); // phone in screen space
const LG = +(process.env.LG || 1.7);
const lmap = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"><defs>
<radialGradient id="a" gradientUnits="userSpaceOnUse" cx="${px}" cy="${py}" r="300"><stop offset="0" stop-color="#cfffff"/><stop offset=".25" stop-color="#7fd6f5"/><stop offset=".6" stop-color="#2c5a78"/><stop offset="1" stop-color="#16222e"/></radialGradient>
<radialGradient id="f" gradientUnits="userSpaceOnUse" cx="${px - 40}" cy="${py - 230}" r="300"><stop offset="0" stop-color="#d8f6ff" stop-opacity="1"/><stop offset=".55" stop-color="#5aa8d0" stop-opacity=".5"/><stop offset="1" stop-color="#5aa8d0" stop-opacity="0"/></radialGradient>
<linearGradient id="v" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></linearGradient></defs>
<rect width="1920" height="1080" fill="url(#a)"/><rect width="1920" height="1080" fill="url(#f)"/><rect width="1920" height="1080" fill="url(#v)"/></svg>`;
const lmapURI = 'data:image/svg+xml;base64,' + Buffer.from(lmap).toString('base64');
const extra = `
  <filter id="lit" filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080" color-interpolation-filters="sRGB">
    <feImage href="${lmapURI}" x="0" y="0" width="1920" height="1080" result="L"/>
    <feComposite in="SourceGraphic" in2="L" operator="arithmetic" k1="${LG}" k2="0" k3="0" k4="0" result="prod"/>
    <feColorMatrix in="SourceGraphic" type="matrix" values=".12 0 0 0 0  0 .14 0 0 0  0 0 .2 0 0  0 0 0 1 0" result="amb"/>
    <feComposite in="prod" in2="amb" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="sum"/>
    <feComposite in="sum" in2="SourceAlpha" operator="in"/>
  </filter>
  <filter id="sil2" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/><feMorphology in="d" operator="erode" radius="6" result="c"/><feFlood flood-color="#0b0e14"/><feComposite in2="c" operator="in"/></filter>
  <filter id="whiteA"><feFlood flood-color="#fff"/><feComposite in2="SourceAlpha" operator="in"/></filter>
  <filter id="rim" x="-10%" y="-10%" width="120%" height="120%"><feOffset in="SourceAlpha" dx="-10" dy="7" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="edge"/><feGaussianBlur in="edge" stdDeviation="1.2" result="eb"/><feFlood flood-color="#ffb867"/><feComposite in2="eb" operator="in"/></filter>
  <filter id="bblur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3.6"/></filter>
  <filter id="tshadow" x="-10%" y="-10%" width="130%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" flood-opacity=".8"/></filter>
  <filter id="bglow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur in="SourceAlpha" stdDeviation="16" result="b"/><feFlood flood-color="#bfe6ff" flood-opacity=".6"/><feComposite in2="b" operator="in" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <radialGradient id="phoneUp" gradientUnits="userSpaceOnUse" cx="${px}" cy="${py}" r="330" fx="${px}" fy="${py}"><stop offset="0" stop-color="#9fe6ff" stop-opacity=".8"/><stop offset=".3" stop-color="#6cc8f0" stop-opacity=".35"/><stop offset=".7" stop-color="#3f8fc0" stop-opacity=".08"/><stop offset="1" stop-color="#3f8fc0" stop-opacity="0"/></radialGradient>
  <radialGradient id="faceUp" cx=".5" cy=".95" r=".75"><stop offset="0" stop-color="#a8e8ff" stop-opacity=".6"/><stop offset=".5" stop-color="#7fd0f2" stop-opacity=".25"/><stop offset="1" stop-color="#a8e8ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="bodyDark" gradientUnits="userSpaceOnUse" x1="0" y1="300" x2="0" y2="1080"><stop offset="0" stop-color="#2a3644"/><stop offset=".55" stop-color="#1c2633"/><stop offset="1" stop-color="#0a0f16"/></linearGradient>
  <radialGradient id="amber" gradientUnits="userSpaceOnUse" cx="${SX + 120}" cy="760" r="420"><stop offset="0" stop-color="#e09a4a" stop-opacity=".55"/><stop offset=".5" stop-color="#b06a2a" stop-opacity=".22"/><stop offset="1" stop-color="#b06a2a" stop-opacity="0"/></radialGradient>
  <linearGradient id="verandaShade" x1="0" x2="1" y1="0" y2="0"><stop offset=".48" stop-color="#05070b" stop-opacity="0"/><stop offset=".72" stop-color="#05070b" stop-opacity=".78"/><stop offset="1" stop-color="#05070b" stop-opacity=".9"/></linearGradient>
  <linearGradient id="skyShade" x1="0" x2="0.6" y1="0" y2="0.7"><stop offset="0" stop-color="#0a1220" stop-opacity=".75"/><stop offset="1" stop-color="#0a1220" stop-opacity="0"/></linearGradient>
  <mask id="bodyMask" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080">${whiteBody}</mask>`;
// veranda: dark eave and a wooden post, part of the same scene (no wall block)
const veranda = `<path d="M1040,0 L1920,0 L1920,92 L1100,62 Z" fill="#1d1712"/><path d="M1100,62 L1920,92 L1920,104 L1100,72 Z" fill="#2c231b"/>
  <rect x="1846" y="80" width="56" height="1000" fill="#21190f"/><rect x="1846" y="80" width="10" height="1000" fill="#33281d"/>`;
const lightOld = `<g mask="url(#bodyMask)"><rect width="1920" height="1080" fill="url(#bodyDark)" style="mix-blend-mode:multiply"/><rect width="1920" height="1080" fill="url(#phoneUp)" style="mix-blend-mode:screen"/><ellipse cx="${px - 50}" cy="${py - 250}" rx="170" ry="210" fill="url(#faceUp)" style="mix-blend-mode:screen"/></g>`;
const rim = `<clipPath id="rimClip"><path clip-rule="evenodd" d="M0,0H1920V1080H0Z M1330,630H1590V800H1330Z"/></clipPath><g clip-path="url(#rimClip)"><g filter="url(#rim)" opacity=".9">${whiteBody}</g></g>`;
// notification popup (big enough for a phone screen)
const bx = 720, by = 590, bw = 470, bh = 150;
const badge = `<g filter="url(#bglow)"><rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="${bh / 2}" fill="#eef5ff" fill-opacity=".9"/>
  <circle cx="${bx + 80}" cy="${by + 75}" r="54" fill="#1f9d62"/><text x="${bx + 80}" y="${by + 103}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="82" fill="#fff">৳</text>
  <circle cx="${bx + 220}" cy="${by + 75}" r="54" fill="#c5ced9"/><circle cx="${bx + 220}" cy="${by + 60}" r="20" fill="#556070"/><path d="M${bx + 184},${by + 114} Q${bx + 220},${by + 74} ${bx + 256},${by + 114} Z" fill="#556070"/>
  <text x="${bx + 365}" y="${by + 128}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="150" fill="#2a3240">?</text></g>`;
const head = `<g transform="translate(86,0) skewX(-9)" filter="url(#tshadow)" font-family="Hind Siliguri" font-weight="700" font-size="158">
  <text x="0" y="205" fill="#ffffff">টাকা আসে,</text><text x="0" y="385" fill="#FFD166">নাম নেই!</text></g>`;
let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + extra + '</defs>')}`;
s += `<rect width="1920" height="1080" fill="#000"/><g filter="url(#bblur)">${bg}</g><rect width="1920" height="1080" fill="url(#amber)" style="mix-blend-mode:screen"/>`;
s += `<rect width="1920" height="1080" fill="#0d1a24" opacity=".3" style="mix-blend-mode:multiply"/><rect width="1920" height="1080" fill="url(#skyShade)"/><rect width="1920" height="1080" fill="url(#verandaShade)"/>`;
s += `<g filter="url(#bblur)">${sils}</g>` + veranda + `<g filter="url(#lit)"><rect x="1352" y="668" width="216" height="100" fill="#8f9494"/>${body}</g>` + rim + badge + head + '</svg>';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(200);
  await p.screenshot({ path: out }); await b.close(); console.log('ok', px, py);
})();
