import json, hashlib, shutil, os, random

credits = json.load(open("credits.json"))
os.makedirs("site/p", exist_ok=True)

# id: (make, model, country, nameplate year, focus x, focus y, pictured caption, aliases, also-accept ids)
ANSWERS = {
 "porsche-911": ("Porsche", "911", "DE", 1964, .68, .53, "911 Carrera S (991), the millionth 911 built", "carrera", []),
 "vw-beetle": ("Volkswagen", "Beetle", "DE", 1938, .60, .65, "1966 Beetle", "bug kafer type 1", []),
 "citroen-2cv": ("Citroën", "2CV", "FR", 1948, .67, .57, "Citroën 2CV", "deux chevaux", []),
 "ford-mustang": ("Ford", "Mustang", "US", 1964, .60, .61, "Seventh-generation Mustang GT", "pony", []),
 "mini": ("Mini", "Mini (classic)", "UK", 1959, .33, .54, "1959 Morris Mini-Minor", "austin morris cooper classic", []),
 "jeep-wrangler": ("Jeep", "Wrangler", "US", 1986, .35, .50, "2018 Wrangler Unlimited Sahara (JL)", "", []),
 "delorean": ("DeLorean", "DMC-12", "US", 1981, .46, .82, "DeLorean DMC-12", "dmc back to the future", []),
 "ferrari-f40": ("Ferrari", "F40", "IT", 1987, .25, .52, "Ferrari F40", "", []),
 "countach": ("Lamborghini", "Countach", "IT", 1974, .15, .42, "Lamborghini Countach", "", []),
 "mx5": ("Mazda", "MX-5", "JP", 1989, .42, .47, "Fourth-generation MX-5 (ND)", "miata roadster", []),
 "g-class": ("Mercedes-Benz", "G-Class", "DE", 1979, .72, .47, "G 350 BlueTEC (W463)", "g wagon gelandewagen", []),
 "defender": ("Land Rover", "Defender", "UK", 1983, .60, .62, "2015 Defender 90", "landrover", []),
 "fiat-500": ("Fiat", "500", "IT", 1957, .42, .66, "1970 Fiat 500 L", "cinquecento", []),
 "e-type": ("Jaguar", "E-Type", "UK", 1961, .37, .58, "1961 E-Type Series 1 3.8", "xke", []),
 "model-t": ("Ford", "Model T", "US", 1908, .80, .68, "1925 Model T touring", "tin lizzie", []),
 "corvette": ("Chevrolet", "Corvette", "US", 1953, .85, .45, "2021 Corvette (C8)", "vette", []),
 "gtr": ("Nissan", "GT-R", "JP", 2007, .60, .52, "2009 GT-R (R35)", "godzilla", []),
 "nsx": ("Honda", "NSX", "JP", 1990, .28, .56, "2002 NSX, sold in America as the Acura NSX", "acura", []),
 "cobra": ("Shelby", "Cobra", "US", 1962, .35, .60, "427 Cobra", "ac cobra", []),
 "stratos": ("Lancia", "Stratos", "IT", 1973, .28, .42, "1974 Stratos Stradale", "", []),
 "volvo-240": ("Volvo", "240", "SE", 1974, .63, .55, "240 GL estate, 1988–91", "200 series 245", []),
 "audi-tt": ("Audi", "TT", "DE", 1998, .60, .60, "2019 TT Sport", "", []),
 "smart": ("Smart", "Fortwo", "DE", 1998, .57, .50, "2016 Fortwo Passion", "for two", []),
 "hummer-h1": ("Hummer", "H1", "US", 1992, .25, .50, "Hummer H1 soft top, 1994–2000", "humvee am general", []),
 "cybertruck": ("Tesla", "Cybertruck", "US", 2023, .28, .55, "2024 Cybertruck Foundation Series", "", []),
 "veyron": ("Bugatti", "Veyron", "FR", 2005, .52, .62, "Veyron 16.4", "", []),
 "lancer-evo": ("Mitsubishi", "Lancer Evolution", "JP", 1992, .33, .52, "Lancer Evolution X MR", "evo", []),
 "ford-gt": ("Ford", "GT", "US", 1964, .40, .60, "2018 Ford GT, with a 1968 GT40 behind it", "gt40", []),
 "peugeot-205": ("Peugeot", "205", "FR", 1983, .30, .55, "Peugeot 205", "gti", []),
 "renault-5": ("Renault", "5", "FR", 1972, .58, .60, "1990 Renault 5", "r5 le car", []),
 "saab-900": ("Saab", "900", "SE", 1978, .75, .60, "1993 900 SE Turbo", "", []),
 "mclaren-f1": ("McLaren", "F1", "UK", 1992, .56, .55, "1996 McLaren F1, chassis 063", "", []),
 "prius": ("Toyota", "Prius", "JP", 1997, .60, .47, "Fifth-generation Prius", "", []),
 "golf": ("Volkswagen", "Golf", "DE", 1974, .40, .62, "2020 Golf (Mk8)", "rabbit gti", []),
 "challenger": ("Dodge", "Challenger", "US", 1970, .28, .40, "2015 Challenger SRT", "hellcat", []),
 "impreza": ("Subaru", "Impreza", "JP", 1992, .73, .55, "2024 Impreza", "wrx", []),
 "model-s": ("Tesla", "Model S", "US", 2012, .33, .52, "Model S, 2016 facelift", "", []),
 "bmw-m3": ("BMW", "M3", "DE", 1986, .44, .55, "M3 Competition (G80)", "", ["bmw-3"]),
 "miura": ("Lamborghini", "Miura", "IT", 1966, .55, .57, "1971 Miura P400 SV", "", []),
 "ae86": ("Toyota", "Corolla AE86", "JP", 1983, .60, .63, "1983 Corolla Levin (AE86)", "levin trueno hachiroku", ["corolla"]),
 "ferrari-testarossa": ("Ferrari", "Testarossa", "IT", 1984, .19, .42, "Ferrari Testarossa", "", []),
 "alpine-a110": ("Alpine", "A110", "FR", 1961, .47, .52, "Alpine A110", "renault berlinette", []),
 "rr-phantom": ("Rolls-Royce", "Phantom", "UK", 1925, .33, .52, "2019 Phantom (eighth generation)", "rolls royce", []),
 "range-rover": ("Land Rover", "Range Rover", "UK", 1970, .70, .58, "2022 Range Rover, fifth generation", "", []),
 "bmw-isetta": ("BMW", "Isetta", "DE", 1955, .45, .47, "BMW Isetta", "bubble car", []),
}

