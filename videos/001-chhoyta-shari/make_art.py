"""Handwritten-style Bangla text for the diary pages and price tag (drawn by ffmpeg, so letters join correctly)."""
import subprocess, sys, tempfile, shutil
from pathlib import Path
art = Path(__file__).resolve().parent / "art"
fonts = sys.argv[1]
T = {"page_title": (["গত এক বছর"], 150), "page_feb": (["১৪ ফেব্রুয়ারি", "কারেন্ট ছিল না।", "বারান্দায় বসে", "কতক্ষণ হাসলাম!"], 122),
     "page_jul": (["৯ জুলাই", "ঝড়বৃষ্টি।", "এক প্লেটে খিচুড়ি", "আর ডিম ভাজা।"], 122),
     "page_oct": (["১৯ অক্টোবর", "মিটিং বাতিল।", "ফুচকা খেয়ে", "হেঁটে ফিরলাম।"], 122), "tag": (["৳ ১২,৫০০"], 200)}
for name, (lines, size) in T.items():
    h = 160 + 150 * len(lines)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp); shutil.copytree(fonts, tmp / "fonts")
        ev = "".join(f"Dialogue: 0,0:00:00.00,0:00:05.00,S,{{\\an7\\pos(20,{20+i*150 + (18 if i else 0)})\\fs{size + (26 if i == 0 else 0)}}}{s}\n" for i, s in enumerate(lines))
        (tmp / "t.ass").write_text(f"[Script Info]\nScriptType: v4.00+\nPlayResX: 800\nPlayResY: {h}\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, Italic, BorderStyle, Outline, Shadow, Alignment, Encoding\nStyle: S,Hind Siliguri,{size},&H00603A26,1,1,0,0,7,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n" + ev, encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=white:s=800x{h}", "-vf", "ass=t.ass:fontsdir=fonts", "-frames:v", "1", "-update", "1", str(art / f"{name}.png")], cwd=tmp, check=True)
