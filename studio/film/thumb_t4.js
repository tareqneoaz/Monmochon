// Thumbnail T4 (owner's brief 2026-12-18): Rehana in a dark doorway, lit by the red phone; gossiping villagers behind; headline top-left.
// node thumb_t4.js <storyDir> <out.png> [rehanaX rehanaY scale]
const { chromium } = require('playwright');
const path = require('path');
const film = require('./film.js'), core = require('./core.js'), GATE = require('./gate.js'), SETS = require('./sets.js');
const [, , dirArg, out, rx = '1500', ry = '2060', rs = '2.75'] = process.argv;
const F = film.load(path.resolve(dirArg));
SETS.blank = () => '';
const sil = (c, x, turn, tilt, sc = 0.5) => ({ c, x, y: 905, s: sc, turn, tilt, sil: true, expr: 'closed' });
const bg = film.shotSVG({ dur: 10, start: 0, gate: { nasir: 'none', pt: 0 }, cam: { z: 1.0, x: 960, y: 540 },
  actors: [sil('woman1', 655, 0.6, 0.22, 0.5), sil('neighbour', 735, -0.2, -0.04, 0.46), sil('woman2', 815, -0.7, -0.2, 0.52)] }, 0, F);
const fg = film.shotSVG({ dur: 10, start: 0, set: 'blank', look: 'none', cam: { z: 1, x: 960, y: 540 },
  actors: [{ c: 'rehana', x: +rx, y: +ry, s: +rs, turn: -0.2, expr: 'worried', lookY: 2.2, lookX: -0.1, tilt: 0.05, arms: { l: 'chest', r: 'chest' }, hold: { r: 'phone' } }] }, 0, F);
// phone screen light on face/hands (cool), and a cool rim on the shoulders
const px = +rx - 10, py = +ry - 1060 * (+rs / 2.75);
const fy = +ry - 1500 * (+rs / 2.75);
const glow = `<ellipse cx="${px - 10}" cy="${fy}" rx="300" ry="330" fill="url(#glowPhone)" style="mix-blend-mode:screen"/><ellipse cx="${px - 10}" cy="${fy}" rx="190" ry="210" fill="url(#glowPhone)" style="mix-blend-mode:screen"/><circle cx="${px}" cy="${py}" r="160" fill="url(#glowPhone)" style="mix-blend-mode:screen"/>`;
// shadowed doorway behind her (right)
const door = `<rect x="1150" y="0" width="770" height="1080" fill="#16181e"/><rect x="1215" y="90" width="620" height="990" fill="#0a0b0e"/><rect x="1195" y="70" width="660" height="26" fill="#2a2420"/><rect x="1195" y="70" width="24" height="1010" fill="#2a2420"/><rect x="1831" y="70" width="24" height="1010" fill="#2a2420"/>`;
// SMS badge: taka sign + unknown-caller silhouette, beside the phone
const bx = 1040, by = 520;
const badge = `<g filter="url(#bglow)"><rect x="${bx}" y="${by}" width="250" height="104" rx="52" fill="#eaf1ff" opacity=".96"/>
  <circle cx="${bx + 56}" cy="${by + 52}" r="36" fill="#2e7d5b"/><text x="${bx + 56}" y="${by + 70}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="52" fill="#fff">৳</text>
  <circle cx="${bx + 150}" cy="${by + 52}" r="36" fill="#c9d2df"/><circle cx="${bx + 150}" cy="${by + 42}" r="13" fill="#5a6474"/><path d="M${bx + 126},${by + 78} Q${bx + 150},${by + 52} ${bx + 174},${by + 78} Z" fill="#5a6474"/>
  <text x="${bx + 215}" y="${by + 72}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="52" fill="#5a6474">?</text></g>`;
const head = `<g transform="translate(90,0) skewX(-9)" filter="url(#tshadow)" font-family="Hind Siliguri" font-weight="700" font-size="150">
  <text x="0" y="200" fill="#ffffff">টাকা আসে,</text><text x="0" y="370" fill="#FFD166">নাম নেই!</text></g>`;
const extra = `<filter id="sil2" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="d"/><feMorphology in="d" operator="erode" radius="6" result="c"/><feFlood flood-color="#0b0e14"/><feComposite in2="c" operator="in"/></filter>
  <filter id="bblur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3.2"/></filter>
  <filter id="tshadow" x="-10%" y="-10%" width="130%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" flood-opacity=".75"/></filter>
  <filter id="bglow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur in="SourceAlpha" stdDeviation="14" result="b"/><feFlood flood-color="#cfe0ff" flood-opacity=".55"/><feComposite in2="b" operator="in" result="g"/><feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>`;
let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + extra + '</defs>')}`;
s += `<rect width="1920" height="1080" fill="#000"/><g filter="url(#bblur)">${bg.replace(/url\(#sil\)/g, 'url(#sil2)')}</g><rect width="1920" height="1080" fill="#0d1a24" opacity=".35" style="mix-blend-mode:multiply"/>`;
s += door + fg + glow + badge + head + '</svg>';
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(200);
  await p.screenshot({ path: out }); await b.close(); console.log('ok');
})();
