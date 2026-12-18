"""Check the computer, and create a workspace.

  python setup_check.py                      check tools only
  python setup_check.py --init <folder>      create the workspace there (never overwrites files)
  python setup_check.py --font-test <folder> write font_test.png to check that Bangla joins correctly
"""
import argparse, importlib, shutil, subprocess, sys, tempfile
from pathlib import Path
from common import SKILL, config, copy_fonts, run


def tools():
    ok = True
    def line(good, name, fix):
        nonlocal ok
        ok &= good
        print(("  OK   " if good else "  MISSING ") + name + ("" if good else f"  ->  {fix}"))
    line(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]}", "install Python 3.10 or newer")
    for tool in ("ffmpeg", "ffprobe"):
        line(bool(shutil.which(tool)), tool, "Windows: winget install Gyan.FFmpeg, then reopen the terminal")
    if shutil.which("ffmpeg"):
        f = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        line(" ass " in f, "ffmpeg Bangla text support (libass)", "install a full ffmpeg build")
    for mod, pip in (("numpy", "numpy"), ("skia", "skia-python")):
        try:
            importlib.import_module(mod)
            line(True, pip, "")
        except Exception as e:
            line(False, pip, f"pip install {pip}   ({str(e)[:80]})")
    return ok


def init(folder):
    ws = Path(folder).resolve()
    for d in ("videos", "library/ambience", "library/effects", "library/music"):
        (ws / d).mkdir(parents=True, exist_ok=True)
    files = {
        "config.json": '{\n  "voice_id": "",\n  "per_video_credit_cap": 30000\n}\n',
        ".env": "# Type your key after the = sign. Never share this file or paste the key into a chat.\nELEVENLABS_API_KEY=\n",
        ".gitignore": ".env\n",
        "pronunciation.json": "{}\n",
        "archive.txt": "No. | Bangla title | one-line premise | Pillar\n",
        "performance.csv": "video,published,title_used,thumbnail,length_min,impressions,ctr_percent,retention_30s_percent,avg_view_duration,views_48h,views_7d,subs_gained,notes\n",
        "notes.md": "# What the channel has learned\n(at most a few rules at a time, with the date and how many videos they come from)\n",
    }
    for name, text in files.items():
        p = ws / name
        if not p.exists():
            p.write_text(text, encoding="utf-8")
            print("created", p)
        else:
            print("kept   ", p)


def font_test(folder):
    ws = Path(folder).resolve()
    cfg = config(ws)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "t.ass").write_text(
            "[Script Info]\nScriptType: v4.00+\nPlayResX: 900\nPlayResY: 240\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, Bold, Alignment, Encoding\n"
            f"Style: S,{cfg['font']},80,&H00FFFFFF,1,5,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"
            "Dialogue: 0,0:00:00.00,0:00:05.00,S,ক্ষমা স্ত্রী দৃষ্টি বিশ্বাস\n", encoding="utf-8")
        copy_fonts(tmp)
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x1c2433:s=900x240", "-vf", "ass=t.ass:fontsdir=fonts",
             "-frames:v", "1", "out.png"], cwd=tmp)
        shutil.copy(tmp / "out.png", ws / "font_test.png")
    print(f"wrote {ws / 'font_test.png'} using '{cfg['font']}'. The user should confirm the joined letters look right.\n"
          "Hind Siliguri comes with the skill. If the letters are broken or boxes, set \"font\": \"Nirmala UI\" on Windows.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--init")
    ap.add_argument("--font-test")
    a = ap.parse_args()
    good = tools()
    if a.init:
        init(a.init)
    if a.font_test:
        font_test(a.font_test)
    sys.exit(0 if good else 1)
