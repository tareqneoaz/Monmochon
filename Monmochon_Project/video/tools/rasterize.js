// Rasterize SVG files to transparent PNGs with headless Chromium.
// usage: node rasterize.js jobs.json    jobs: [{svg: "path.svg", out: "path.png", width, height}]
// The SVG is stretched to width x height (its viewBox keeps aspect if preserveAspectRatio allows).
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  for (const j of jobs) {
    const svg = j.svg_text || fs.readFileSync(j.svg, 'utf8');
    await page.setViewportSize({ width: j.width, height: j.height });
    await page.setContent(`<!doctype html><html><head><style>html,body{margin:0;padding:0;background:transparent;overflow:hidden}
      svg{display:block;width:${j.width}px;height:${j.height}px}</style></head><body>${svg}</body></html>`);
    await page.screenshot({ path: j.out, omitBackground: true, clip: { x: 0, y: 0, width: j.width, height: j.height } });
  }
  await browser.close();
  console.log(`rasterized ${jobs.length}`);
})();
