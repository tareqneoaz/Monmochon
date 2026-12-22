// Social thumbnail «ভোর ছয়টা», bold flat graphic version (owner's brief 2026-12-22).
// Thick shapes, strong contrast: navy ground, a big amber dawn disc, the mother as one dark silhouette,
// the cloth pouch as the only red, suitcase at her feet, fog as thick bars; headline on the empty right.
// node thumb_bhor2.js <storyDir> <out.png>
const { chromium } = require('playwright');
const path = require('path');
const film = require('./film.js'), core = require('./core.js'), GATE = require('./gate.js');
const P = require('./props003.js');
const [, , dirArg, out] = process.argv;
const F = film.load(path.resolve(dirArg));
film.SETS.blank = () => '';
const NAVY = '#13213A', AMBER = '#F4B23E', RED = '#D23A2E', INK = '#0A0F1A';
const X = 520, Y = 1010, SC = 1.55;
const fig = film.shotSVG({ dur: 10, start: 0, set: 'blank', look: 'none', cam: { z: 1, x: 960, y: 540 },
  actors: [{ c: 'anowara', x: X, y: Y, s: SC, turn: 0.1, sil: true, expr: 'closed', arms: { l: 'chest', r: 'chest' }, seed: 1 }] }, 0, F)
  .replace(/<rect width="1920" height="1080" fill="url\(#vig[^"]*\)"\/>/g, '');
const disc = `<circle cx="${X + 30}" cy="430" r="360" fill="${AMBER}"/>`;
const bars = [[0, 640, 1060, 74, '#27395A'], [0, 780, 960, 74, '#1F3050'], [0, 1030, 1920, 60, '#0F1A2E']]
  .map(([x, y, w, h, c]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${h / 2}" fill="${c}"/>`).join('');
const neck = `<ellipse cx="${X + 8}" cy="255" rx="80" ry="40" fill="#0b0e14"/>`;   // closes the collar gaps of the silhouette
const suitcase = `<g transform="translate(${X + 250},${Y - 165})"><rect x="0" y="0" width="200" height="165" rx="16" fill="${INK}"/><path d="M66,0 v-30 h68 v30" fill="none" stroke="${INK}" stroke-width="14"/></g>`;
const pouch = P.pouch(X + 18, Y - 585, 0.6, -6, { bulge: true })
  .replace(/#8e2f2b/g, RED).replace(/#9a3632/g, '#E04A3C').replace(/#7d2724|#76231f/g, '#AF2E25').replace(/#6a1f1c|#5a1a17|#4a1512/g, '#8C241D');
const text = `<g font-family="Hind Siliguri" font-weight="700" text-anchor="middle">
  <text x="1450" y="480" font-size="250" fill="#FFFFFF">ভোর</text>
  <text x="1450" y="770" font-size="250" fill="${AMBER}">ছয়টা</text></g>`;
const s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + '</defs>')}
<rect width="1920" height="1080" fill="${NAVY}"/>${disc}${bars}${neck}${suitcase}${fig}${pouch}${text}</svg>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(200);
  await p.screenshot({ path: out }); await b.close(); console.log('ok');
})();
