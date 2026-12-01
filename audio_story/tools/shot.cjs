// usage: node tools/shot.cjs page.html out.png [width] [height]
const { chromium } = require('playwright');
const path = require('node:path');
(async () => {
  const [,, page, out, w = '1920', h = '1080'] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(page));
  await p.evaluate(() => document.fonts.ready);
  console.log((await p.evaluate(() => [...document.fonts].map(f => `${f.family} ${f.weight} ${f.status}`))).join('\n'));
  await p.screenshot({ path: out, fullPage: true });
  await b.close();
})();
