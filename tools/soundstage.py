"""Sound stage for Monmochon episodes: pacing, rooms, stereo, layered effects and a mix that breathes with the voice.
Free (uses sounds already made). The voice itself is never processed: only overall gain and the final peak limiter.
Levels are in dB relative to the average loudness of the speech."""
import json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
SR = 48000


def load(path, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    return x.reshape(-1, 2).T.copy() if ch == 2 else x.copy()


def save(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(1 if x.ndim == 1 else 2), "-i", "-",
                    "-c:a", "pcm_s16le" if str(path).endswith("wav") else "libmp3lame", *([] if str(path).endswith("wav") else ["-b:a", "192k"]),
                    str(path)], input=(x if x.ndim == 1 else x.T).astype(np.float32).tobytes(), check=True)


def rms_db(x):
    return 10 * np.log10(np.mean(np.square(x), dtype=np.float64) + 1e-14)


def amp(db):
    return 10 ** (db / 20)


def loud_part(x):
    """Level of the loudest 80 ms: what the ear takes as the loudness of a short sound."""
    m = np.mean(np.square(x), 0) if x.ndim == 2 else x ** 2
    n = min(len(m), int(.08 * SR))
    c = np.concatenate([[0], np.cumsum(m, dtype=np.float64)])
    return 10 * np.log10(np.max(c[n:] - c[:-n]) / n + 1e-14)


def fast_size(n):
    """Smallest FFT length of the form 2^a 3^b 5^c that holds n (much quicker than the next power of two)."""
    best = 1 << int(np.ceil(np.log2(n)))
    for b in range(8):
        for c in range(6):
            k = 3 ** b * 5 ** c
            best = min(best, k << max(0, int(np.ceil(np.log2(n / k)))))
    return best


def eq(x, points):
    """points: [(Hz, dB), ...] joined smoothly on a log scale."""
    n = x.shape[-1]
    size = fast_size(n + SR // 4)
    f = np.fft.rfftfreq(size, 1 / SR)
    g = np.interp(np.log10(np.maximum(f, 1)), [np.log10(p[0]) for p in points], [p[1] for p in points])
    return np.fft.irfft(np.fft.rfft(x, size) * amp(g).astype(np.float32), size)[..., :n].astype(np.float32)


def on_phone(x):
    """What a phone speaker can play. Music is levelled and judged by this, not by its bass."""
    return eq(x, [(150, -60), (260, 0), (5000, 0), (9000, -20)])


def note_starts(x):
    """Clear note attacks per 10 s. Near zero means a hum or drone, not a melody."""
    h = on_phone(x).mean(0)
    fr = np.array([rms_db(h[i:i + 2400]) for i in range(0, len(h) - 2400, 1200)])
    rise = fr[3:] - fr[:-3]
    top = (rise > 5) & (fr[3:] > np.percentile(fr, 40))
    return np.sum(top[1:] & ~top[:-1]) / (len(h) / SR) * 10


def speech_split(x):
    """(outside, inside) the band where words are understood."""
    inside = eq(x, [(180, -60), (420, 0), (3800, 0), (6500, -60)])
    return x - inside, inside


def room(seconds, predelay, lows, highs, seed):
    """A small synthetic room: early reflections plus a decaying stereo tail."""
    r = np.random.default_rng(seed)
    n = int(seconds * 1.4 * SR)
    t = np.arange(n) / SR
    ir = r.standard_normal((2, n)) * np.exp(-6.9 * t / seconds) * np.minimum(1, t / .012)
    for k in range(7):
        i = int((.004 + .0065 * k + r.uniform(0, .004)) * SR)
        ir[k % 2, i] += 9 * .8 ** k
        ir[1 - k % 2, i + 21] += 5 * .8 ** k
    ir = eq(ir, [(60, -24), (lows, 0), (highs, 0), (min(16000, highs * 3), -30)])
    ir = np.concatenate([np.zeros((2, int(predelay * SR))), ir], 1)
    return ir / np.sqrt(np.sum(ir ** 2) / 2)


ROOMS = {"bedroom": room(.38, .006, 200, 3500, 1), "wood": room(.16, .002, 120, 2800, 2),
         "dining": room(.30, .008, 200, 5500, 3), "memory": room(1.9, .035, 350, 3000, 4), "hall": room(2.6, .05, 250, 2200, 5)}


def reverb(x, name, wet):
    ir = ROOMS[name]
    n = x.shape[1] + ir.shape[1]
    size = fast_size(n)
    w = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:, :n]
    return np.pad(x, ((0, 0), (0, n - x.shape[1]))) * (1 - wet * .3) + w * wet


