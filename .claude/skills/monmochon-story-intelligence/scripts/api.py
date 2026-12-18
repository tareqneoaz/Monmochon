"""Small ElevenLabs client plus the spending guard. Standard library only."""
import csv, datetime, json, os, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from common import api_key, die

OFFICIAL = "https://api.elevenlabs.io"


def _base():
    # A test server is accepted only on this computer, so the key cannot be sent elsewhere.
    override = os.environ.get("ELEVENLABS_TEST_URL", "")
    if override and urllib.parse.urlparse(override).hostname in ("127.0.0.1", "localhost"):
        return override.rstrip("/")
    return OFFICIAL


def request(ws, method, path, body=None, query=None, timeout=600, soft=()):
    """soft: HTTP codes to hand back as None (so the caller can try another form of the request)."""
    url = _base() + path + ("?" + urllib.parse.urlencode(query) if query else "")
    headers = {"xi-api-key": api_key(ws), "Content-Type": "application/json"}
    data = json.dumps(body).encode("utf-8") if body is not None else None
    for attempt in range(4):
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:600]
            if e.code == 429 and attempt < 3:          # too many requests: refused, so nothing was charged
                time.sleep(10 * (attempt + 1))
                continue
            if e.code in soft:
                print(f"ElevenLabs refused this form of the request ({e.code}): {detail[:200]}")
                return None
            hint = " Check that the API key has permission for this feature." if e.code in (401, 403) else ""
            die(f"ElevenLabs returned {e.code} for {path}: {detail}{hint}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            die(f"cannot reach ElevenLabs: {getattr(e, 'reason', e)}. Check usage on the website before "
                "retrying, in case the request was already counted.")


def get(ws, path, query=None):
    return json.loads(request(ws, "GET", path, query=query))


def subscription(ws):
    return get(ws, "/v1/user/subscription")


def used_by(ws, project):
    ledger = Path(ws) / "usage.csv"
    if not ledger.exists():
        return 0
    with ledger.open(encoding="utf-8") as f:
        return sum(int(r["credits"]) for r in csv.DictReader(f) if r["project"] == project)


def guard(ws, cfg, project, estimate, what, yes):
    """Show the cost and refuse to go on unless it is affordable AND approved with --yes."""
    s = subscription(ws)
    left = int(s["character_limit"]) - int(s["character_count"])
    spent = used_by(ws, project)
    print(f"\nPlan: {s.get('tier')} | credits left this period: {left:,}")
    print(f"This step: {what}")
    print(f"Upper estimate: {estimate:,} credits | already used by this video: {spent:,} "
          f"| per-video cap: {cfg['per_video_credit_cap']:,}")
    if s.get("tier") == "free":
        die("the free plan has no commercial licence. Do not use it for channel audio.")
    if s.get("max_credit_limit_extension") not in (0, None):
        print("WARNING: usage beyond the plan is switched on for this account. Switch it off in "
              "ElevenLabs billing, and keep automatic top-up off, to stop surprise charges.")
    if estimate > left:
        die("not enough credits left in the plan. Nothing was generated.")
    if spent + estimate > cfg["per_video_credit_cap"]:
        die("this would pass the per-video cap. Ask the user before raising it in config.json.")
    if not yes:
        print("\nDry run: nothing generated, nothing spent. After the user approves, run again with --yes.")
        raise SystemExit(0)
    return int(s["character_count"])


def log(ws, project, what, before, estimate):
    """Record what was really used (from the account), falling back to the estimate."""
    try:
        used = int(subscription(ws)["character_count"]) - before
    except SystemExit:
        used = estimate
    if used <= 0:
        used = estimate
    ledger = Path(ws) / "usage.csv"
    new = not ledger.exists()
    with ledger.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "project", "item", "credits"])
        w.writerow([datetime.date.today().isoformat(), project, what, used])
    print(f"Recorded {used:,} credits in usage.csv")
