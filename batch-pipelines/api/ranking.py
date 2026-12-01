import logging

from requests import RequestException
from sqlalchemy.orm import Session

from api import queries
from api.config import RERANK_MARGIN
from pipeline.common.ollama import rerank

logger = logging.getLogger(__name__)


def rerank_rows(session: Session, query: str, rows: list[dict]) -> list[dict]:
    """Reorder search results with the reranker and drop the ones far behind the best.

    Keeps the original order if the reranker is unavailable.

    Args:
        session: Database session.
        query: The buyer's search text.
        rows: Candidate cards, best fused rank first.
    """
    texts = queries.document_texts(session, [row["property_id"] for row in rows])
    try:
        scores = rerank(query, [texts.get(row["property_id"], "") for row in rows])
    except RequestException as error:
        logger.warning("Rerank failed, keeping the fused order: %s", error)
        return rows
    scored = [{**row, "rerank_score": score} for row, score in zip(rows, scores, strict=True)]
    scored.sort(key=lambda row: row["rerank_score"], reverse=True)
    return queries.keep_closest(scored, RERANK_MARGIN, "rerank_score")
