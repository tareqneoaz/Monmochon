"""Silhouette review sheets.  python tools/sheet.py <height_px> <out.png> [glob]"""
import sys
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import raster

ROOT = Path(__file__).resolve().parent.parent
h = int(sys.argv[1]); out = sys.argv[2]; pat = sys.argv[3] if len(sys.argv) > 3 else "*.svg"
files = sorted((ROOT / "assets" / "characters").glob(pat))
raster.ensure([(f, h * 2) for f in files])
tiles = []
for f in files:
    a = raster.load(f, h * 2)[..., 3]
    a = cv2.resize(a, (a.shape[1] // 2, h), interpolation=cv2.INTER_AREA)
    ys, xs = np.where(a > 0.02)
    a = a[:, max(xs.min() - 6, 0): xs.max() + 6]
    tile = np.ones((h + 26, max(a.shape[1], int(h * 0.55))), np.float32)
    x0 = (tile.shape[1] - a.shape[1]) // 2
    tile[:h, x0:x0 + a.shape[1]] -= a
    img = (np.clip(tile, 0, 1) * 255).astype(np.uint8)
    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    lab = f.stem.replace("_profile", "").replace("_back", "-B")
    cv2.putText(img, lab[:22], (2, h + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.36 if h < 200 else 0.5, (90, 90, 90), 1, cv2.LINE_AA)
    tiles.append(img)
rows, row, w, maxw = [], [], 0, 1900
for t in tiles:
    if w + t.shape[1] > maxw and row:
        rows.append(row); row, w = [], 0
    row.append(t); w += t.shape[1] + 10
rows.append(row)
canvas = []
for r in rows:
    line = np.full((r[0].shape[0], maxw, 3), 255, np.uint8); x = 0
    for t in r:
        line[:, x:x + t.shape[1]] = t; x += t.shape[1] + 10
    canvas.append(line)
cv2.imwrite(out, np.vstack(canvas))
print(out, len(files))
