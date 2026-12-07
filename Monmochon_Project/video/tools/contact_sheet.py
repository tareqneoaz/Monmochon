"""Tile labelled thumbnails into a contact sheet JPEG.
usage: contact_sheet.py OUT.jpg COLS "label=path" ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, cols, items = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
TW, TH, PAD, LAB = 640, 360, 16, 34
font = ImageFont.truetype("fonts/HindSiliguri-Medium.ttf", 20)
rows = (len(items) + cols - 1) // cols
sheet = Image.new("RGB", (cols*TW + (cols+1)*PAD, rows*(TH+LAB) + (rows+1)*PAD), (24, 26, 30))
d = ImageDraw.Draw(sheet)
for i, it in enumerate(items):
    label, path = it.split("=", 1)
    im = Image.open(path).convert("RGB")
    im.thumbnail((TW, TH), Image.LANCZOS)
    x = PAD + (i % cols)*(TW+PAD); y = PAD + (i // cols)*(TH+LAB+PAD)
    sheet.paste(im, (x + (TW-im.width)//2, y + (TH-im.height)//2))
    d.text((x, y+TH+4), label, font=font, fill=(220, 214, 200))
sheet.save(out, quality=90)
print(out, sheet.size)
