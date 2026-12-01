# Frontend

Next.js 15 (App Router), React 19, TypeScript, Tailwind v4, shadcn/ui (Base UI), lucide-react, Leaflet 1.9 with `leaflet.markercluster` 1.5.3. The API address comes from `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`).

## Pages
| Route | Shows |
|---|---|
| `/` | search bar, filters, ranked cards, clustered map |
| `/property/[id]` | photo, facts, price card, visual score with note and ratings, nearby places with a map |

## Search page behavior
- The URL is the single source of truth for filters. Keys match the API: `q`, `type`, `uf`, `max_price`, `min_bedrooms`, `min_visual_score`, `poi_cat`, `poi_radius_m`. Defaults are omitted, and reloading restores the controls.
- One fetch hook (`useApiGet`) calls `/properties?...`, keeps the previous data while loading and handles errors.
- Hovering a card highlights its map marker.
- Zooming the map narrows the cards to the visible area in the browser, with no new request ("N of 100 in map view"). The map area is not in the URL.
- Filters: type, state, max price (up to R$ 1,000,000), bedrooms (1-4), minimum visual score (steps of 10, up to 90), a nearby place category with a radius (1, 2 or 5 km).

## Detail page
Facts and description, price card (sale value, appraised value, discount, link to CAIXA), visual panel (score ring, age, note with read more, four rating bars), nearby places (category chips, list, map with an expand button).

## Code layout
Small single-purpose files, logic in hooks and lib:
- `app/` pages and layout, `components/search`, `components/property`, `components/map`, `components/ui` (shadcn).
- `hooks/` (`use-api-get`, `use-search-filters`), `lib/` (config, formatting, filter parsing, map bounds, place icons).

## Design
- Calm paper background, dense listing rows, one orange accent for everything active.
- Tokens are CSS variables in `app/globals.css` (oklch): background `98% 0.006 85`, foreground `19% 0.01 60`, primary orange `70% 0.185 50`, brand text `50% 0.17 44`, border `88% 0.008 80`, radius `0.625rem`.
- Fonts: Host Grotesk for text, Atkinson Hyperlegible Mono for numbers.
- Every data view has loading, empty and error states. The layout works at 390 px with no horizontal scroll.