# Year of the car in each photo (Commons categories, captions or a mid-production estimate)
ACTUAL = {"porsche-911":2017,"vw-beetle":1966,"citroen-2cv":1984,"ford-mustang":2024,"mini":1959,"jeep-wrangler":2018,
 "delorean":1981,"ferrari-f40":1989,"countach":1986,"mx5":2016,"g-class":2015,"defender":2015,"fiat-500":1970,"e-type":1961,
 "model-t":1925,"corvette":2021,"gtr":2009,"nsx":2002,"cobra":1966,"stratos":1974,"volvo-240":1989,"audi-tt":2019,"smart":2016,
 "hummer-h1":1997,"cybertruck":2024,"veyron":2007,"lancer-evo":2011,"ford-gt":2018,"peugeot-205":1990,"renault-5":1990,
 "saab-900":1993,"mclaren-f1":1996,"prius":2023,"golf":2020,"challenger":2015,"impreza":2024,"model-s":2016,"bmw-m3":2021,
 "miura":1971,"ae86":1983,"ferrari-testarossa":1987,"alpine-a110":1968,"rr-phantom":2019,"range-rover":2022,"bmw-isetta":1958}
# Last production year of each answer nameplate (absent = still made); the year picker spans start..end
END = {"vw-beetle":2003,"citroen-2cv":1990,"mini":2000,"delorean":1983,"ferrari-f40":1992,"countach":1990,"e-type":1975,
 "model-t":1927,"gtr":2025,"nsx":2022,"cobra":1967,"stratos":1978,"volvo-240":1993,"audi-tt":2023,"smart":2024,"hummer-h1":2006,
 "veyron":2015,"lancer-evo":2016,"ford-gt":2022,"peugeot-205":1998,"saab-900":1998,"mclaren-f1":1998,"challenger":2023,
 "miura":1973,"ae86":1987,"ferrari-testarossa":1991,"bmw-isetta":1962}

