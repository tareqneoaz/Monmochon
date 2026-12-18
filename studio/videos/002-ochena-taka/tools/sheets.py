# Build numbered contact sheets (12 per page, 4x3) from preview/shot_NNN_k.jpg.
# Uses the last still of each shot (the "after" state).
import glob, os, re, sys
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'preview')
shots = {}
for p in sorted(glob.glob(os.path.join(d, 'shot_*_*.jpg'))):
    n = int(re.search(r'shot_(\d+)_', p).group(1)); shots[n] = p
for old in glob.glob(os.path.join(d, 'sheet_*.jpg')): os.remove(old)
ns = sorted(shots); W, H = 480, 270
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
for page in range(0, len(ns), 12):
    sheet = Image.new('RGB', (W * 4, H * 3), 'black'); dr = ImageDraw.Draw(sheet)
    for i, n in enumerate(ns[page:page + 12]):
        im = Image.open(shots[n]).convert('RGB').resize((W, H)); x, y = (i % 4) * W, (i // 4) * H
        sheet.paste(im, (x, y)); dr.text((x + 8, y + 4), str(n), fill='yellow', font=font, stroke_width=2, stroke_fill='black')
    sheet.save(os.path.join(d, f'sheet_{page // 12 + 1:02d}.jpg'), quality=85)
print('sheets', (len(ns) + 11) // 12)
