# Data model

Postgres with `vector` and `postgis`. Schema in `supabase/migrations/0001_schema.sql`, search function in `0002` and `0003`.

## properties
One row per property, filled stage by stage.

| Group | Columns |
|---|---|
| From the CAIXA list | `property_id` (primary key), `property_type`, `uf`, `city`, `neighborhood`, `raw_address`, `appraised_value`, `sale_value`, `discount`, `modality`, `link`, `description`, `area_m2`, `land_area`, `bedrooms`, `parking_spots` |
| Crawl | `occupancy_status`, `auction_date`, `image_file` (the page also corrects address, areas, bedrooms) |
| Geocode | `lat`, `lon`, `geocode_precision` (street, neighborhood, city), `geocode_confidence`, `geom` (generated geography point) |
| Visual | `visual_score` (0-100), `visual_age`, `visual_note`, `visual_details` (JSON with the ratings) |
| Search | `embed_text`, `fts` (generated tsvector, `english`, over `embed_text`) |

## Other tables
| Table | Columns |
|---|---|
| `property_embeddings` | `property_id` (primary key, foreign key), `embedding halfvec(1024)` |
| `pois` | `id`, `osm_id` (unique), `category`, `name`, `lat`, `lon`, `geom` (generated) |
| `property_poi` | `property_id`, `poi_id`, `dist_m` (primary key on the pair) |

## Indexes
- GiST on `properties.geom` and `pois.geom`.
- HNSW on `property_embeddings.embedding` (cosine).
- GIN on `properties.fts`.

## Functions
- `search_properties(q_embedding, p_type, p_uf, p_max_price, p_min_bedrooms, p_min_visual, p_poi_cat, p_poi_radius_m, p_bbox, q_text)` returns up to 100 property cards. See `search.md`.
- `property_pois(p_id)` returns a property's places, nearest first.

## Notes
- Values keep the CAIXA language and case (`Casa`, `Apartamento`, uppercase cities without accents).
- Files outside the database: photos in `batch-pipelines/data/images/`, API caches in `batch-pipelines/data/cache/`. Both are gitignored.
