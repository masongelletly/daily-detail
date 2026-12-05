"""Small Wikimedia Commons API client with an on-disk cache (cache/ is safe to delete)."""
import json, os, time, hashlib, urllib.parse, urllib.request, urllib.error

UA = "DailyDetailBuilder/1.0 (clashgelletly@gmail.com) python-urllib"
API = "https://commons.wikimedia.org/w/api.php"
CACHE = "cache"

def fetch(url, timeout=60):
    for i in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504): raise
            ra = e.headers.get("Retry-After")
            if ra and ra.isdigit():
                time.sleep(int(ra) + 1); continue
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(5 * 2 ** min(i, 4))
    raise RuntimeError("gave up: " + url)

def api(params):
    params = dict(params, format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(params)
    os.makedirs(CACHE, exist_ok=True)
    key = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + ".json")
    if os.path.exists(key):
        return json.load(open(key))
    d = json.loads(fetch(url))
    json.dump(d, open(key, "w"))
    time.sleep(0.4)
    return d

def spec():
    """Rows of variants_spec.txt: (car id, cap, [names], [excluded words], (min year, max year))."""
    rows = []
    for line in open("variants_spec.txt", encoding="utf-8"):
        if not line.strip() or line.startswith("#"): continue
        cid, cap, names, excl, *yr = (line.rstrip("\n").split("|") + [""])[:5]
        lo, _, hi = (yr[0] if yr else "").partition("-")
        rows.append((cid, int(cap), [n.strip() for n in names.split(";") if n.strip()], excl.split(),
                     (int(lo) if lo else 0, int(hi) if hi else 9999)))
    return rows
