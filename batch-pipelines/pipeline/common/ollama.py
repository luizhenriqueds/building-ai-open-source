import base64
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from pipeline.common.config import (
    EMBED_MODEL,
    OLLAMA_HOST,
    REQUEST_TIMEOUT_SECONDS,
    RERANK_MODEL,
    RERANK_WORKERS,
    VISUAL_MODEL,
    VISUAL_NUM_CTX,
    VISUAL_SEED,
    VISUAL_TEMPERATURE,
    VISUAL_TIMEOUT_SECONDS,
)
from prompts.rerank import build_rerank_prompt


def embed(texts: list[str]) -> list[list[float]]:
    """Embed texts with Ollama and L2-normalize each vector.

    Args:
        texts: Texts to embed.
    """
    response = requests.post(
        f"{OLLAMA_HOST}/api/embed",
        json={"model": EMBED_MODEL, "input": texts},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    vectors = np.array(response.json()["embeddings"], dtype=float)
    return (vectors / np.linalg.norm(vectors, axis=1, keepdims=True)).tolist()


def describe_image(image: bytes, prompt: str, schema: dict) -> str:
    """Ask the vision model about an image and return its JSON answer.

    Args:
        image: Raw image bytes.
        prompt: Instruction for the model.
        schema: JSON schema the answer must follow.
    """
    message = {"role": "user", "content": prompt, "images": [base64.b64encode(image).decode()]}
    response = requests.post(
        f"{OLLAMA_HOST}/api/chat",
        json={
            "model": VISUAL_MODEL,
            "messages": [message],
            "format": schema,
            "stream": False,
            "think": False,
            "options": {
                "temperature": VISUAL_TEMPERATURE,
                "seed": VISUAL_SEED,
                "num_ctx": VISUAL_NUM_CTX,
            },
        },
        timeout=VISUAL_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["message"]["content"]


def yes_probability(top_logprobs: list[dict]) -> float:
    """Turn the first-token logprobs of a reranker answer into the probability of "yes".

    Args:
        top_logprobs: Candidate tokens with their log probabilities.
    """
    odds = {"yes": 0.0, "no": 0.0}
    for candidate in top_logprobs:
        token = candidate["token"].strip().lower()
        if token in odds:
            odds[token] += math.exp(candidate["logprob"])
    total = odds["yes"] + odds["no"]
    return odds["yes"] / total if total else 0.0


def score_pair(query: str, document: str) -> float:
    """Ask the reranker model how well a listing matches a query.

    Args:
        query: The buyer's search text.
        document: The property's search text.
    """
    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": RERANK_MODEL,
            "prompt": build_rerank_prompt(query, document),
            "raw": True,
            "stream": False,
            "logprobs": True,
            "top_logprobs": 20,
            "options": {"num_predict": 1, "temperature": 0},
        },
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return yes_probability(response.json()["logprobs"][0]["top_logprobs"])


def rerank(query: str, documents: list[str]) -> list[float]:
    """Score every document against the query, in the same order.

    Args:
        query: The buyer's search text.
        documents: Property search texts to score.
    """
    with ThreadPoolExecutor(RERANK_WORKERS) as pool:
        return list(pool.map(lambda document: score_pair(query, document), documents))
