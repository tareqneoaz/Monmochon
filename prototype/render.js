// Render the prototype: node render.js stills  |  node render.js video
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { scene } = require('./scene.js');

(async () => {
  const mode = process.argv[2] || 'stills';
  const out = path.join(__dirname, mode === 'video' ? 'frames' : 'stills');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.setContent('<html><body style="margin:0;background:#000"><div id="s"></div></body></html>');
  const times = mode === 'video'
    ? [...Array(360).keys()].map((i) => i / 24)
    : [1.0, 3.5, 6.0, 9.5, 10.5, 12.5];
  for (let i = 0; i < times.length; i++) {
    const svg = scene(times[i]);
    await page.evaluate((h) => { document.getElementById('s').innerHTML = h; }, svg);
    const name = mode === 'video' ? `${String(i).padStart(4, '0')}.jpg` : `still_${times[i].toFixed(1)}s.png`;
    await page.screenshot({ path: path.join(out, name), type: mode === 'video' ? 'jpeg' : 'png', quality: mode === 'video' ? 92 : undefined });
  }
  await browser.close();
  console.log(`${times.length} frames -> ${out}`);
})();
