"""Adds the headline to thumbnail_bold_no_text.png. Run thumb_bold.py first, then: python thumb_bold_text.py"""
import subprocess
from pathlib import Path
here = Path(__file__).resolve().parent
cache = here / "render_cache"
INK = "&H1F1517&"
(cache / "bold.ass").write_text("[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\nWrapStyle: 2\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: S,Hind Siliguri,200,&H00FFFFFF,&H001F1517,&H001F1517,1,1,0,0,7,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"
    f"Dialogue: 0,0:00:00.00,0:00:05.00,S,{{\\pos(48,92)\\fs240\\c{INK}\\bord3}}ছয়টা দামি\n"
    f"Dialogue: 1,0:00:00.00,0:00:05.00,S,{{\\pos(56,282)\\fs410\\bord14\\shad10}}শাড়ি\n", encoding="utf-8")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../thumbnail_bold_no_text.png", "-vf", "ass=bold.ass:fontsdir=fonts",
                "-frames:v", "1", "-update", "1", "../thumbnail_bold.png"], cwd=cache, check=True)
