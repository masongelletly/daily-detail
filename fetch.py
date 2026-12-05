import urllib.error, json, sys, time, urllib.parse, urllib.request, re, html

UA = "DailyDetailBuilder/1.0 (clashgelletly@gmail.com) python-urllib"
API = "https://en.wikipedia.org/w/api.php"

ARTICLES = {
  "porsche-911": "Porsche 911",
  "vw-beetle": "Volkswagen Beetle",
  "citroen-2cv": "Citroën 2CV",
  "ford-mustang": "Ford Mustang",
  "mini": "Mini",
  "jeep-wrangler": "Jeep Wrangler",
  "delorean": "DMC DeLorean",
  "ferrari-f40": "Ferrari F40",
  "countach": "Lamborghini Countach",
  "mx5": "Mazda MX-5",
  "g-class": "Mercedes-Benz G-Class",
  "defender": "Land Rover Defender",
  "fiat-500": "Fiat 500",
  "vw-bus": "Volkswagen Type 2",
  "e-type": "Jaguar E-Type",
  "model-t": "Ford Model T",
  "corvette": "Chevrolet Corvette",
  "gtr": "Nissan GT-R",
  "supra": "Toyota Supra",
  "nsx": "Honda NSX",
  "cobra": "AC Cobra",
  "stratos": "Lancia Stratos",
  "volvo-240": "Volvo 200 Series",
  "audi-tt": "Audi TT",
  "smart": "Smart Fortwo",
  "hummer-h1": "Hummer H1",
  "cybertruck": "Tesla Cybertruck",
  "veyron": "Bugatti Veyron",
  "land-cruiser": "Toyota Land Cruiser",
  "lancer-evo": "Mitsubishi Lancer Evolution",
  "ford-gt": "Ford GT",
  "peugeot-205": "Peugeot 205",
  "renault-5": "Renault 5",
  "saab-900": "Saab 900",
  "mclaren-f1": "McLaren F1",
  "prius": "Toyota Prius",
  "golf": "Volkswagen Golf",
  "challenger": "Dodge Challenger",
  "impreza": "Subaru Impreza",
  "model-s": "Tesla Model S",
  "bmw-m3": "BMW M3",
  "miura": "Lamborghini Miura",
  "ae86": "Toyota AE86",
  "ferrari-testarossa": "Ferrari Testarossa",
  "alpine-a110": "Alpine A110",
  "rr-phantom": "Rolls-Royce Phantom",
  "range-rover": "Range Rover",
  "bmw-isetta": "BMW Isetta",
}

def fetch(url, timeout=60):
    for i in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(5 * (i + 1))
    raise RuntimeError("rate limited: " + url)

def get(params):
    params = dict(params, format="json", formatversion="2")
    return json.loads(fetch(API + "?" + urllib.parse.urlencode(params)))

def strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()

out = {}
for cid, title in ARTICLES.items():
    d = get({"action": "query", "titles": title, "prop": "pageimages", "piprop": "name", "redirects": 1})
    page = d["query"]["pages"][0]
    name = page.get("pageimage")
    if not name:
        print("NO IMAGE", cid, file=sys.stderr); continue
    info = get({"action": "query", "titles": "File:" + name, "prop": "imageinfo",
                "iiprop": "url|extmetadata|size", "iiurlwidth": 2400})
    ii = info["query"]["pages"][0]["imageinfo"][0]
    md = ii.get("extmetadata", {})
    url = ii.get("thumburl") or ii["url"]
    dest = f"src/{cid}.jpg"
    if not name.lower().endswith((".jpg", ".jpeg")):
        print("NOT JPG", cid, name, file=sys.stderr); continue
    with open(dest, "wb") as f:
        f.write(fetch(url))
    out[cid] = {
        "article": title, "file": name,
        "page": ii.get("descriptionurl"),
        "artist": strip(md.get("Artist", {}).get("value")),
        "license": strip(md.get("LicenseShortName", {}).get("value")),
        "w": ii.get("thumbwidth") or ii["width"], "h": ii.get("thumbheight") or ii["height"],
    }
    print(cid, out[cid]["license"], "|", out[cid]["artist"][:40], "|", name, file=sys.stderr)
    time.sleep(2)

json.dump(out, open("credits.json", "w"), indent=1, ensure_ascii=False)
