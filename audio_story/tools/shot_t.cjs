// transparent full-page screenshot: node tools/shot_t.cjs page.html#hash out.png [w] [h]
const { chromium } = require('playwright'); const path = require('node:path');
(async () => {
  const [,, page, out, w = '1920', h = '1080'] = process.argv;
  const [file, hash] = page.split('#');
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto('file://' + path.resolve(file) + (hash ? '#' + hash : ''));
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: out, omitBackground: true }); await b.close();
})();
