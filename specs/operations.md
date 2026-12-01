# Operations

## Setup
Needs Docker, [uv](https://docs.astral.sh/uv/), Node 22 and [Ollama](https://ollama.com).

```bash
uv tool install pre-commit && pre-commit install
supabase start && supabase db reset
ollama pull qwen3-embedding:0.6b && ollama pull qwen3.5:9b
ollama pull dengcao/Qwen3-Reranker-0.6B:F16
cd batch-pipelines && uv sync && uv run crawl4ai-setup
```

## Build the data
From `batch-pipelines/`, in order. `visual` is the slow one (about 30 minutes for 100 photos).
```bash
uv run pipeline load
uv run pipeline crawl
uv run pipeline geocode
uv run pipeline pois
uv run pipeline visual
uv run pipeline embed
```
`uv run pipeline sample` draws a new sample and overwrites the committed one.

## Run the app
```bash
cd batch-pipelines && uv run uvicorn api.main:app --reload   # API on :8000
cd frontend && npm install && npm run dev                    # UI on :3000
```

## Tests and checks
```bash
cd batch-pipelines && uv run pytest -q && uv run ruff check . && uv run ruff format --check .
cd frontend && npm run lint && npm run format:check && npm run build
```
CI (`.github/workflows/ci.yml`) runs the same checks on every pull request.

## Airflow
`docker compose -f airflow/docker-compose.yml up --build -d`, then open http://localhost:8080 and trigger `bidrank_pipeline` (manual only, one run at a time). One task per stage: `load`, `crawl`, `geocode`, `pois`, `visual`, `embed`; two retries with backoff and a timeout per task. The tasks run in the image's own virtualenv and reach the host's Supabase and Ollama. Stop with `down`.

## GPU step
`USE_GPU=true` replaces `visual` and `embed` with one `gpu` task (`uv run pipeline gpu`).
- `GPU_RUNNER=local` (default) runs the same job script in a local shell.
- `GPU_RUNNER=lightning` starts a Lightning AI Studio, runs the script there (installs uv and Ollama, pulls the models, runs both stages) and always stops it.
- The remote machine needs a reachable database (`DATABASE_URL`, or `PIPELINE_DATABASE_URL` for Airflow) and photos served over HTTP (`IMAGE_BASE_URL`). The Lightning path is not tested against a live account.

## Settings
| Variable | Default | Used for |
|---|---|---|
| `DATABASE_URL` | local Supabase, port 55322 | pipeline and API |
| `OLLAMA_HOST` | `http://localhost:11434` | all model calls |
| `EMBED_MODEL`, `VISUAL_MODEL`, `RERANK_MODEL` | see `.env.example` | models |
| `IMAGE_BASE_URL` | unset | read photos over HTTP instead of from `data/images` |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | frontend |
| `GPU_RUNNER`, `GPU_MACHINE`, `GPU_REPO`, `GPU_BRANCH`, `GPU_STUDIO_NAME` | `local`, `T4`, unset, `main`, `bidrank-gpu` | GPU step |
| `LIGHTNING_API_KEY`, `LIGHTNING_USER_ID`, `LIGHTNING_TEAMSPACE`, `LIGHTNING_ORG` or `LIGHTNING_USERNAME` | unset | Lightning access |
| `USE_GPU`, `PIPELINE_DATABASE_URL` | `false`, local | Airflow only |

## Known limitations
- `pipeline run-all` is planned but not implemented.
- `load` does not remove properties that left the sample.
- Visual scores cluster around a few values (42% of properties score 68.5), so the score separates bad from ordinary better than ordinary from good.
- The map area is not stored in the URL.
- Crawling depends on the CAIXA site, which may block automated requests.
