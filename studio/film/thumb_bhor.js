// Standalone social thumbnail «ভোর ছয়টা» (owner's brief 2026-12-22): clean flat, off-white, one orange accent.
// node thumb_bhor.js <storyDir> <out.png>
const { chromium } = require('playwright');
const path = require('path');
const film = require('./film.js'), core = require('./core.js'), GATE = require('./gate.js');
const P = require('./props003.js');
const [, , dirArg, out] = process.argv;
const F = film.load(path.resolve(dirArg));
film.SETS.blank = () => '';
const ORANGE = '#E8792B';
const recolor = (svg) => svg.replace(/#8e2f2b/g, ORANGE).replace(/#9a3632/g, '#F08A3E').replace(/#7d2724|#76231f/g, '#C9621E').replace(/#6a1f1c|#5a1a17|#4a1512/g, '#A84F17');
const X = 520, Y = 1000, SC = 1.55;
const figRaw = film.shotSVG({ dur: 10, start: 0, set: 'blank', look: 'none', cam: { z: 1, x: 960, y: 540 },
  actors: [{ c: 'anowara', x: X, y: Y, s: SC, turn: 0.15, expr: 'worried', lookX: 0.2, arms: { l: 'chest', r: 'chest' }, seed: 1 }] }, 0, F);
// soft fog bands (no outlines: background only)
const fig = figRaw.replace(/<rect width="1920" height="1080" fill="url\(#vig[^"]*\)"\/>/g, '');   // no vignette on this clean style
const fog = [[90, 380, 760, 70], [40, 560, 900, 90], [200, 760, 820, 80], [0, 930, 1100, 110]]
  .map(([x, y, w, h]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${h / 2}" fill="#E4E1DA"/>`).join('');
const ground = `<ellipse cx="${X + 40}" cy="${Y + 8}" rx="330" ry="26" fill="#DAD6CE"/>`;
const suitcase = `<g transform="translate(${X + 250},${Y - 150})"><rect x="0" y="0" width="190" height="150" rx="14" fill="#4B5563" stroke="#141018" stroke-width="3.5"/><path d="M62,0 v-26 h66 v26" fill="none" stroke="#141018" stroke-width="9"/><rect x="0" y="62" width="190" height="10" fill="#3B4350"/></g>`;
const pouch = recolor(P.pouch(X + 18, Y - 590, 0.56, -6, { bulge: true }));
const text = `<g font-family="Hind Siliguri" font-weight="700" text-anchor="middle">
  <text x="1440" y="470" font-size="230" fill="#1E1B24">ভোর</text>
  <text x="1440" y="740" font-size="230" fill="${ORANGE}">ছয়টা</text></g>`;
const s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + '</defs>')}
<rect width="1920" height="1080" fill="#F6F4EF"/>${fog}${ground}${suitcase}${fig}${pouch}${text}</svg>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(200);
  await p.screenshot({ path: out }); await b.close(); console.log('ok');
})();
