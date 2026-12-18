"""Shared helpers: workspace, config, key handling, script splitting, ffmpeg."""
import hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")   # Bangla on Windows consoles
    except Exception:
        pass


def die(msg, code=1):
    print("STOP: " + msg)
    sys.exit(code)


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        if default is not None:
            return default
        die(f"missing file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        die(f"{path.name} is not valid JSON: {e}")


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def workspace(start):
    """The workspace is the nearest folder at or above `start` that has config.json."""
    p = Path(start).resolve()
    for d in [p, *p.parents]:
        if (d / "config.json").exists():
            return d
    die("no config.json found. Run: python setup_check.py --init <workspace folder>")


def config(ws):
    cfg = read_json(SKILL / "assets" / "config.default.json")
    cfg.update(read_json(Path(ws) / "config.json"))
    if cfg["font"] == "Noto Sans Bengali":  # written into config.json by earlier versions of setup
        cfg["font"] = "Hind Siliguri"
    return cfg


def copy_fonts(dest):
    """Put the bundled fonts in <dest>/fonts so ffmpeg can use them without installing anything.
    ffmpeg is then given a relative path, which avoids Windows drive-letter escaping."""
    out = Path(dest) / "fonts"
    out.mkdir(parents=True, exist_ok=True)
    for f in (SKILL / "assets" / "fonts").glob("*.ttf"):
        shutil.copy(f, out / f.name)


def api_key(ws):
    """From the environment or the workspace .env file. Never print the value."""
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    env = Path(ws) / ".env"
    if not key and env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "ELEVENLABS_API_KEY":
                key = value.strip().strip('"').strip("'")
    if not key:
        die("no ElevenLabs key. Put ELEVENLABS_API_KEY=... in the workspace .env file yourself "
            "(do not paste it into the chat).")
    return key


def split_script(text):
    """Return a list of paragraphs, each a list of sentences."""
    paras = []
    for block in re.split(r"\n\s*\n|\r?\n", text.strip()):
        block = block.strip()
        if not block:
            continue
        parts = re.findall(r".+?(?:[।!?…]+[\"”’')]*(?=\s|$)|$)", block)
        paras.append([p.strip() for p in parts if p.strip()])
    return paras


def need(tool):
    if not shutil.which(tool):
        die(f"{tool} is not installed or not on PATH")


def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        die(f"{cmd[0]} failed:\n{r.stderr[-1500:]}")
    return r


def duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(r.stdout.strip())


def sha(*parts):
    return hashlib.sha1("\x1f".join(str(p) for p in parts).encode("utf-8")).hexdigest()[:16]


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def check_current(folder, timings):
    """Stop if the script changed after the voice was made."""
    script = Path(folder) / "script.txt"
    if script.exists() and timings.get("script_sha") and \
            timings["script_sha"] != sha(split_script(script.read_text(encoding="utf-8-sig"))):
        die("script.txt changed after the voice was made. Run voice.py again, then mix and render.")
