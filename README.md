# real estate aggregator

pulls apartment listings from several sources, merges the duplicates, rewrites the messy multi-language descriptions into clean unified copy with gemini, and serves it through a fastapi backend and a react + tailwind frontend with filters and a detail view

## the problem

anyone flat-hunting in a city like tashkent has to watch several sites, each with a different layout, the same apartment posted twice at slightly different prices, and descriptions that are a wall of abbreviations in mixed russian and transliteration ("2 komn 54m2 3/4 kirpich chistaya prodaja"), comparing options across sites by hand is slow and error-prone

## what it does

- modular scraper, each source has its own css selectors so a new site is a config entry not new code, the demo ships two local pages with different markup (spans vs table cells)
- deduplication, the same flat on two sites is merged with a heuristic (same district and rooms, area within 2 m2, price within 5%), keeping the better price and remembering both sources
- ai descriptions, gemini turns the combined raw text of each listing into a clean english paragraph plus a one-line card summary, all listings in one batched call, with a key-rotating client to survive free-tier daily limits
- fastapi backend, `/listings` with filters, `/listings/{id}`, `/meta`, sqlite storage
- react + tailwind frontend, a responsive grid of cards (photo, price, ai summary, source badges), filters up top, and a click-through detail modal, a merged listing shows both source badges

## result

ran live end to end on two demo tashkent sources, 15 raw listings collapsed to 12 unique with 3 merged across sources

![screenshot](docs/screenshot.png)

the merged mirzo ulugbek flat shows both source badges and takes the lower price, and the messy raw text ("1 комн 42м2 новостройка panoramnye okna") became "modern 1-room new build with fresh renovation, panoramic windows, and parking"

## run it

```
# backend
cd backend
pip install -r requirements.txt
cp ../.env.example ../.env     # add GEMINI_API_KEYS (one or more, comma-separated)
python make_demo_sources.py
python ingest.py               # scrape -> dedup -> ai descriptions -> sqlite

# frontend (needs node)
cd ../frontend
npm install
npm run build

# run, the backend serves the api and the built ui
cd ../backend
uvicorn main:app --port 8000   # open http://localhost:8000/
```

demo data is synthetic but realistic for tashkent, real property sites are usually javascript-rendered so the scraper is modular to target one that permits it

## files

```
backend/
  scraper.py                modular multi-source scraper
  dedup.py                  merge the same flat across sources
  description_generator.py  batched gemini clean descriptions
  gemini_client.py          rotating multi-key gemini client
  db.py / models.py         sqlite storage + data model
  ingest.py                 the pipeline (run once to populate)
  main.py                   fastapi, serves the ui
frontend/                   vite + react + tailwind (grid, filters, detail modal)
```
