// Batch SVG -> transparent PNG through Chromium.
// usage: NODE_PATH=/opt/node-tools/node_modules node tools/raster.cjs jobs.json
// jobs.json: [{"svg": "...", "png": "...", "height": 2000}]   (width follows the viewBox)
const { chromium } = require('playwright');
const fs = require('node:fs'); const path = require('node:path');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch(); const p = await b.newPage();
  let n = 0;
  for (const j of jobs) {
    const svg = fs.readFileSync(j.svg, 'utf8');
    const vb = svg.match(/viewBox="([\d.\s-]+)"/)[1].split(/\s+/).map(Number);
    const h = j.height, w = Math.round(vb[2] / vb[3] * h);
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<html><body style="margin:0;background:transparent">
      <img src="data:image/svg+xml;base64,${Buffer.from(svg).toString('base64')}" style="display:block;width:${w}px;height:${h}px"></body></html>`);
    await p.evaluate(() => document.images[0].decode());
    fs.mkdirSync(path.dirname(j.png), { recursive: true });
    const tmp = `${j.png}.${process.pid}.tmp.png`;              // atomic: parallel-safe cache
    await p.screenshot({ path: tmp, omitBackground: true, clip: { x: 0, y: 0, width: w, height: h } });
    fs.renameSync(tmp, j.png);
    n++;
  }
  await b.close(); console.log(`rasterized ${n}`);
})();