# Decoys: guessable cars that are never the answer (make, model, country, first year, last year or blank, aliases)
DECOYS = """Ford|F-Series|US|1948||f150 f 150 f100 f 100 pickup truck|ford-f-150
Ford|Bronco|US|1966||
Ford|Focus|US|1998|2025|
Ford|Fiesta|US|1976|2023|
Ford|Thunderbird|US|1955|2005|t bird
Ford|Escort|US|1968|2004|
Ford|Capri|US|1968|1986|
Ford|Sierra|US|1982|1993|cosworth
Ford|Explorer|US|1990||
Chevrolet|Camaro|US|1966|2024|chevy
Chevrolet|Impala|US|1958|2020|chevy
Chevrolet|Bel Air|US|1950|1975|chevy
Chevrolet|Silverado|US|1998||chevy truck
Chevrolet|Chevelle|US|1963|1977|chevy
Dodge|Charger|US|1966||
Dodge|Viper|US|1991|2017|
Pontiac|Firebird|US|1967|2002|trans am
Pontiac|GTO|US|1964|2006|
Plymouth|Barracuda|US|1964|1974|cuda
Cadillac|Escalade|US|1998||
Cadillac|Eldorado|US|1953|2002|
Buick|Riviera|US|1963|1999|
Jeep|Grand Cherokee|US|1992||
Jeep|CJ|US|1945|1986|willys
Tesla|Model 3|US|2017||
Tesla|Model X|US|2015||
Tesla|Roadster|US|2008|2012|
Rivian|R1T|US|2021||
Porsche|356|DE|1948|1965|
Porsche|Boxster|DE|1996||
Porsche|Cayenne|DE|2002||
Porsche|944|DE|1982|1991|
Volkswagen|Type 2 (Bus)|DE|1950|2013|kombi microbus camper van transporter
Volkswagen|Scirocco|DE|1974|2017|
Volkswagen|Polo|DE|1975||
Volkswagen|Passat|DE|1973||
Audi|Quattro|DE|1980|1991|ur quattro
Audi|R8|DE|2006|2024|
BMW|3 Series|DE|1975||
BMW|2002|DE|1966|1977|
BMW|Z4|DE|2002||
BMW|i8|DE|2014|2020|
Mercedes-Benz|300 SL|DE|1954|1963|gullwing
Mercedes-Benz|S-Class|DE|1972||
Mercedes-Benz|AMG GT|DE|2014||
Opel|Manta|DE|1970|1988|vauxhall
Ferrari|250 GTO|IT|1962|1964|
Ferrari|Enzo|IT|2002|2004|
Ferrari|458 Italia|IT|2009|2015|
Ferrari|Daytona|IT|1968|1973|365 gtb4
Lamborghini|Diablo|IT|1990|2001|
Lamborghini|Aventador|IT|2011|2022|
Lamborghini|Huracán|IT|2014|2024|huracan
Fiat|Panda|IT|1980||
Alfa Romeo|Giulia|IT|1962||
Alfa Romeo|Spider|IT|1966|1993|duetto
Lancia|Delta|IT|1979|2014|integrale
Pagani|Zonda|IT|1999|2019|
Aston Martin|DB5|UK|1963|1965|bond
Aston Martin|DB9|UK|2004|2016|
Lotus|Elise|UK|1996|2021|
Lotus|Esprit|UK|1976|2004|
Jaguar|XJ|UK|1968|2019|
Jaguar|F-Type|UK|2013|2024|
MG|MGB|UK|1962|1980|
Triumph|Spitfire|UK|1962|1980|
McLaren|P1|UK|2013|2015|
Bentley|Continental GT|UK|2003||
Land Rover|Discovery|UK|1989||landrover
Rolls-Royce|Cullinan|UK|2018||rolls royce
Mini|Hatch (modern)|UK|2001||cooper new mini bmw
Citroën|DS|FR|1955|1975|citroen deesse
Citroën|Traction Avant|FR|1934|1957|citroen
Peugeot|206|FR|1998|2012|
Peugeot|504|FR|1968|1983|
Renault|Clio|FR|1990||
Renault|4|FR|1961|1994|r4
Renault|Twingo|FR|1992|2024|
Bugatti|Chiron|FR|2016|2024|
Toyota|Supra|JP|1978||
Toyota|Land Cruiser|JP|1951||
Toyota|Corolla|JP|1966||
Toyota|Camry|JP|1982||
Toyota|2000GT|JP|1967|1970|
Toyota|Hilux|JP|1968||
Nissan|Z (Fairlady Z)|JP|1969||240z 350z datsun
Nissan|Skyline|JP|1957||
Nissan|Silvia|JP|1965|2002|s13 240sx
Honda|Civic|JP|1972||type r
Honda|S2000|JP|1999|2009|
Honda|Accord|JP|1976||
Mazda|RX-7|JP|1978|2002|
Mazda|RX-8|JP|2003|2012|
Mitsubishi|Pajero|JP|1982|2021|montero shogun
Subaru|Forester|JP|1997||
Lexus|LFA|JP|2010|2012|
Suzuki|Jimny|JP|1970||
Volvo|P1800|SE|1961|1973|
Volvo|XC90|SE|2002||
Saab|99|SE|1968|1984|
Koenigsegg|Agera|SE|2010|2018|
Hyundai|Pony|KR|1975|1990|
Kia|Soul|KR|2008||
Trabant|601|DE|1964|1990|trabi
Lada|Niva|RU|1977||
Lada|Riva|RU|1980|2012|2107 zhiguli
Škoda|Octavia|CZ|1996||skoda
Tata|Nano|IN|2008|2018|
Holden|Commodore|AU|1978|2020|"""