def place(x, pan=0.0, width=1.0):
    mid, side = (x[0] + x[1]) / 2, (x[0] - x[1]) / 2 * width
    a = (pan + 1) * np.pi / 4
    return np.stack([(mid + side) * np.cos(a), (mid - side) * np.sin(a)]) * np.sqrt(2)


def onset(x, pre=.03):
    m = np.max(np.abs(x), 0)
    return max(0, int(np.argmax(m > m.max() * .12)) - int(pre * SR))


def fades(x, a, b):
    n = x.shape[-1]
    i, j = min(int(a * SR), n // 2), min(int(b * SR), n // 2)
    if i: x[..., :i] *= np.sin(np.linspace(0, np.pi / 2, i)) ** 2
    if j: x[..., -j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2
    return x


def steady(x, amount=.75):
    """Even out sudden peaks in a bed (rain drips, one loud bird) so they never cover a word."""
    m = np.max(np.abs(x), 0)
    e = np.repeat(np.sqrt([np.mean(m[i:i + 960] ** 2) for i in range(0, len(m), 960)]), 960)[:len(m)]
    e = np.convolve(e, np.hanning(4800) / np.hanning(4800).sum(), "same") + 1e-6
    return (x * np.minimum(1, (np.median(e) * 1.15 / e) ** amount)).astype(np.float32)


def even(x, amount=.55):
    """Slow level riding for music: quiet bars come up, loud bars come down; single notes keep their life."""
    h, q = on_phone(x), SR // 10
    lv = np.array([rms_db(h[:, i:i + 15 * q]) for i in range(0, x.shape[1], q)])
    lv = np.clip(lv, np.median(lv) - 9, np.median(lv) + 12)
    g = np.convolve(np.pad(amount * (np.median(lv) - lv), 7, "edge"), np.hanning(17)[1:-1] / np.hanning(17).sum(), "valid")
    return (x * amp(np.interp(np.arange(x.shape[1]), np.arange(len(g)) * q + 7 * q, g))).astype(np.float32)


def loop(x, n, cross=2.5):
    """Repeat a bed with long crossfades so the join is not heard."""
    c = min(int(cross * SR), x.shape[1] // 3)
    ramp = np.sin(np.linspace(0, np.pi / 2, c))
    out, at = np.zeros((2, n + x.shape[1])), 0
    while at < n:
        y = x.copy()
        if at: y[:, :c] *= ramp
        y[:, -c:] *= ramp[::-1]
        out[:, at:at + y.shape[1]] += y
        at += x.shape[1] - c
    return out[:, :n]


def heartbeat():
    """Two soft low thumps, felt more than heard, with enough 150 Hz to survive a phone speaker."""
    t = np.arange(int(1.1 * SR)) / SR
    def thump(at, a):
        u = np.maximum(0, t - at)
        return a * (t >= at) * np.minimum(1, u / .006) * (np.sin(2 * np.pi * (58 * u + 1.1 * (1 - np.exp(-u * 30)))) * np.exp(-u * 15)
                                                         + .45 * np.sin(2 * np.pi * 148 * u) * np.exp(-u * 26))
    return np.tile(thump(0, 1) + thump(.27, .7), (2, 1))


def repace(folder, extra, tail, drop=()):
    """Insert silence between sentences (never inside one). drop: sentences to leave out; the others keep their numbers. Writes voice.wav, timings.json, captions.srt."""
    tm = json.loads((folder / "timings.json").read_text(encoding="utf-8"))
    dry, dry_t = folder / "voice_dry.wav", folder / "timings_dry.json"
    if not tm.get("repaced"):                 # a fresh voice: keep it as the untouched source
        shutil.copy(folder / "voice.wav", dry)
        dry_t.write_text(json.dumps(tm, ensure_ascii=False, indent=1), encoding="utf-8")
    tm = json.loads(dry_t.read_text(encoding="utf-8"))
    tm["repaced"] = True
    S, v = tm["sentences"], load(dry, 1)
    for n in sorted(drop, reverse=True):      # cut from the quietest point before it to the quietest point after it
        k = next(k for k, s in enumerate(S) if s["i"] == n)
        def quiet_point(a, b):
            i, j = int(a * SR), int(b * SR)
            return i + 2400 + int(np.argmin(np.convolve(np.abs(v[i:j]), np.ones(4800) / 4800, "valid")))      # "valid": never at the edge of a word
        p, q = quiet_point(S[k - 1]["end"], S[k]["start"]), quiet_point(S[k]["end"], S[k + 1]["start"])
        f = np.linspace(0, 1, 480)
        v = np.concatenate([v[:p - 480], v[p - 480:p] * f[::-1] + v[q - 480:q] * f, v[q:]])
        for s in S[k + 1:]:
            s["start"], s["end"] = s["start"] - (q - p) / SR, s["end"] - (q - p) / SR
        del S[k]
    shift, pieces, last = 0.0, [], 0
    for a, b in zip(S, S[1:]):
        if a["i"] in extra:
            i, j = int(a["end"] * SR), int(b["start"] * SR)
            quiet = np.convolve(np.abs(v[i:j]), np.ones(960) / 960, "same") if j - i > 1000 else np.zeros(max(1, j - i))
            cut = i + int(np.argmin(quiet))
            pieces += [v[last:cut], np.zeros(int(extra[a["i"]] * SR))]
            last = cut
    pieces += [v[last:], np.zeros(int(tail * SR))]
    out = np.concatenate(pieces)
    for s in S:
        s["start"], s["end"] = round(s["start"] + shift, 3), round(s["end"] + shift, 3)
        shift += extra.get(s["i"], 0)
    tm["duration"] = round(len(out) / SR, 3)
    save(folder / "voice.wav", out)
    (folder / "timings.json").write_text(json.dumps(tm, ensure_ascii=False, indent=1), encoding="utf-8")
    c = lambda x: f"{int(x//3600):02}:{int(x//60%60):02}:{int(x%60):02},{int(round(x%1*1000))%1000:03}"
    (folder / "captions.srt").write_text("".join(f"{n}\n{c(s['start'])} --> {c(s['end'])}\n{s['text']}\n\n" for n, s in enumerate(S, 1)), encoding="utf-8")
    return out, {s["i"]: s for s in S}


class Stage:
    def __init__(self, voice, sentences):
        self.v, self.T, self.n = voice, sentences, len(voice)
        self.ref = float(np.median([rms_db(voice[int(s["start"] * SR):int(s["end"] * SR)]) for s in sentences.values()]))
        self.bus = {k: np.zeros((2, self.n), np.float32) for k in ("bed", "music", "fx")}
        self.log, self.hit = [], np.zeros(self.n // 480 + 2, np.float32)       # hit: where an effect needs space
        hop = SR // 100
        e = np.sqrt(np.mean(voice[:self.n // hop * hop].reshape(-1, hop) ** 2, 1))
        on = (20 * np.log10(e + 1e-9) > self.ref - 22).astype(float)
        def dips(hold):                       # looks 0.15 s ahead; dips quickly, returns slowly
            o = np.array([on[max(0, i - hold):i + 16].max() for i in range(len(on))])
            g = np.zeros_like(o)
            for i in range(1, len(o)):
                g[i] = g[i - 1] + (o[i] - g[i - 1]) * (.16 if o[i] > g[i - 1] else .022)
            return np.interp(np.arange(self.n), np.arange(len(g)) * hop, g).astype(np.float32)
        self.talk = dips(12)                  # for effects, which live in the pauses
        self.talk_long = dips(32)             # for bed and music: stay down through a comma, open between sentences

    def add(self, bus, x, at):
        i = int(at * SR)
        if i < 0: x, i = x[:, -i:], 0
        x = x[:, :max(0, self.n - i)]
        self.bus[bus][:, i:i + x.shape[1]] += x

    def fx(self, name, x, at, level, pan=0.0, space="bedroom", wet=.35, tone=None, fade=.05, align=True, width=1.0, speed=1.0):
        x = x[:, onset(x):].copy() if align else x.copy()
        if speed != 1:
            k = np.arange(0, x.shape[1] - 1, speed); x = np.stack([np.interp(k, np.arange(x.shape[1]), c) for c in x])
        if tone: x = eq(x, tone)
        x = fades(x, .004, fade)
        x = place(x, pan, width) * amp(self.ref + level - loud_part(x))
        self.add("fx", reverb(x, space, wet), at)
        self.log.append((name, at, x.shape[1] / SR))
        self.hit[max(0, int((at - .1) * 100)):int((at + min(1.0, x.shape[1] / SR)) * 100)] = 1

    def bed(self, x, a, b, level, fade=(2, 2), tone=None, width=1.2):
        n = int((b - a) * SR)
        y = loop(steady(x), n)
        y = eq(y, tone or [(70, -18), (140, 0), (9000, 0), (15000, -6)])
        self.add("bed", place(fades(y * amp(self.ref + level - rms_db(y)), *fade), 0, width), a)

    def music(self, x, a, b, level, fade=(1.5, 2.5), space="hall", wet=.16, swell=0.0):
        n = min(int((b - a) * SR), x.shape[1])
        y = x[:, :n].copy()
        whole = rms_db(y); y = even(y); y = eq(y, [(50, -30), (110, -8), (200, 0), (16000, 0)])
        phone = rms_db(on_phone(y))
        if phone < whole - 6 or note_starts(y) < 1.5:
            print(f"WARNING music at {a:.0f}s: {phone - whole:.0f} dB on a phone speaker, {note_starts(y):.1f} note starts per 10 s. Bass hum, not a melody: make it again.")
        y = y * amp(self.ref + level - phone) * amp(np.linspace(-swell / 2, swell / 2, n))
        y = fades(place(y, 0, 1.6), *fade)
        self.add("music", reverb(y, space, wet) if fade[1] > .2 else y, a)

    def background(self, under=dict(bed=(-5, -10), music=(-4, -10), fx=(-1, -7))):
        """(outside, inside the speech band) gain while someone speaks. In the pauses everything opens up."""
        total = np.zeros((2, self.n), np.float32)
        talk = self.talk_long
        with ThreadPoolExecutor(3) as pool:
            parts = dict(zip(self.bus, pool.map(speech_split, self.bus.values())))
        smooth = np.hanning(41); smooth /= smooth.sum()
        space = np.interp(np.arange(self.n), np.arange(len(self.hit)) * 480, np.convolve(self.hit, smooth, "same")).astype(np.float32)
        # voice guard: wherever words have less than 21 dB of room in their own band, bed and music step back further
        self.v_band = speech_split(self.v[None])[1][0]
        q, inner = SR // 20, sum(parts[k][1] * amp(under[k][1] * talk) * (amp(-15 * space) if k == "music" else 1) for k in ("bed", "music"))
        frames = self.n // q
        level = lambda x: np.mean(x[:frames * q].reshape(frames, q) ** 2, 1, dtype=np.float64)
        wide = lambda e, w: 10 * np.log10(np.convolve(e, np.ones(w) / w, "same") + 1e-14)
        room_db = wide(level(self.v_band), 7) - wide(level(inner.mean(0)), 5)
        need = np.clip(21 - room_db, 0, 16) * (talk[::q][:frames] > .3) * (wide(level(self.v_band), 7) > self.ref - 16)
        need = np.array([need[max(0, i - 4):i + 5].max() for i in range(frames)])
        need = np.convolve(need, np.hanning(11)[1:-1] / np.hanning(11).sum(), "same")
        guard = amp(-np.interp(np.arange(self.n), (np.arange(frames) + .5) * q, need)).astype(np.float32)
        self.music_heard = None
        for k, (out, mid) in parts.items():
            talk = self.talk if k == "fx" else self.talk_long
            if k != "fx":
                mid = mid * guard
            if k == "music":
                out, mid = out * amp(-15 * space), mid * amp(-15 * space)
                self.music_heard = out * amp(under[k][0] * talk) + mid * amp(under[k][1] * talk)
            total += out * amp(under[k][0] * talk) + mid * amp(under[k][1] * talk)
        return total

    def finish(self, folder, target=-15.0):
        bg = self.background()
        mix = np.stack([self.v, self.v]) + bg
        tmp = folder / "premix.wav"
        peak = np.abs(mix).max()
        save(tmp, mix * .5)
        def measure(p, peak=True):
            r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true" if peak else "ebur128", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            r = r[r.rfind("Summary:"):]
            return float(re.search(r"I:\s*(-?[\d.]+)", r)[1]), float(re.search(r"Peak:\s*(-?[\d.]+)", r)[1]) if peak else 0
        gain = target - measure(tmp, False)[0]
        out = folder / "final_audio.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                        f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=4:release=90,aresample=48000",
                        "-c:a", "pcm_s16le", "-t", f"{self.n / SR:.3f}", str(out)], check=True)
        tmp.unlink()
        print("final_audio.wav  %.1f LUFS, true peak %.1f dB, %.1f s" % (*measure(out), self.n / SR),
              "| limiter works at most %.1f dB" % max(0, 20 * np.log10(peak * .5) + gain + 1.5))
        self.report(bg)

    def report(self, bg):
        band = lambda x: speech_split(np.pad(x, 2000)[None])[1][0][2000:-2000]
        v, b = self.v_band, band(bg.mean(0))
        rows = []
        for i, s in self.T.items():
            a, z = int(s["start"] * SR), int(s["end"] * SR)
            w = [rms_db(v[k:k + 9600]) - rms_db(b[k:k + 9600]) for k in range(a, max(a + 1, z - 9600), 4800)
                 if rms_db(v[k:k + 9600]) > self.ref - 14]
            rows.append((rms_db(v[a:z]) - rms_db(b[a:z]), min(w or [99]), i))
        print("CLARITY voice over background while speaking: lowest %.0f dB (sentence %d), median %.0f dB; worst 0.2 s %.0f dB (sentence %d)"
              % (min(rows)[0], min(rows)[2], np.median([r[0] for r in rows]), *min((r[1], r[2]) for r in rows)))
        L = list(self.T.values())
        gaps = [rms_db(bg[:, int((a["end"] + .05) * SR):int((c["start"] - .05) * SR)]) - self.ref for a, c in zip(L, L[1:]) if c["start"] - a["end"] > .4]
        print("PRESENCE background in the pauses: median %.0f dB, loudest %.0f dB relative to speech" % (np.median(gaps), max(gaps)))
        m = on_phone(self.music_heard)
        lv = np.array([rms_db(m[:, i:i + SR]) for i in range(0, self.n - SR, SR)]) - self.ref
        tk = np.array([self.talk[i:i + SR].mean() for i in range(0, self.n - SR, SR)])
        heard, holes, start = lv > -26, [], None
        for i, h in enumerate([*heard, True]):
            if not h and start is None: start = i
            if h and start is not None:
                if i - start > 12: holes.append(f"{start//60}:{start%60:02}-{i//60}:{i%60:02}")
                start = None
        print("MUSIC on a phone speaker: audible in %.0f%% of the episode; %.0f dB below speech while speaking, %.0f dB in the pauses; stretches over 12 s without music: %s"
              % (100 * heard.mean(), -np.median(lv[heard & (tk > .8)]), -np.median(lv[heard & (tk < .5)]) if (heard & (tk < .5)).any() else 0, ", ".join(holes) or "none"))
        fx = self.bus["fx"]
        for name, at, sec in self.log:
            i = int(at * SR); x = fx[:, i:i + int(min(sec, 1.5) * SR)]
            rest = self.bus["bed"][:, i:i + x.shape[1]] + m[:, i:i + x.shape[1]]
            j = int(np.argmax(np.convolve(np.mean(x ** 2, 0), np.ones(3840), "same"))); near = rest[:, max(0, j - 7200):j + 7200]; talk = self.talk[min(i + j, self.n - 1)]
            print(f"  {int(at//60)}:{at%60:04.1f} {name:18} {loud_part(x) - self.ref:+4.0f} dB vs speech, {loud_part(x) - loud_part(near + 1e-9):+4.0f} dB over bed+music"
                  + ("   <- lands on speech" if talk > .75 else ""))
