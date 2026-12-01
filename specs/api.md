# API

FastAPI app in `batch-pipelines/api/`, run with `uv run uvicorn api.main:app` on port 8000. CORS allows `http://localhost:3000`, GET only.

## Endpoints
| Method and path | Returns |
|---|---|
| `GET /properties` | up to 100 property cards, best first |
| `GET /properties/{property_id}` | one property with its places; 404 if unknown |
| `GET /filters` | `types`, `ufs`, `poi_categories` for the filter controls |
| `GET /images/{file}` | property photos from `data/images/` |

## `GET /properties` parameters
| Name | Meaning |
|---|---|
| `q` | search text (keyword, semantic, rerank) |
| `type` | `Casa` or `Apartamento` |
| `uf` | state code |
| `max_price` | maximum sale value |
| `min_bedrooms` | minimum bedrooms |
| `min_visual_score` | minimum visual score |
| `poi_cat`, `poi_radius_m` | a place category within a radius (default 2000 m) |
| `bbox` | `minLon,minLat,maxLon,maxLat`; a malformed value returns 422 |

## Property card
`property_id`, `property_type`, `uf`, `city`, `neighborhood`, `raw_address`, `sale_value`, `appraised_value`, `discount`, `area_m2`, `bedrooms`, `parking_spots`, `lat`, `lon`, `geocode_precision`, `visual_score`, `visual_age`, `similarity`, `image_url`.

## Property detail
The card plus `modality`, `link`, `description`, `land_area`, `occupancy_status`, `auction_date`, `geocode_confidence`, `visual_note`, `visual_details` and `pois`.
- `visual_details`: `facade`, `condition`, `standard`, `surroundings` (0-10), `age_class`, `age_years_low`, `age_years_high`, `is_property_photo`, `note`.
- `pois`: `category`, `name`, `lat`, `lon`, `dist_m`, nearest first, up to 10 per category within 5 km.

## Layout
`routes.py` (endpoints), `queries.py` (calls the SQL functions and `keep_closest`), `ranking.py` (rerank), `params.py` (validation), `schemas.py` (responses), `config.py` (pool size and margin).