COUNTRIES = {"US", "DE", "IT", "UK", "FR", "JP", "SE", "KR", "CZ", "RU", "IN", "AU", "AT", "ES", "RO", "RS"}
FIXED_IDS = {("BMW", "3 Series"): "bmw-3", ("Toyota", "Corolla"): "corolla"}

def nameplate_lines():
    extra = open("nameplates.txt", encoding="utf-8").read().splitlines()
    return DECOYS.strip().splitlines() + [l for l in extra if l.strip() and not l.startswith("#")]

def catalog():
    """Every guessable nameplate: [id, make, model, country, first year, last year or 0, aliases]."""
    cars = [[cid, a[0], a[1], a[2], a[3], END.get(cid, 0), a[7]] for cid, a in ANSWERS.items()]
    for line in nameplate_lines():
        make, model, country, year, end, aliases, *rest = line.split("|")
        cid = rest[0] if rest else FIXED_IDS.get((make, model), (make + "-" + model).lower().replace(" ", "-"))
        cars.append([cid, make, model, country, int(year), int(end or 0), aliases])
    ids = [c[0] for c in cars]
    assert len(ids) == len(set(ids)), "duplicate ids: " + str({i for i in ids if ids.count(i) > 1})
    for c in cars: assert c[3] in COUNTRIES, c
    return cars

def variants():
    """Reviewed extra puzzles: photos fetched by fetch_variants.py, focus points from variants_focus.txt."""
    if not os.path.exists("variants_focus.txt"): return []
    meta = json.load(open("variants_credits.json", encoding="utf-8"))
    out = []
    for line in open("variants_focus.txt", encoding="utf-8"):
        line = line.split("#")[0].strip()
        if not line: continue
        pid, fx, fy, *cap = line.split(None, 3)
        m = meta[pid]
        out.append({"id": pid, "car": m["car"], "year": m["year"], "fx": float(fx), "fy": float(fy),
                    "pictured": cap[0] if cap else m["pictured"], "img": f"img/v/{pid}.jpg", "credit": m})
    return out

