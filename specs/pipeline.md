# Pipeline

Run from `batch-pipelines/` with `uv run pipeline <stage>`, in this order. Stages share state only through Postgres and `data/`, and every stage is safe to re-run.

| # | Stage | Reads | Writes |
|---|---|---|---|
| 1 | `sample` | CAIXA CSV | `sample/properties.csv` |
| 2 | `load` | the sample CSV | `properties` |
| 3 | `crawl` | CAIXA detail pages | page fields, `data/images/<id>.jpg` |
| 4 | `geocode` | address, neighborhood, city | lat, lon, precision, confidence |
| 5 | `pois` | Overpass | `pois`, `property_poi` |
| 6 | `visual` | the photo | visual score, age, note, ratings |
| 7 | `embed` | the property row | `embed_text`, `property_embeddings` |

`pipeline gpu` runs 6 and 7 on another machine (see `operations.md`).

## sample
- Downloads the CAIXA list, falling back to the latest local file if blocked.
- Keeps properties with a link and an address that are not land (`Terreno`, `Gleba`, `Gleba Urbana`).
- Draws 100 (`SAMPLE_SIZE`) stratified by type and state, split by largest remainder, seed 42. Running it overwrites the committed sample.

## load
Upserts the sample rows. Only sample columns are written, so enrichment is never overwritten.

## crawl
- Renders each property page with Crawl4AI (headless Chromium) and downloads the main photo.
- Extracts bedrooms, areas, occupancy, address and auction date with regular expressions.
- Detects the Radware bot page and retries (max 3 retries, 2 sessions, 1-2.5 s delay). It does not bypass the CAPTCHA.
- Only properties without a photo are crawled.

## geocode
- Nominatim at 1 request per second, cached in `data/cache/geocode.json`.
- Precision ladder: street, then neighborhood, then city. Confidence 0.9, 0.5, 0.3.
- A hit must be within 25 km of the city point. A new result only replaces a lower confidence.

## pois
- One Overpass query per state, cached as JSON. Categories: hospital, school, pharmacy, bank, restaurant, cafe, university, police, bus station, supermarket, shopping center, park.
- `property_poi` is rebuilt every run: the 10 nearest places per category within 5 km, with distance in meters.

## visual
- Sends the photo to `qwen3.5:9b` (Ollama) with a strict JSON schema, temperature 0, seed 42.
- Answer: `is_property_photo`, ratings 0-10 for facade, condition, standard and surroundings, an age class (new, intermediate, old, unknown), age range in years, and a note.
- Score 0-100 = weighted ratings (facade 0.40, condition 0.35, standard 0.10, surroundings 0.15) times 10. It is null when the photo does not show the property.
- Only properties with no assessment yet; one commit per property.

## embed
- Builds one text per property (see `search.md`) and embeds it with `qwen3-embedding:0.6b`, L2-normalised, `halfvec(1024)`, in batches of 32.
- Re-embeds only new or changed text.
- Size and price labels are percentiles within the property type: size cuts 33 and 67 (pequeno, médio, grande), price cuts 40 and 80 (popular, médio, alto).
