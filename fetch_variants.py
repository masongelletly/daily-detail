"""Download one freely licensed photo per planned puzzle (variants_plan.json, in priority order) until TARGET are on disk.
Photos land in img/v/<pid>.jpg (2000 px); credits and backup candidates go to variants_credits.json.
variants_skip.txt rejects a photo ("file:File:Name.jpg") or a whole puzzle ("pid:ford-mustang-1965"); rerun to backfill."""
import json, os, re, sys, io, html
sys.path.insert(0, ".")
from commons import api, fetch, spec
from PIL import Image, ImageOps

TARGET = int(sys.argv[1]) if len(sys.argv) > 1 else 500
plan = json.load(open("variants_plan.json", encoding="utf-8"))
cars = {}
import build
for c in build.catalog(): cars[c[0]] = c
credits = json.load(open("variants_credits.json", encoding="utf-8")) if os.path.exists("variants_credits.json") else {}
skip = set(l.strip() for l in open("variants_skip.txt", encoding="utf-8")) if os.path.exists("variants_skip.txt") else set()
used = {v["file"] for k, v in credits.items() if "pid:" + k not in skip} | {"File:" + v["file"] for v in json.load(open("credits.json")).values()}
os.makedirs("img/v", exist_ok=True)
EXCL = {cid: [e.lower() for e in excl] for cid, _, _, excl, _ in spec()}

BAD = re.compile(r"interior|innen|cockpit|dashboard|armaturen|instrument|engine|motorraum|moteur|\bmotor\b|badge|emblem|logo|"
                 r"wheel|\brims?\b|felge|detail|\bseats?\b|sitz|trunk|boot lid|kofferraum|steering|lenkrad|gauge|tacho|speedo|"
                 r"lights?\b|leuchte|\blamps?\b|grille|\bgrill\b|ornament|mascot|kennzeichen|\bmodel(l|s)?\b|\btoys?\b|spielzeug|"
                 r"matchbox|diecast|die-cast|hot wheels|lego|brochure|prospekt|advert|\bscan\b|drawing|sketch|wreck|crash|"
                 r"unfall|\brust|barn find|\bparts\b|chassis|plaque|poster|stamp|briefmarke|\bdoors?\b|hood|bonnet|"
                 r"\bmirror|exhaust|auspuff|tank\b|cutaway|schnitt|close-?up|nahaufnahme|carburet|vergaser|rendering|render\b", re.I)
REAR = re.compile(r"\brear\b|\bheck|\bback\b|arri[eè]re|hinten|rückansicht|achteraanzicht", re.I)
FRONT = re.compile(r"\bfront|vorne|frontansicht|\bavant\b|\bfr\b|3/4|three-quarter|vooraanzicht", re.I)
GOOD_ARTISTS = ("Alexander Migl", "Matti Blume", "Vauxford", "Mr.choppers", "Charles01", "Kleinwagen", "Rudolf Stricker",
                "Thomas doerfer", "Lothar Spurzem", "Dinkun Chen", "Calreyn88", "Sicnag", "Andrew Bone", "Kevauto", "Damian B Oh",
                "Rutger van der Maar", "Brian Snelson", "Greg Gjerdingen", "dave_7", "Spanish Coches", "MercurySable99")
LICENSE = re.compile(r"^(CC0|CC BY(-SA)? \d\.\d|CC BY(-SA)? \d\.\d [a-z]+|Public domain|PD[- ].*|CC-?BY.*)$", re.I)
QUALITY = {"Category:Quality images": 4, "Category:Valued images": 2, "Category:Featured pictures on Wikimedia Commons": 4}

def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

def members(cat, kind):
    d = api({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + cat, "cmtype": kind, "cmlimit": 200})
    return [m["title"] for m in d["query"]["categorymembers"]]

