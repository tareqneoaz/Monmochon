// node shorts.js <storyDir> preview [id]   -> shorts/<id>_sheet.jpg (one still per shot, mid-shot)
// node shorts.js <storyDir> video [id]     -> shorts/short_<id>.mp4 (1080x1920, 24 fps, audio cut from final_audio_-15LUFS.wav)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const { spawn, execFileSync } = require('child_process');
const film = require('./film.js');
const [, , dirArg, mode = 'preview', only] = process.argv;
const dir = path.resolve(dirArg), F = film.load(dir);
const { SHORTS } = require(dir + '/shorts.js');
const out = path.join(dir, 'shorts'); fs.mkdirSync(out, { recursive: true });
const PRE = 0.2, POST = 0.4, HOLD = 1.0, FPS = 24;
function spec(x) {
  const first = F.shots.find((sh) => sh.s === x.from);           // a shot with a lead starts before its sentence
  const s0 = first ? Math.min(first.start, F.S[x.from - 1].start) : F.S[x.from - 1].start;
  const a = s0 - PRE, b = F.S[x.to - 1].end + POST;
  const t0 = s0, t1 = Math.min(b, F.S[x.to] ? F.S[x.to].start : b) - 0.02;
  return { ...x, a, b, t0, t1, dur: b - a + HOLD };
}
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.setContent('<html><body style="margin:0;background:#000;overflow:hidden"><div id="s"></div></body></html>');
  const draw = async (svg) => { await page.evaluate((h) => { document.getElementById('s').innerHTML = h; }, svg); };
  for (const x of SHORTS.filter((s) => !only || s.id === only).map(spec)) {
    if (mode === 'preview') {
      const shots = F.shots.filter((sh) => sh.end > x.t0 && sh.start < x.t1);
      const files = [];
      await draw(film.vframe(1.2, F, x)); const f0 = path.join(out, `${x.id}_head.jpg`); await page.screenshot({ path: f0, type: 'jpeg', quality: 85 }); files.push(f0);
      for (const sh of shots) {
        const tm = (Math.max(sh.start, x.t0) + Math.min(sh.end, x.t1)) / 2 - x.a;
        await draw(film.vframe(tm, F, x));
        const fn = path.join(out, `${x.id}_${String(sh.i + 1).padStart(3, '0')}.jpg`);
        await page.screenshot({ path: fn, type: 'jpeg', quality: 85 }); files.push(fn);
      }
      const n = files.length, cols = Math.min(n, 6), rows = Math.ceil(n / cols);
      const inputs = files.flatMap((fl) => ['-i', fl]);
      const lay = files.map((_, k) => `${(k % cols) * 270}_${Math.floor(k / cols) * 480}`).join('|');
      const pads = files.map((_, k) => `[${k}]scale=270:480[v${k}]`).join(';');
      execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...inputs, '-filter_complex', `${pads};${files.map((_, k) => `[v${k}]`).join('')}xstack=inputs=${n}:layout=${lay}:fill=black`, path.join(out, `${x.id}_sheet.jpg`)]);
      files.forEach((fl) => fs.unlinkSync(fl));
      console.log(x.id, 'preview', shots.length, 'shots', x.dur.toFixed(1) + 's');
    } else {
      const N = Math.round(x.dur * FPS), silent = path.join(out, `${x.id}_silent.mp4`);
      const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'noise=alls=3:allf=t,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-tune', 'grain', silent]);
      for (let k = 0; k < N; k++) {
        await draw(film.vframe(k / FPS, F, x));
        const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
        if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      }
      ff.stdin.end(); await new Promise((r) => ff.on('close', r));
      const len = x.b - x.a;
      execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-i', silent, '-ss', x.a.toFixed(3), '-t', len.toFixed(3), '-i', path.join(dir, 'final_audio_-15LUFS.wav'),
        '-filter_complex', `[1:a]afade=t=in:d=0.2,afade=t=out:st=${(len - 0.4).toFixed(3)}:d=0.4,apad=pad_dur=${HOLD}[a]`, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', path.join(out, `short_${x.id}.mp4`)]);
      fs.unlinkSync(silent);
      console.log(x.id, 'video', N, 'frames');
    }
  }
  await browser.close();
})();
