"""Breadth-first year plan. Round k gives every nameplate (in variants_spec.txt order) its k-th puzzle, up to its cap.
A nameplate's first new year is its best-covered year on Commons; later ones are as far as possible from years
it already has, so different generations come before neighbouring years. Writes variants_plan.json in priority order."""
import json, re, sys, unicodedata
sys.path.insert(0, ".")
from commons import spec
import build

MIN_FILES = 3
avail = json.load(open("variants_avail.json", encoding="utf-8"))
rows = spec()
def pid_for(cid, year):
    s = unicodedata.normalize("NFKD", cid).encode("ascii", "ignore").decode()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-") + f"-{year}"

state = {}
for cid, cap, *_ in rows:
    years = {int(y): src for y, src in avail.get(cid, {}).items() if sum(s["n"] for s in src) >= MIN_FILES}
    have = [build.ACTUAL[cid]] if cid in build.ANSWERS else []
    state[cid] = {"cap": min(cap, 15), "years": years, "have": have, "new": []}

plan = []
for rnd in range(1, 16):
    for cid, *_ in rows:
        s = state[cid]
        if len(s["have"]) >= s["cap"] or len(s["have"]) >= rnd: continue
        left = [y for y in s["years"] if y not in s["have"]]
        if not left: continue
        score = lambda y: sum(x["n"] for x in s["years"][y])
        if not s["have"]:
            y = max(left, key=score)
        else:
            y = max(left, key=lambda y: (min(abs(y - h) for h in s["have"]), score(y)))
        s["have"].append(y)
        plan.append({"pid": pid_for(cid, y), "car": cid, "year": y, "round": rnd, "sources": s["years"][y]})
json.dump(plan, open("variants_plan.json", "w"), indent=0, ensure_ascii=False)
from collections import Counter
print(len(plan), "planned;", "per round:", dict(Counter(p["round"] for p in plan)))
print("no Commons year categories:", [cid for cid, s in state.items() if not s["years"]])
print("500th slot is in round", plan[499]["round"] if len(plan) >= 500 else None)