def candidates(entry):
    car = cars[entry["car"]]
    files = {}
    for src in entry["sources"]:
        if "files" in src:
            for f in src["files"]: files.setdefault(f, "~est" if src.get("estimate") else None)
            continue
        cat = src["cat"]
        for f in members(cat, "file"): files.setdefault(f, cat)
        if len(files) < 25:
            for sub in members(cat, "subcat")[:12]:
                s = sub[len("Category:"):]
                if re.search(r"interior|engine|detail|badge|emblem|models|toy|advert|wreck|part|museum|replica", s, re.I): continue
                if not re.match(r"^" + str(entry["year"]) + r"\b", s): continue
                for f in members(s, "file"): files.setdefault(f, s)
    names = [f for f in files if f.lower().endswith((".jpg", ".jpeg")) and f not in used]
    out = []
    for i in range(0, len(names), 50):
        d = api({"action": "query", "titles": "|".join(names[i:i+50]), "prop": "imageinfo|categories",
                 "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 2400,
                 "iiextmetadatafilter": "LicenseShortName|Artist", "clcategories": "|".join(QUALITY), "cllimit": 50})
        for p in d["query"]["pages"]:
            ii = (p.get("imageinfo") or [{}])[0]
            if not ii or ii.get("mime") != "image/jpeg": continue
            w, h = ii["width"], ii["height"]
            if w < 1600 or not 1.25 <= w / h <= 2.1: continue
            md = ii.get("extmetadata", {})
            lic = strip(md.get("LicenseShortName", {}).get("value"))
            if not LICENSE.match(lic): continue
            # judge the file name with the car's own name removed (so "Model T" isn't a scale model)
            name = p["title"][5:]
            for word in (car[1] + " " + car[2]).split(): name = re.sub(re.escape(word), " ", name, flags=re.I)
            if BAD.search(name): continue
            if any(re.search(r"\b" + re.escape(e) + r"\b", name, re.I) for e in EXCL.get(entry["car"], [])): continue
            artist = strip(md.get("Artist", {}).get("value"))
            score = sum(QUALITY.get(c["title"], 0) for c in p.get("categories", []))
            score += 1.5 if FRONT.search(name) else 0
            score -= 2 if REAR.search(name) else 0
            score += 1 if any(a.lower() in artist.lower() for a in GOOD_ARTISTS) else 0
            score += min(w, 4000) / 4000
            score += 0.5 if str(entry["year"]) in p["title"] else 0
            out.append((score, {"file": p["title"], "page": ii["descriptionurl"], "url": ii.get("thumburl") or ii["url"],
                                "artist": artist or "Unknown", "license": lic, "cat": files[p["title"]]}))
    out.sort(key=lambda t: -t[0])
    return [c for _, c in out if "file:" + c["file"] not in skip]

have = [pid for pid in credits if "pid:" + pid not in skip and "file:" + credits[pid]["file"] not in skip and os.path.exists(f"img/v/{pid}.jpg")]
print(len(have), "already on disk", file=sys.stderr)
for entry in plan:
    if len(have) >= TARGET: break
    pid = entry["pid"]
    if pid in have or "pid:" + pid in skip: continue
    try:
        cands = candidates(entry)
    except Exception as e:
        print("ERR", pid, e, file=sys.stderr); continue
    if not cands:
        print("NONE", pid, file=sys.stderr); continue
    c = cands[0]
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(fetch(c["url"])))).convert("RGB")
    if im.width > 2000: im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    im.save(f"img/v/{pid}.jpg", quality=80, optimize=True, progressive=True)
    car = cars[entry["car"]]
    if c["cat"] == "~est":
        cap = f"{car[1]} {car[2]}, built {car[4]}–{car[5] or 'today'} (year estimated)"
    else:
        cap = re.sub(r" \((\d{4})\)$| of \d{4}$", "", c["cat"] or f"{car[1]} {car[2]}")
        if not cap.startswith(str(entry["year"])): cap = f'{entry["year"]} {cap}'
    credits[pid] = {"car": entry["car"], "year": entry["year"], "round": entry["round"], "file": c["file"], "page": c["page"],
                    "artist": c["artist"], "license": c["license"], "cat": c["cat"], "pictured": cap,
                    "w": im.width, "h": im.height, "alts": [a["file"] for a in cands[1:6]]}
    used.add(c["file"]); have.append(pid)
    json.dump(credits, open("variants_credits.json", "w"), indent=1, ensure_ascii=False)
    print(len(have), pid, c["license"], "|", c["artist"][:30], "|", c["file"][5:70], file=sys.stderr, flush=True)
json.dump(credits, open("variants_credits.json", "w"), indent=1, ensure_ascii=False)
print("done:", len(have), file=sys.stderr)
