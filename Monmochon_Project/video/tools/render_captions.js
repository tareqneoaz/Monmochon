// Deterministic caption renderer: headless Chromium + Web Animations API.
// usage: node render_captions.js jobs.json
// jobs.json: { page, strip: {y, h}, jobs: [ {id, out_dir, png, frames:[t_ms...], font_px, mood, lines:[[word...]...],
//              emphasis: {line, word, at_ms, accent} | null, gradient: bool, dur_ms, title: {...}|null } ] }
// For every frame time it sets currentTime on all animations and screenshots the caption strip with a
// transparent background. Identical consecutive frames are written once and listed in frames.json
// (the encoder expands them), so long static holds cost nothing.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const MOODS = {
  calm:    { inMs: 220, drift: 8, blur: 4, step: 50, outMs: 200, weight: 500, opacity: 1.0 },
  tension: { inMs: 140, drift: 4, blur: 0, step: 30, outMs: 140, weight: 500, opacity: 1.0 },
  whisper: { inMs: 320, drift: 6, blur: 6, step: 70, outMs: 300, weight: 400, opacity: 0.85 },
  reveal:  { inMs: 400, drift: 0, blur: 0, step: 0,  outMs: 300, weight: 500, opacity: 1.0 },
  release: { inMs: 300, drift: 6, blur: 3, step: 60, outMs: 300, weight: 500, opacity: 1.0 },
};
const EASE_OUT = 'cubic-bezier(0.22, 0.61, 0.36, 1)';
const EASE_IN = 'cubic-bezier(0.55, 0.06, 0.68, 0.19)';
const ACCENT = '#E0B46E';      // Lamp Amber lightened for >= 7:1 on the caption background
const BONE = '#F1EBDD';

async function setup(page, job) {
  return await page.evaluate(({ job, MOODS, EASE_OUT, EASE_IN, ACCENT, BONE }) => {
    document.getAnimations().forEach(a => a.cancel());
    const m = MOODS[job.mood];
    const cap = document.getElementById('cap');
    const grad = document.getElementById('grad');
    const title = document.getElementById('title');
    cap.className = job.mood;
    cap.style.fontSize = job.font_px + 'px';
    cap.innerHTML = '';
    title.innerHTML = '';
    title.style.opacity = 0;
    const anims = [];
    const D = job.dur_ms;
    if (job.title) {
      title.style.fontSize = job.title.font_px + 'px';
      title.style.letterSpacing = job.title.tracking || 'normal';
      if (job.title.left) { title.style.left = job.title.left; title.style.right = 'auto'; title.style.textAlign = 'left'; }
      if (job.title.top) { title.style.top = job.title.top; }
      title.textContent = job.title.text;
      anims.push(title.animate([{ opacity: 0 }, { opacity: 1 }], { duration: job.title.in_ms, delay: job.title.delay_ms, fill: 'both', easing: EASE_OUT }));
      anims.push(title.animate([{ opacity: 1 }, { opacity: 0 }], { duration: job.title.out_ms, delay: D - job.title.out_ms, fill: 'forwards', easing: EASE_IN, composite: 'replace' }));
      // the later animation in the stack wins once it starts (fill forwards); before it starts it is inactive
      return anims.length;
    }
    // build groups: words in reading order, partitioned into G contiguous groups
    const words = [];
    job.lines.forEach((ln, li) => ln.forEach((w, wi) => words.push({ w, li, wi })));
    let G = words.length;
    if (job.mood === 'reveal') G = 1;
    else {
      const maxG = Math.floor((450 - m.inMs) / m.step) + 1;
      G = Math.max(1, Math.min(words.length, maxG));
    }
    const per = words.length / G;
    words.forEach((o, i) => { o.g = Math.min(G - 1, Math.floor(i / per)); });
    // DOM: one span per (line, group) run so each line stays one nowrap block
    const groupEls = Array.from({ length: G }, () => []);
    let emEl = null;
    job.lines.forEach((ln, li) => {
      const lineEl = document.createElement('span');
      lineEl.className = 'line';
      let cur = null, curG = -1;
      ln.forEach((w, wi) => {
        const o = words.find(x => x.li === li && x.wi === wi);
        if (o.g !== curG) {
          cur = document.createElement('span'); cur.className = 'g'; curG = o.g;
          lineEl.appendChild(cur); groupEls[o.g].push(cur);
        }
        const ws = document.createElement('span');
        ws.textContent = w;
        if (job.emphasis && job.emphasis.line === li && job.emphasis.word === wi) { ws.className = 'em'; emEl = ws; }
        cur.appendChild(ws);
        if (wi < ln.length - 1) cur.appendChild(document.createTextNode(' '));
      });
      cap.appendChild(lineEl);
    });
    cap.style.opacity = m.opacity;
    // entrance per group
    groupEls.forEach((els, g) => els.forEach(el => {
      const from = { opacity: 0, transform: `translateY(${m.drift}px)`, filter: `blur(${m.blur}px)` };
      const to = { opacity: 1, transform: 'translateY(0px)', filter: 'blur(0px)' };
      anims.push(el.animate([from, to], { duration: m.inMs, delay: g * m.step, fill: 'both', easing: EASE_OUT }));
    }));
    // exit: whole block, small continued upward drift, ease-in
    anims.push(cap.animate([{ transform: 'translateY(0px)', opacity: m.opacity }, { transform: 'translateY(-4px)', opacity: 0 }],
      { duration: m.outMs, delay: D - m.outMs, fill: 'forwards', easing: EASE_IN }));
    // emphasis: weight 600 from the first frame; only colour/opacity eases in over 250 ms when spoken
    if (emEl) {
      const at = Math.max(0, job.emphasis.at_ms);
      if (job.emphasis.accent) {
        anims.push(emEl.animate([{ color: BONE }, { color: ACCENT }], { duration: 250, delay: at, fill: 'both', easing: EASE_OUT }));
      } else {
        anims.push(emEl.animate([{ opacity: 0.78 }, { opacity: 1 }], { duration: 250, delay: at, fill: 'both', easing: EASE_OUT }));
      }
    }
    // optional readability gradient, fading with the caption
    grad.style.opacity = 0;
    if (job.gradient) {
      anims.push(grad.animate([{ opacity: 0 }, { opacity: 1 }], { duration: Math.max(m.inMs, 250), fill: 'both', easing: EASE_OUT }));
      anims.push(grad.animate([{ opacity: 1 }, { opacity: 0 }], { duration: m.outMs, delay: D - m.outMs, fill: 'forwards', easing: EASE_IN }));
    }
    document.getAnimations().forEach(a => a.pause());
    return anims.length;
  }, { job, MOODS, EASE_OUT, EASE_IN, ACCENT, BONE });
}

