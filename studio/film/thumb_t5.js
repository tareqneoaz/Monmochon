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
  actors: [sil('woman1', 600, 0.6, 0.2, 0.6), sil('neighbour', 690, 0.1, -0.06, 0.56), sil('woman2', 780, -0.7, -0.22, 0.62, { arms: { r: { e: [40, 30], h: [96, -14] } } })] }, 0, F)
  .replace(/url\(#sil\)/g, 'url(#sil2)');
const cam = core.camAt({ z: 1, x: 960, y: 540 }, 0, 10);
const ARM = { e: [14, 80], h: [-36, 6] };
const a = { c: 'rehanaSari', x: rx, y: ry, s: rs, turn: -0.25, expr: 'dread', lookY: 3.2, lookX: -0.5, arms: { l: ARM, r: ARM }, hold: { r: 'phone' } };
const st = film.actorState(a, 0, { start: 0, dur: 10 }, F); st.blink = 1; st.mouth = 0;
const body = film.drawActor(a, st, cam);
const whiteBody = body.replace('url(#ol)', 'url(#whiteA)');
// phone position (hand) in screen space, approx: shoulder line + arm preset
const px = +(process.env.PX || rx + 35), py = +(process.env.PY || 760); // phone in screen space
const extra = `
  <filter id="sil2" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/><feMorphology in="d" operator="erode" radius="6" result="c"/><feFlood flood-color="#0b0e14"/><feComposite in2="c" operator="in"/></filter>
  <filter id="whiteA"><feFlood flood-color="#fff"/><feComposite in2="SourceAlpha" operator="in"/></filter>
  <filter id="rim" x="-10%" y="-10%" width="120%" height="120%"><feOffset in="SourceAlpha" dx="9" dy="5" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="edge"/><feGaussianBlur in="edge" stdDeviation="1.2" result="eb"/><feFlood flood-color="#ffb867"/><feComposite in2="eb" operator="in"/></filter>
  <filter id="bblur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3.6"/></filter>
  <filter id="tshadow" x="-10%" y="-10%" width="130%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" flood-opacity=".8"/></filter>
  <filter id="bglow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur in="SourceAlpha" stdDeviation="16" result="b"/><feFlood flood-color="#bfe6ff" flood-opacity=".6"/><feComposite in2="b" operator="in" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <radialGradient id="phoneUp" gradientUnits="userSpaceOnUse" cx="${px}" cy="${py}" r="560" fx="${px}" fy="${py}"><stop offset="0" stop-color="#9fe6ff" stop-opacity=".95"/><stop offset=".35" stop-color="#6cc8f0" stop-opacity=".55"/><stop offset=".75" stop-color="#3f8fc0" stop-opacity=".12"/><stop offset="1" stop-color="#3f8fc0" stop-opacity="0"/></radialGradient>
  <radialGradient id="faceUp" cx=".5" cy=".85" r=".7"><stop offset="0" stop-color="#a8e8ff" stop-opacity=".55"/><stop offset="1" stop-color="#a8e8ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="verandaShade" x1="0" x2="1" y1="0" y2="0"><stop offset=".48" stop-color="#05070b" stop-opacity="0"/><stop offset=".72" stop-color="#05070b" stop-opacity=".78"/><stop offset="1" stop-color="#05070b" stop-opacity=".9"/></linearGradient>
  <linearGradient id="skyShade" x1="0" x2="0.6" y1="0" y2="0.7"><stop offset="0" stop-color="#0a1220" stop-opacity=".75"/><stop offset="1" stop-color="#0a1220" stop-opacity="0"/></linearGradient>
  <mask id="bodyMask" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080">${whiteBody}</mask>`;
// veranda: dark eave and a wooden post, part of the same scene (no wall block)
const veranda = `<path d="M1040,0 L1920,0 L1920,92 L1100,62 Z" fill="#1d1712"/><path d="M1100,62 L1920,92 L1920,104 L1100,72 Z" fill="#2c231b"/>
  <rect x="1846" y="80" width="56" height="1000" fill="#21190f"/><rect x="1846" y="80" width="10" height="1000" fill="#33281d"/>`;
const light = `<g mask="url(#bodyMask)"><rect width="1920" height="1080" fill="#0b1622" opacity=".35" style="mix-blend-mode:multiply"/><rect width="1920" height="1080" fill="url(#phoneUp)" style="mix-blend-mode:screen"/><ellipse cx="${px - 40}" cy="${py - 230}" rx="190" ry="200" fill="url(#faceUp)" style="mix-blend-mode:screen"/></g>`;
const rim = `<g filter="url(#rim)" opacity=".9">${whiteBody}</g>`;
// notification popup (big enough for a phone screen)
const bx = 700, by = 560, bw = 470, bh = 150;
const badge = `<g filter="url(#bglow)"><rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="${bh / 2}" fill="#eef5ff" fill-opacity=".9"/>
  <circle cx="${bx + 80}" cy="${by + 75}" r="54" fill="#1f9d62"/><text x="${bx + 80}" y="${by + 103}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="82" fill="#fff">৳</text>
  <circle cx="${bx + 220}" cy="${by + 75}" r="54" fill="#c5ced9"/><circle cx="${bx + 220}" cy="${by + 60}" r="20" fill="#556070"/><path d="M${bx + 184},${by + 114} Q${bx + 220},${by + 74} ${bx + 256},${by + 114} Z" fill="#556070"/>
  <text x="${bx + 365}" y="${by + 112}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="110" fill="#3c4656">?</text></g>`;
const head = `<g transform="translate(86,0) skewX(-9)" filter="url(#tshadow)" font-family="Hind Siliguri" font-weight="700" font-size="158">
  <text x="0" y="205" fill="#ffffff">টাকা আসে,</text><text x="0" y="385" fill="#FFD166">নাম নেই!</text></g>`;
let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + extra + '</defs>')}`;
s += `<rect width="1920" height="1080" fill="#000"/><g filter="url(#bblur)">${bg}</g>`;
s += `<rect width="1920" height="1080" fill="#0d1a24" opacity=".3" style="mix-blend-mode:multiply"/><rect width="1920" height="1080" fill="url(#skyShade)"/><rect width="1920" height="1080" fill="url(#verandaShade)"/>`;
s += veranda + body + light + rim + badge + head + '</svg>';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(200);
  await p.screenshot({ path: out }); await b.close(); console.log('ok', px, py);
})();
