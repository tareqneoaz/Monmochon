"""Time every sentence of script.txt against an existing voice.wav, offline and free.
Finds the pauses in the voice and matches them to sentence ends by expected length (dynamic programming).
  python align.py <engine scripts folder> <video folder>
Writes timings.json and captions.srt in the format the Monmochon Engine uses."""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from common import duration, sha, split_script, srt_time, write_json

folder = Path(sys.argv[2])
wav = folder / "voice.wav"
paras = split_script((folder / "script.txt").read_text(encoding="utf-8"))
sents = [(s, k == len(p) - 1) for p in paras for k, s in enumerate(p)]
total = duration(wav)
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "silencedetect=n=-38dB:d=0.12",
                      "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
sil = list(zip(st, en + [total] * (len(st) - len(en))))
head = sil.pop(0)[1] if sil[0][0] <= 0.05 else 0.0
if sil[-1][1] < total - 0.1:
    sil.append((total, total))
SPOKEN = {"১৪": "চৌদ্দই", "১৯": "উনিশে", "৯": "নয়ই"}


def weight(s):
    for a, b in SPOKEN.items():
        s = s.replace(a, b)
    letters = len(re.findall(r"[অ-হড়ঢ়য়ৎ]", s))
    signs = len(re.findall(r"[া-ৌ]", s))
    return letters + 0.5 * signs - 0.4 * s.count("্")


W = [weight(s) for s, _ in sents]
MARKS = [len(re.findall(r"[,—]|\.\.\.", s.rstrip('."।?!'))) for s, _ in sents]
N, M = len(sents), len(sil)
quiet = [0.0]
for a, b in sil:
    quiet.append(quiet[-1] + b - a)
rate = (total - quiet[-1]) / sum(W)
for _ in range(4):
    INF = 1e18
    best = [[INF] * (M + 1) for _ in range(N + 1)]
    back = [[0] * (M + 1) for _ in range(N + 1)]
    best[0][0] = 0
    for i in range(N):
        want = W[i] * rate
        target = 0.75 if sents[i][1] else 0.6
        for j in range(M + 1):
            if best[i][j] >= INF:
                continue
            t0 = sil[j - 1][1] if j else head
            for k in range(j + 1, min(M, j + 22) + 1):
                speech = sil[k - 1][0] - t0 - (quiet[k - 1] - quiet[j])
                if speech > want * 1.9 + 1:
                    break
                c = ((speech - want) / (0.12 * want + 0.12)) ** 2
                gap = sil[k - 1][1] - sil[k - 1][0]
                if k < M:
                    c += (max(0, target - gap) / 0.15) ** 2
                inner = sorted((sil[q][1] - sil[q][0] for q in range(j, k - 1)), reverse=True)
                c += sum((max(0, g - 0.25) / 0.15) ** 2 for g in inner[MARKS[i]:])
                if best[i][j] + c < best[i + 1][k]:
                    best[i + 1][k] = best[i][j] + c
                    back[i + 1][k] = j
    cut, k = [M], M
    for i in range(N, 0, -1):
        k = back[i][k]
        cut.append(k)
    cut.reverse()
    rows = []
    for i in range(N):
        a = sil[cut[i] - 1][1] if cut[i] else head
        b = sil[cut[i + 1] - 1][0]
        rows.append((a, b, b - a - (quiet[cut[i + 1] - 1] - quiet[cut[i]])))
    rate = sum(r[2] for r in rows) / sum(W)
out = [{"i": i + 1, "text": s, "start": round(max(0, a - 0.05), 3), "end": round(min(total, b + 0.05), 3)}
       for i, ((s, _), (a, b, _)) in enumerate(zip(sents, rows))]
write_json(folder / "timings.json", {"duration": round(total, 3), "script_sha": sha(paras), "sentences": out})
(folder / "captions.srt").write_text("".join(
    f"{s['i']}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n" for s in out), encoding="utf-8")
print(f"{N} sentences, {M} pauses, cost {best[N][M]:.0f}")
for i, (a, b, sp) in enumerate(rows):
    g = (rows[i + 1][0] if i + 1 < N else total) - b
    print(f"{i+1:3} {a:7.2f}-{b:7.2f} ratio {sp/(W[i]*rate):.2f} gap {g:.2f}{' P' if sents[i][1] else ''}"
          + ("  <<<" if not 0.75 < sp / (W[i] * rate) < 1.3 or g < 0.4 else ""))