async function seek(page, t) {
  await page.evaluate((t) => { document.getAnimations().forEach(a => { a.currentTime = t; }); }, t);
}

(async () => {
  const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(spec.page));
  await page.evaluate(async () => {
    await Promise.all(['400', '500', '600'].map(w => document.fonts.load(`${w} 48px HS`, 'অআকী')));
    await document.fonts.ready;
  });
  const clip = { x: 0, y: spec.strip.y, width: 1920, height: spec.strip.h };
  let n = 0;
  for (const job of spec.jobs) {
    fs.mkdirSync(job.out_dir, { recursive: true });
    await setup(page, job);
    await page.evaluate(async () => { await document.fonts.ready; });
    const list = [];
    let lastHash = null, lastFile = null;
    for (let i = 0; i < job.frames.length; i++) {
      await seek(page, job.frames[i]);
      const buf = await page.screenshot({ clip: job.full ? undefined : clip, omitBackground: true, animations: 'allow' });
      const h = crypto.createHash('sha1').update(buf).digest('hex');
      if (h !== lastHash) {
        lastFile = `f${String(i).padStart(5, '0')}.png`;
        fs.writeFileSync(path.join(job.out_dir, lastFile), buf);
        lastHash = h;
      }
      list.push(lastFile);
    }
    fs.writeFileSync(path.join(job.out_dir, 'frames.json'), JSON.stringify(list));
    if (job.png) {
      await seek(page, job.png_t);
      const buf = await page.screenshot({ clip: job.full ? undefined : clip, omitBackground: true });
      fs.writeFileSync(job.png, buf);
    }
    n++;
    if (n % 25 === 0) console.log(`rendered ${n}/${spec.jobs.length}`);
  }
  await browser.close();
  console.log(`done ${n}`);
})();
