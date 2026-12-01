import pytest
from requests import RequestException

from api import ranking
from pipeline.common.ollama import yes_probability
from prompts.rerank import build_rerank_prompt


def test_yes_probability_merges_token_case_variants():
    candidates = [
        {"token": "yes", "logprob": -0.1},
        {"token": "Yes", "logprob": -3.0},
        {"token": "no", "logprob": -2.0},
        {"token": "The", "logprob": -1.0},
    ]
    assert 0.8 < yes_probability(candidates) < 0.9


def test_yes_probability_is_zero_without_a_verdict():
    assert yes_probability([{"token": "The", "logprob": -1.0}]) == 0.0


def test_prompt_carries_query_and_document():
    prompt = build_rerank_prompt("old house", "Casa antiga")
    assert "<Query>: old house" in prompt
    assert "<Document>: Casa antiga" in prompt


@pytest.fixture
def stub_texts(monkeypatch):
    monkeypatch.setattr(
        ranking.queries, "document_texts", lambda session, ids: {i: f"text {i}" for i in ids}
    )


def test_rerank_orders_by_score_and_drops_far_results(monkeypatch, stub_texts):
    monkeypatch.setattr(ranking, "rerank", lambda query, documents: [0.2, 0.95, 0.9])
    rows = [{"property_id": "a"}, {"property_id": "b"}, {"property_id": "c"}]
    result = ranking.rerank_rows(None, "query", rows)
    assert [row["property_id"] for row in result] == ["b", "c"]


def test_rerank_keeps_the_fused_order_when_the_model_is_down(monkeypatch, stub_texts):
    def fail(query, documents):
        raise RequestException("down")

    monkeypatch.setattr(ranking, "rerank", fail)
    rows = [{"property_id": "a"}, {"property_id": "b"}]
    assert ranking.rerank_rows(None, "query", rows) == rows
