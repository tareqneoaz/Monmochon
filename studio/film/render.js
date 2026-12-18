// node render.js <storyDir> preview            -> preview/shot_NNN.jpg + sheets
// node render.js <storyDir> shot <n> [t...]     -> single stills of shot n at local times
// node render.js <storyDir> video [workers]     -> video_silent segments, then video.mp4 with final_audio_-15LUFS.wav
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const { spawn, execFileSync } = require('child_process');
const film = require('./film.js');

const [, , dirArg, mode = 'preview', ...rest] = process.argv;
const dir = path.resolve(dirArg);
const F = film.load(dir);

async function page(browser) {
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await p.setContent('<html><body style="margin:0;background:#000;overflow:hidden"><div id="s"></div></body></html>');
  return p;
}
async function shoot(p, T, file, type = 'jpeg') {
  await p.evaluate((h) => { document.getElementById('s').innerHTML = h; }, film.frame(T, F));
  return p.screenshot({ path: file, type, quality: type === 'jpeg' ? 90 : undefined });
}

(async () => {
  const browser = await chromium.launch();
  if (mode === 'preview') {
    const out = path.join(dir, 'preview'); fs.mkdirSync(out, { recursive: true });
    const p = await page(browser);
    for (const sh of F.shots) {
      const ts = (sh.actors || []).some((a) => a.acts) || sh.insert ? [0.25, 0.8] : [0.55];
      let k = 0;
      for (const fr of ts) await shoot(p, sh.start + sh.dur * fr, path.join(out, `shot_${String(sh.i + 1).padStart(3, '0')}_${k++}.jpg`));
    }
    console.log('preview done', F.shots.length, 'shots');
  } else if (mode === 'shot') {
    const n = +rest[0], sh = F.shots[n - 1];
    const p = await page(browser);
    const times = rest.slice(1).map(Number); if (!times.length) times.push(sh.dur / 2);
    for (const t of times) await shoot(p, sh.start + t, `/tmp/claude-0/s/772484164856/scratchpad/shot${n}_${t}.png`, 'png');
    console.log('ok');
  } else if (mode === 'video') {
    const W = +(rest[0] || 4), fps = 24, N = Math.round(F.dur * fps);
    const segDir = path.join(dir, 'render_cache'); fs.mkdirSync(segDir, { recursive: true });
    const from = +(rest[1] || 0), to = +(rest[2] || N);
    const per = Math.ceil((to - from) / W);
    await Promise.all([...Array(W).keys()].map(async (w) => {
      const a = from + w * per, b = Math.min(to, a + per);
      if (a >= b) return;
      const seg = path.join(segDir, `seg_${String(a).padStart(6, '0')}_${b}.mp4`);
      if (fs.existsSync(seg)) return;
      const p = await page(browser);
      const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-vf', 'noise=alls=3:allf=t,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-tune', 'grain', seg + '.part.mp4']);
      for (let i = a; i < b; i++) {
        await p.evaluate((h) => { document.getElementById('s').innerHTML = h; }, film.frame(i / fps, F));
        const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
        if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
        if ((i - a) % 240 === 0) console.log(`worker ${w}: frame ${i - a}/${b - a}`);
      }
      ff.stdin.end();
      await new Promise((r) => ff.on('close', r));
      fs.renameSync(seg + '.part.mp4', seg);
    }));
    console.log('segments done');
  }
  await browser.close();
})();
