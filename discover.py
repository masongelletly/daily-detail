"""Find Commons photos of each nameplate in variants_spec.txt by year. Writes variants_avail.json:
{car id: {year: [{"cat": category, "n": size} | {"files": [File:...], "from": category}, ...]}}.
Pass 1: "<year> <name>[ suffix]" categories (cheap prefix listing per first word and year).
Pass 2, for nameplates still short of their cap: files in "<year> <make> automobiles/motorcycles/trucks"
whose file name contains the nameplate's name (how Commons files most European makes)."""
import json, re, sys
sys.path.insert(0, ".")
from commons import api, spec
import build

BAD = set("interior interiors engine engines details detail badges emblems models model toys art advertisements "
          "advertising wrecks wreck drawings brochures dashboard dashboards prototype prototypes concept parts "
          "steering seats wheels logos lights headlights taillights trunk".split())
cars = {c[0]: c for c in build.catalog()}
rows = []
for cid, cap, names, excl, (ylo, yhi) in spec():
    car = cars[cid]
    rows.append((cid, cap, names or [car[1] + " " + car[2]], {e.lower() for e in excl},
                 max(car[4], ylo), min(car[5] or 2026, yhi), car[1]))

def suffix_ok(suffix, excl):
    words = set(re.findall(r"[\w'/-]+", (suffix or "").lower()))
    return not (words & BAD or words & excl or re.search(r"\b(in|at|by|from|of|on|with)\b", suffix or ""))

# pass 1
need = {}
for cid, cap, names, excl, lo, hi, make in rows:
    step = max(1, (hi - lo + 1) // (4 * cap))  # long runs with small caps: sample years
    for n in names:
        for y in range(lo, hi + 1, step): need.setdefault((n.split()[0], y), set()).add(cid)
print(len(need), "prefix listings", file=sys.stderr)
cats = {}
def prefix(key):
    word, y = key; cont = {}; got = {}
    while True:
        d = api(dict({"action": "query", "list": "allcategories", "acprefix": f"{y} {word}", "acprop": "size", "aclimit": 500}, **cont))
        for c in d["query"]["allcategories"]:
            got[c["category"]] = c.get("files", 0) + c.get("subcats", 0)
        if "continue" not in d: return got
        cont = d["continue"]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex:
    for i, got in enumerate(ex.map(prefix, sorted(need))):
        cats.update(got)
        if i % 250 == 0: print(i, file=sys.stderr, flush=True)

avail = {}
for cid, cap, names, excl, lo, hi, make in rows:
    years = {}
    for n in names:
        p = re.compile(r"^(\d{4}) " + re.escape(n) + r"(?: (.*))?$", re.I)
        for t, size in cats.items():
            m = p.match(t)
            if not m or size == 0: continue
            y = int(m.group(1))
            if lo <= y <= hi and suffix_ok(m.group(2), excl):
                years.setdefault(y, {})[t] = (size, not m.group(2))
    avail[cid] = {y: [{"cat": t, "n": s} for t, (s, ex) in sorted(v.items(), key=lambda kv: (not kv[1][1], -kv[1][0]))]
                  for y, v in sorted(years.items())}

# pass 2
listing = {}
def files_in(cat):
    if cat not in listing:
        if cats.get(cat, None) == 0: listing[cat] = []; return []
        out, cont = [], {}
        while True:
            d = api(dict({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat, "cmtype": "file", "cmlimit": 500}, **cont))
            out += [m["title"] for m in d["query"]["categorymembers"]]
            if "continue" not in d or len(out) >= 1500: break
            cont = d["continue"]
        listing[cat] = out
    return listing[cat]

short = [r for r in rows if len([y for y, s in avail[r[0]].items() if sum(x["n"] for x in s) >= 3]) < r[1]]
print(len(short), "nameplates need the file-name pass", file=sys.stderr)
for k, (cid, cap, names, excl, lo, hi, make) in enumerate(short):
    kinds = ["motorcycles"] if "motorcycle" in cars[cid][6] else ["trucks"] if re.search(r"truck|lorry|bus", cars[cid][6]) else ["automobiles"]
    pats = [re.compile(r"(?<![A-Za-z0-9])" + re.escape(n).replace(r"\ ", r"[ _-]?") + r"(?![0-9])", re.I) for n in names]
    step = max(1, (hi - lo + 1) // 40)  # long-running nameplates: sample years
    for y in range(lo, hi + 1, step):
        if y in avail[cid] and sum(x["n"] for x in avail[cid][y]) >= 3: continue
        for kind in kinds:
            cat = f"{y} {make} {kind}"
            if cat not in cats:
                d = api({"action": "query", "list": "allcategories", "acfrom": cat, "acto": cat, "acprop": "size"})
                hit = d["query"]["allcategories"]
                cats[cat] = (hit[0].get("files", 0) if hit else 0)
            if not cats[cat]: continue
            files = [f for f in files_in(cat) if any(p.search(f) for p in pats)]
            # skip files that name a different year first ("1975 Porsche 911" filed under 1973 is a mistake)
            files = [f for f in files if not re.match(r"File:(\d{4}) ", f) or int(f[5:9]) == y]
            if len(files) >= 2:
                avail[cid].setdefault(y, []).append({"files": files[:60], "from": cat, "n": len(files)})
    print(k, cid, len(avail[cid]), "years", file=sys.stderr, flush=True)
avail = {cid: dict(sorted(v.items())) for cid, v in avail.items()}
json.dump(avail, open("variants_avail.json", "w"), indent=0, ensure_ascii=False)
