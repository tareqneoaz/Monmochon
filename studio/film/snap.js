// snap.js: render an SVG string (from a module function) to PNG — dev helper
const { chromium } = require('playwright');
module.exports = async function snap(svgs, outs) {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent('<html><body style="margin:0;background:#000"><div id="s"></div></body></html>');
  for (let i = 0; i < svgs.length; i++) { await p.evaluate((h) => { document.getElementById('s').innerHTML = h; }, svgs[i]); await p.screenshot({ path: outs[i] }); }
  await b.close();
};
