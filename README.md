# Daily Detail

A daily car-guessing game: one zoomed-in photo a day, five guesses, and each miss zooms out.

Live preview (claude.ai artifact): https://claude.ai/artifact/Nz196G5sZUVAY8r2TtokWL

## Layout

- `index.src.html`: the game page (HTML, CSS, JS). `/*DATA*/` is replaced at build time.
- `build.py`: the car catalog (answers with focal points + decoys). Writes `site/`.
- `fetch.py`: downloads each answer's Wikipedia lead photo and license into `src/` + `credits.json`.
- `sheets.py`: resizes `src/` → `img/` (2000 px) and draws gridded contact sheets for picking focal points.
- `crops.py`: renders every answer's 6× and 4× opening crop into `sheets/` to check they're fair.
- `site/`: the deployable output (`index.html` + `p/` photos with hashed names). Not tracked in git: run `build.py`, then drop this folder on Netlify.
- `nameplates.txt`: extra guessable nameplates (same format as `DECOYS` in `build.py`).
- `variants_spec.txt` → `discover.py` + `discover3.py` → `variants_avail.json` → `plan.py` → `variants_plan.json` → `fetch_variants.py` → `img/v/` + `variants_credits.json`: the year-variant puzzle pipeline (see below).
- `variants_focus.txt`: reviewed variant puzzles with their opening focus point. Only photos listed here ship.
- `schedule.json`: the play order. `build.py` keeps every round up to today+1 as published and re-plans the rest.
- `test/dom-test.js`: headless jsdom run of the game logic. Run it on a copy of `site/index.html` with `route();` replaced by `window.__t={puzzleFor,get todayNum(){return todayNum},get S(){return S}};route();` (needs `npm i jsdom` in `test/`).

## Commands

```sh
.venv/bin/python -I build.py          # rebuild site/
.venv/bin/python -I crops.py          # preview opening crops in sheets/
```

## Adding a car

1. Add `"id": "Wikipedia article title"` to `ARTICLES` in `fetch.py`, run `python3 -I fetch.py`, then `.venv/bin/python -I sheets.py`.
2. Add the car to `ANSWERS` in `build.py` (make, model, country, first production year, focus x/y, pictured caption, aliases, also-accept ids), its photo's year to `ACTUAL`, and its last production year to `END` if it's no longer made.
3. Rebuild, check `crops.py` output for badges or blank panels, then redeploy `site/`.

Note: `fetch.py` overwrites `credits.json` with only the cars in `ARTICLES`, so keep every car in the list.
The fetch skips PNG lead photos (Supra, Land Cruiser were skipped for this reason).

## Year-variant puzzles

Extra puzzles show a nameplate in a specific model year (up to 15 per nameplate). Photos and years come from Wikimedia Commons year categories ("1969 Ford Mustang"), make-year categories ("1973 Porsche automobiles") or model-year file names.

```sh
.venv/bin/python -I discover.py      # Commons year categories per nameplate (slow; cached in cache/)
.venv/bin/python -I discover3.py     # fallback for nameplates still short of years
.venv/bin/python -I plan.py          # breadth-first year plan: round k = every nameplate's k-th year
.venv/bin/python -I fetch_variants.py 560   # download photos in plan order until 560 are on disk
.venv/bin/python -I review.py pending       # gridded sheets of unreviewed photos -> sheets/v_*.jpg
.venv/bin/python -I reject.py <pid>...      # bad photo: the next fetch run picks the next candidate
.venv/bin/python -I setfocus.py <pid> <fx> <fy>   # or append "pid fx fy" to variants_focus.txt
.venv/bin/python -I review.py crops         # opening 6x crops of reviewed variants -> sheets/vc_*.jpg
```

To add depth later, raise a nameplate's cap in `variants_spec.txt`, rerun `plan.py` and `fetch_variants.py <higher target>`, and review the new photos. Commons asks for a contact address in the User-Agent (`commons.py`); without one it allows about 10 requests a minute.
