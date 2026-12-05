"""Pass 3 of discovery, for nameplates still short after discover.py: walk each name's own category
(Category:<name>, two levels) and date photos by subcategory names ("<name> of 1975", "<name> (1975)",
"1975 <name> ...") or by file names that start with a model year ("1975 Citroen DS23 Pallas.jpg").
Runs of three years or less with no dated photos fall back to the middle year (as ACTUAL in build.py does).
Updates variants_avail.json in place."""
import json, re, sys, unicodedata
sys.path.insert(0, ".")
from commons import api, spec
import build

def fold(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
BADCAT = re.compile(r"interior|engine|detail|badge|emblem|model(s|l)\b|toy|advert|wreck|part|drawing|logo|scale|replica|"
                    r"museum|race|racing|rally|competition|concept|prototype|by country|by color|by colour|in fiction|police", re.I)
cars = {c[0]: c for c in build.catalog()}
avail = json.load(open("variants_avail.json", encoding="utf-8"))
def years_ok(cid): return len([y for y, s in avail.get(cid, {}).items() if sum(x["n"] for x in s) >= 3])

def members(cat):
    out, cont = [], {}
    while True:
        d = api(dict({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat, "cmlimit": 500,
                      "cmtype": "file|subcat"}, **cont))
        out += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d or len(out) >= 1500: return out
        cont = d["continue"]

for cid, cap, names, excl, (ylo, yhi) in spec():
    car = cars[cid]
    if years_ok(cid) >= min(cap, 2): continue
    lo, hi = max(car[4], ylo), min(car[5] or 2026, yhi)
    names = names or [car[1] + " " + car[2]]
    found = {}   # year -> {"cats": set, "files": set}
    undated = []
    for name in names:
        fn = re.escape(fold(name)).replace(r"\ ", r"[ _-]?")
        catpats = [re.compile(r"^" + fn + r"(?: .*)? of (\d{4})$"), re.compile(r"^" + fn + r"(?: .*)? \((\d{4})\)$"),
                   re.compile(r"^(\d{4}) " + fn + r"\b")]
        filepat = re.compile(r"^file:(\d{4})[ _-]+(?:[a-z-]+[ _-]+)?" + fn)
        queue, seen = [(name, 0)], set()
        while queue:
            cat, depth = queue.pop(0)
            if cat in seen or len(seen) > 40: continue
            seen.add(cat)
            for t in members(cat):
                if t.startswith("Category:"):
                    sub = t[9:]
                    if BADCAT.search(sub) or any(fold(e) in fold(sub).split() for e in excl): continue
                    m = next((p.match(fold(sub)) for p in catpats if p.match(fold(sub))), None)
                    if m and lo <= int(m.group(1)) <= hi:
                        found.setdefault(int(m.group(1)), {"cats": set(), "files": set()})["cats"].add(sub)
                    elif depth < 2 and fold(name.split()[-1]) in fold(sub):
                        queue.append((sub, depth + 1))
                elif t.lower().endswith((".jpg", ".jpeg")):
                    m = filepat.match(fold(t))
                    if m and lo <= int(m.group(1)) <= hi:
                        found.setdefault(int(m.group(1)), {"cats": set(), "files": set()})["files"].add(t)
                    elif not re.search(r"(18|19|20)\d\d", t[5:]) or hi - lo <= 2:
                        undated.append(t)
    years = avail.setdefault(cid, {})
    for y, f in found.items():
        src = years.setdefault(str(y), [])
        src += [{"cat": c, "n": 5} for c in sorted(f["cats"])]
        if f["files"]: src.append({"files": sorted(f["files"])[:60], "from": "file names", "n": len(f["files"])})
    if not found and hi - lo <= 2 and undated:
        y = (lo + hi) // 2
        years.setdefault(str(y), []).append({"files": undated[:80], "from": "mid-production", "n": len(undated), "estimate": True})
    print(f"{cid:30s} {years_ok(cid)} years" + (" (mid-production estimate)" if not found and hi - lo <= 2 and undated else ""), file=sys.stderr, flush=True)
avail = {cid: dict(sorted(v.items(), key=lambda kv: int(kv[0]))) for cid, v in avail.items()}
json.dump(avail, open("variants_avail.json", "w"), indent=0, ensure_ascii=False)