# Play order. Rounds already published keep their puzzle (saved games refer to round numbers);
# everything after is re-planned so the same nameplate never comes back within SPACING days.
SPACING, MAKE_SPACING = 30, 3
def schedule(puzzles, today_round):
    cars = {p["id"]: p["car"] for p in puzzles}
    make = {c[0]: c[1] for c in catalog()}
    old = json.load(open("schedule.json")) if os.path.exists("schedule.json") else []
    keep = [pid for pid in old[:today_round + 1] if pid in cars]
    rest = sorted(set(cars) - set(keep))
    rnd = random.Random(20261201); rnd.shuffle(rest)
    order = list(keep)
    while rest:
        def ok(pid, sp, msp):
            recent = order[-sp:] if sp else []
            if cars[pid] in {cars[r] for r in recent}: return False
            return make[cars[pid]] not in {make[cars[r]] for r in (order[-msp:] if msp else [])}
        for sp, msp in ((SPACING, MAKE_SPACING), (SPACING, 1), (SPACING // 2, 0), (5, 0), (0, 0)):
            pick = next((p for p in rest if ok(p, sp, msp)), None)
            if pick: break
        order.append(pick); rest.remove(pick)
    return order

if __name__ == "__main__":
    import datetime
    from PIL import Image
    cars = catalog()
    ids = {c[0] for c in cars}
    puzzles = {}
    for cid, (make, model, country, year, fx, fy, pictured, aliases, accept) in ANSWERS.items():
        assert year <= ACTUAL[cid] <= END.get(cid, 2026), cid
        c = credits[cid]
        puzzles[cid] = {"id": cid, "car": cid, "img": f"img/{cid}.jpg", "fx": fx, "fy": fy, "year": ACTUAL[cid],
                        "pictured": pictured, "accept": accept, "artist": c["artist"], "license": c["license"], "page": c["page"]}
    byid = {c[0]: c for c in cars}
    for v in variants():
        car = byid[v["car"]]
        assert car[4] <= v["year"] <= (car[5] or 2026), (v["id"], v["year"], car)
        c = v["credit"]
        puzzles[v["id"]] = {"id": v["id"], "car": v["car"], "img": v["img"], "fx": v["fx"], "fy": v["fy"], "year": v["year"],
                            "pictured": v["pictured"], "accept": [], "artist": c["artist"], "license": c["license"], "page": c["page"]}
    for p in puzzles.values():
        assert p["car"] in ids, p["id"]
        for a in p["accept"]: assert a in ids, a
    epoch = datetime.date(2026, 12, 1)
    today_round = max(1, (datetime.date.today() - epoch).days + 1)
    order = schedule(list(puzzles.values()), today_round)
    json.dump(order, open("schedule.json", "w"), indent=0)
    shutil.rmtree("site/p", ignore_errors=True); os.makedirs("site/p")
    out = []
    for pid in order:
        p = dict(puzzles[pid]); img = p.pop("img")
        h = hashlib.sha1(("dd-" + pid).encode()).hexdigest()[:12]
        shutil.copyfile(img, f"site/p/{h}.jpg")
        p["w"], p["h"] = Image.open(img).size
        p["src"] = f"p/{h}.jpg"
        out.append(p)
    data = "const CARS=" + json.dumps(cars, ensure_ascii=False) + ";\nconst PUZZLES=" + json.dumps(out, ensure_ascii=False) + ";"
    page = open("index.src.html").read().replace("/*DATA*/", data)
    open("site/index.html", "w").write(page)
    print(len(cars), "cars,", len(out), "puzzles,", len({p["car"] for p in out}), "answer nameplates")
