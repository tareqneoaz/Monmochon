// STEP 2 rendering: captions.json -> transparent caption clips (qtrle .mov, 30 fps, strip only)
// plus a fully-visible PNG per caption. Cached by each caption's hash.
//
// usage: NODE_PATH=/opt/node-tools/node_modules node captions/render_captions.cjs [ids...]
//        [--size 48] [--json captions/captions.json] [--out captions] [--force]
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const args = process.argv.slice(2);
const opt = (name, dflt) => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : dflt; };
const size = +opt('--size', '48');
const jsonPath = opt('--json', path.join(__dirname, 'captions.json'));
const outDir = path.resolve(opt('--out', __dirname));
const force = args.includes('--force'); if (force) args.splice(args.indexOf('--force'), 1);
const ids = args.map(Number);
const FPS = 30;

(async () => {
  const doc = JSON.parse(fs.readFileSync(jsonPath, 'utf8'));
  const caps = doc.captions.filter(c => !ids.length || ids.includes(c.id));
  for (const d of ['clips', 'png', 'frames']) fs.mkdirSync(path.join(outDir, d), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 303 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'caption.html'));
  await page.evaluate(() => document.fonts.ready);
  const fontsOk = await page.evaluate(async () => {
    await Promise.all([400, 500, 600].map(w => document.fonts.load(`${w} 48px HindSiliguriLocal`, 'অ')));
    return [...document.fonts].every(f => f.status === 'loaded');
  });
  if (!fontsOk) throw new Error('Hind Siliguri did not load');
  let rendered = 0, cached = 0;
  for (const cap of caps) {
    const tag = `${String(cap.id).padStart(3, '0')}_${cap.hash}_${size}`;
    const mov = path.join(outDir, 'clips', `${tag}.mov`);
    const png = path.join(outDir, 'png', `${String(cap.id).padStart(3, '0')}_${size}.png`);
    if (!force && fs.existsSync(mov) && fs.existsSync(png)) { cached++; continue; }
    const tl = await page.evaluate(([c, s]) => window.setupCaption(c, { size: s }), [cap, size]);
    await page.evaluate(() => document.fonts.ready);
    const frames = Math.max(1, Math.round(tl.total / 1000 * FPS));
    const fdir = path.join(outDir, 'frames', tag);
    fs.rmSync(fdir, { recursive: true, force: true }); fs.mkdirSync(fdir, { recursive: true });
    const settled = Math.max(tl.cascadeEnd, tl.emWin ? tl.emWin[1] : 0);
    let last = null;
    for (let f = 0; f < frames; f++) {
      const t = f * 1000 / FPS;
      const file = path.join(fdir, `${String(f).padStart(5, '0')}.png`);
      const moving = t <= settled + 1000 / FPS || t >= tl.exitAt - 1000 / FPS ||
                     (tl.emWin && t >= tl.emWin[0] - 1000 / FPS && t <= tl.emWin[1] + 1000 / FPS);
      if (!moving && last) { fs.linkSync(last, file); continue; }   // static hold: reuse
      await page.evaluate(ms => window.seek(ms), t);
      await page.screenshot({ path: file, omitBackground: true });
      last = file;
    }
    // fully visible state for review
    await page.evaluate(ms => window.seek(ms), Math.min(tl.exitAt - 1, Math.max(settled + 20, tl.emWin ? tl.emWin[1] + 20 : 0)));
    await page.screenshot({ path: png, omitBackground: true });
    execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(FPS), '-i', path.join(fdir, '%05d.png'),
      '-c:v', 'qtrle', '-pix_fmt', 'argb', mov]);
    fs.rmSync(fdir, { recursive: true, force: true });
    // drop stale clips of this caption id (older hashes) at this size
    for (const f of fs.readdirSync(path.join(outDir, 'clips')))
      if (f.startsWith(String(cap.id).padStart(3, '0') + '_') && f.endsWith(`_${size}.mov`) && f !== `${tag}.mov`)
        fs.rmSync(path.join(outDir, 'clips', f));
    rendered++;
  }
  await browser.close();
  console.log(`captions: ${rendered} rendered, ${cached} cached (size ${size}px)`);
})();
