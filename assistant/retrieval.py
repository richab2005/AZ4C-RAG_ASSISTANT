
import re
import numpy as np

from assistant.embeddings import create_embeddings
from assistant.bm25_search import search_bm25


def normalize_words(text):
    """Normalize common plural forms for keyword matching."""
    words = re.findall(r"\b\w+\b", text.lower())

    normalized = []
    for word in words:
        if word == "leaves":
            word = "leave"
        elif word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
            word = word[:-1]

        normalized.append(word)

    return normalized


def hybrid_search(question, chunks, top_k=5):
    """Retrieve relevant current handbook chunks using hybrid search."""

    current = [
        chunk for chunk in chunks
        if chunk["status"] == "current"
    ]

    if not current:
        return []

    # 1. Semantic search
    texts = [{"text": chunk["text"]} for chunk in current]
    embeddings = create_embeddings(texts + [{"text": question}])

    scores = embeddings[:-1] @ embeddings[-1]
    semantic_rank = np.argsort(scores)[::-1]

    # 2. BM25 keyword search
    bm25_results = search_bm25(question, current, len(current))

    # 3. Reciprocal Rank Fusion
    rrf_scores = {}

    for rank, index in enumerate(semantic_rank):
        rrf_scores[index] = (
            rrf_scores.get(index, 0)
            + 1 / (60 + rank + 1)
        )

    for rank, chunk in enumerate(bm25_results):
        index = next(
            (
                j for j, item in enumerate(current)
                if item["chunk_id"] == chunk["chunk_id"]
            ),
            None
        )

        if index is not None:
            rrf_scores[index] = (
                rrf_scores.get(index, 0)
                + 1 / (60 + rank + 1)
            )

    # 4. Exact keyword overlap boost
    query_terms = set(normalize_words(question))

    for index, chunk in enumerate(current):
        chunk_terms = set(normalize_words(chunk["text"]))
        overlap = query_terms.intersection(chunk_terms)

        if overlap:
            rrf_scores[index] = (
                rrf_scores.get(index, 0)
                + 0.002 * len(overlap)
            )

    # 5. Rank all chunks
    ranked = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    # 6. Return top-k chunks
    return [
        current[index]
        for index in ranked[:top_k]
    ]
