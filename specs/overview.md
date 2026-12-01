# Overview

BidRank is an AI real-estate search demo for CAIXA auction properties in Brazil, built only with open-source tools. Users search by text, filters or map. Each property has a score from its photo and a list of nearby places.

## Scope
- 100 properties: a stratified sample of the public CAIXA list, committed to the repo. Land is excluded.
- Data is Portuguese; the interface and search queries are English.
- Everything runs locally: Postgres, models, geocoding and maps. No paid APIs.

## Stack
| Layer | Tools |
|---|---|
| Data | Supabase local Postgres, pgvector, PostGIS |
| Pipeline | Python 3.11, uv, Typer, SQLAlchemy 2, Crawl4AI |
| Models | Ollama: `qwen3-embedding:0.6b`, `qwen3.5:9b`, `Qwen3-Reranker-0.6B` |
| External data | Nominatim (geocoding), Overpass (places), OpenStreetMap tiles |
| API | FastAPI |
| Frontend | Next.js 15, React 19, Tailwind v4, shadcn/ui, Leaflet |
| Orchestration | Airflow in Docker; optional Lightning AI GPU step |

## Architecture
```mermaid
flowchart LR
    CAIXA[CAIXA site] --> PIPE[Pipeline stages]
    NOM[Nominatim] --> PIPE
    OVP[Overpass] --> PIPE
    PIPE <--> OLL[Ollama]
    PIPE --> DB[(Postgres)]
    DB <--> API[FastAPI]
    API <--> OLL
    UI[Next.js] <-->|JSON| API
```
The pipeline fills Postgres once. At query time the API embeds the text, runs one SQL function, then reranks with Ollama.

## Repo layout
| Folder | Contents |
|---|---|
| `batch-pipelines/pipeline/` | CLI, shared code in `common/`, one package per stage in `stages/` |
| `batch-pipelines/api/` | FastAPI app |
| `batch-pipelines/prompts/` | Model prompts |
| `batch-pipelines/sample/` | The committed 100-property sample |
| `supabase/migrations/` | Schema and search function |
| `frontend/` | Search page, detail page, maps |
| `airflow/` | Docker setup and the DAG |

## Conventions
Small PRs, one branch per step, minimal code. Python style and frontend rules are in `AGENTS.md`.
