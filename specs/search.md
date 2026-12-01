# Search

One request: embed the query, run one SQL function (keyword + semantic, fused), rerank, cut. Filters apply before ranking.

## What is searched
Each property has one text, built by the `embed` stage and stored in `properties.embed_text`:
- Portuguese facts: type, size and price labels, area, land, bedrooms, parking, occupancy, neighborhood, city-state.
- The English photo note, as `Análise visual da foto: <note>`, only when the photo was scored.

Example: `Apartamento de porte pequeno, padrão médio. 41 m² de área construída. 2 quartos. Localizada no bairro X em CITY-SP. Análise visual da foto: The facade is clean ...`

## Steps
| Step | What happens |
|---|---|
| 1. Query vector | `qwen3-embedding:0.6b` embeds `Instruct: <task>\nQuery: <text>`; documents get no prefix |
| 2. Filters | type, state, max price (`sale_value`), min bedrooms, min visual score, place category within a radius (default 2000 m), map bounding box |
| 3. Semantic arm | cosine distance to `property_embeddings.embedding` |
| 4. Keyword arm | `websearch_to_tsquery('english')` ranked by `ts_rank_cd` on `fts` |
| 5. Fusion | Reciprocal Rank Fusion: sum of `1 / (60 + rank)` over both arms; the top 20 (`HYBRID_POOL`) continue |
| 6. Rerank | Qwen3-Reranker scores each (query, text) pair |
| 7. Cutoff | keep results whose score is within 0.25 (`RERANK_MARGIN`) of the best |

The task instruction is: "Given a real estate search query in English, retrieve the Portuguese property listings that best match the buyer's intent."

## Reranker
- Model `dengcao/Qwen3-Reranker-0.6B:F16` through Ollama `/api/generate`; there is no rerank endpoint, and the Q8 builds return flat scores.
- The prompt is the Qwen3-Reranker format (system verdict instruction, `<Instruct>`, `<Query>`, `<Document>`), raw, one token, temperature 0.
- Score is P(yes) from the first-token log probabilities, summing case variants of "yes" and "no".
- 4 pairs are scored in parallel. If Ollama fails, the hybrid order is returned and a warning is logged.

## Without text
Only filters apply. Results are ordered by discount, highest first, up to 100.

## Limits
- English queries match the Portuguese facts only through the embedding model; keyword matches work best on the English photo note.
- Numbers ("3 bedrooms") are weak in embeddings; filters are the reliable way.
- The reranker adds about one second per search on a quiet laptop.
