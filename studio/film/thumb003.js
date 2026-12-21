// Story 003 thumbnails (packaging lock 2026-12-20).
// node thumb003.js <storyDir> <T1|T2> <out.png>
// T1: the red pouch ~40% of frame held in two hands, grey fog, small Rasel + suitcase silhouette; «কাকে বাঁচাবেন?», «গল্প» badge.
// T2: Anowara on the veranda by the kupi, basket in her lap with a corner of red; Kulsum in the doorway; «বুবু, তুমি কিছু জানো?».
const { chromium } = require('playwright');
const path = require('path');
const film = require('./film.js'), core = require('./core.js'), GATE = require('./gate.js');
const P = require('./props003.js');
const [, , dirArg, which, out] = process.argv;
const F = film.load(path.resolve(dirArg));
const extra = `<filter id="tshadow" x="-10%" y="-10%" width="130%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" flood-opacity=".8"/></filter>
  <filter id="bblur" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="4"/></filter>
  <radialGradient id="amberL" cx="0" cy="0.6" r="0.9"><stop offset="0" stop-color="#d79a52" stop-opacity=".55"/><stop offset="1" stop-color="#d79a52" stop-opacity="0"/></radialGradient>`;
const badge = (x, y) => `<g filter="url(#tshadow)"><rect x="${x}" y="${y}" width="190" height="96" rx="16" fill="#1c1a24" opacity=".85" stroke="#FFD166" stroke-width="4"/><text x="${x + 95}" y="${y + 70}" text-anchor="middle" font-family="Hind Siliguri" font-weight="700" font-size="64" fill="#FFD166">গল্প</text></g>`;
const head = (lines, x, y, size) => `<g filter="url(#tshadow)" font-family="Hind Siliguri" font-weight="700" font-size="${size}">` +
  lines.map(([t, c], i) => `<text x="${x}" y="${y + i * size * 1.12}" fill="${c}" stroke="#141018" stroke-width="${Math.round(size / 9)}" stroke-linejoin="round" paint-order="stroke">${t}</text>`).join('') + '</g>';
let body = '';
if (which === 'T1') {
  const bg = film.shotSVG({ dur: 10, start: 0, set: 'crossroads', so: { fog: 1.3 }, look: 'dawn', cam: { z: 1.0, x: 960, y: 540 },
    actors: [{ c: 'rasel', x: 1500, y: 760, s: 0.42, turn: -0.3, sil: true, expr: 'closed' }], fg: [{ k: 'suitcase', x: 1580, y: 760, s: 0.3 }] }, 0, F);
  body += `<g filter="url(#bblur)">${bg}</g><rect width="1920" height="1080" fill="#8a94a6" opacity=".28"/>`;
  body += `<rect width="1920" height="1080" fill="url(#amberL)" style="mix-blend-mode:screen"/>`;
  // two hands cupping the pouch from below, sleeves in Anowara's slate
  body += P.bigHand(700, 1010, 28, 1.9, '#a07a5c', 'grip', '#6f7a80');
  body += P.pouch(900, 640, 1.75, -4, { bulge: true });
  body += P.bigHand(1120, 1010, -24, 1.9, '#a07a5c', 'thumb', '#6f7a80');
  body += head([['কাকে', '#ffffff'], ['বাঁচাবেন?', '#FFD166']], 70, 230, 170);
  body += badge(1680, 40);
} else {
  const sh = { dur: 10, start: 0, set: 'veranda', so: { kupi: [1330, 880] }, look: 'kupiNight', cam: { z0: 2.2, z1: 2.2, x0: 900, y0: 620, x1: 900, y1: 620 },
    actors: [
      { c: 'kulsum', x: 905, y: 866, s: 0.55, layer: 'back', turn: 0.5, lookX: 1, expr: 'sad', arms: { r: 'show' }, hold: { r: 'tiffin' }, seed: 3 },
      { c: 'anowara', x: 1170, y: 900, s: 1.3, pose: 'floor', turn: -0.25, lookX: -0.7, lookY: 0.1, expr: 'dread', arms: { l: 'lap', r: 'lap' }, seed: 1 }],
    fg: [{ k: 'basket', x: 1150, y: 1010, s: 0.9 }] };
  body += film.shotSVG(sh, 0, F);
  body += P.pouch(1470, 985, 0.3, -12);   // a corner of red in the basket, under the twine (screen coords)
  body += head([['বুবু, তুমি', '#ffffff'], ['কিছু জানো?', '#FFD166']], 70, 170, 130);
  body += badge(1680, 40);
}
const s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + extra + '</defs>')}<rect width="1920" height="1080" fill="#000"/>${body}</svg>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(200);
  await p.screenshot({ path: out }); await b.close(); console.log('ok', out);
})();
