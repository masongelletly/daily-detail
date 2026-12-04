# Daily Detail

A daily car-guessing game: one zoomed-in photo a day, five guesses, and each miss zooms out.

Live preview (claude.ai artifact): https://claude.ai/artifact/Nz196G5sZUVAY8r2TtokWL

## Layout

- `index.src.html`: the game page (HTML, CSS, JS). `/*DATA*/` is replaced at build time.
- `build.py`: the car catalog (answers with focal points + decoys). Writes `site/`.
- `fetch.py`: downloads each answer's Wikipedia lead photo and license into `src/` + `credits.json`.
- `sheets.py`: resizes `src/` → `img/` (2000 px) and draws gridded contact sheets for picking focal points.
- `crops.py`: renders every answer's 6× and 4× opening crop into `sheets/` to check they're fair.
- `site/`: the deployable output (`index.html` + `p/` photos with hashed names). Drop this folder on Netlify.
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
