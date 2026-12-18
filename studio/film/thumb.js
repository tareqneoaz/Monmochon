// node thumb.js <storyDir> <outPng> <json shot> [text] [textX] [textY] [size]
// Draws one frame of a shot (no captions) at 1920x1080 and puts large Bangla thumbnail text on it.
const { chromium } = require('playwright');
const path = require('path');
const film = require('./film.js'), core = require('./core.js'), GATE = require('./gate.js');
const [, , dirArg, out, shotJson, text = '', tx = '1500', ty = '250', size = '170'] = process.argv;
const F = film.load(path.resolve(dirArg));
const sh = { dur: 10, start: 0, ...JSON.parse(shotJson) };
(async () => {
  let s = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${core.defs().replace('</defs>', GATE.gateDefs() + '</defs>')}<rect width="1920" height="1080" fill="#000"/>`;
  s += film.shotSVG(sh, sh.t ?? 0, F);
  if (text) s += `<text x="${tx}" y="${ty}" text-anchor="middle" font-family="Hind Siliguri" font-weight="600" font-size="${size}" fill="#ffffff" stroke="#141018" stroke-width="${Math.round(size / 7)}" stroke-linejoin="round" paint-order="stroke">${text}</text>`;
  s += '</svg>';
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(`<html><body style="margin:0">${s}</body></html>`); await p.waitForTimeout(150);
  await p.screenshot({ path: out }); await b.close(); console.log('ok', out);
})();
