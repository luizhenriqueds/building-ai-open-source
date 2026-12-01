RERANK_INSTRUCTION = (
    "Given a real estate search query in English, judge whether the property listing "
    "matches the buyer's intent."
)

SYSTEM_PROMPT = (
    "Judge whether the Document meets the requirements based on the Query and the Instruct "
    'provided. Note that the answer can only be "yes" or "no".'
)


def build_rerank_prompt(query: str, document: str) -> str:
    """Build the Qwen3-Reranker prompt for one query and listing pair.

    Args:
        query: The buyer's search text.
        document: The property's search text.
    """
    return (
        f"<|im_start|>system\n{SYSTEM_PROMPT}<|im_end|>\n"
        f"<|im_start|>user\n<Instruct>: {RERANK_INSTRUCTION}\n<Query>: {query}\n"
        f"<Document>: {document}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    )
