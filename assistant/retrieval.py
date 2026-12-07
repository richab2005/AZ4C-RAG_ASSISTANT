
import numpy as np
from assistant.embeddings import create_embeddings
from assistant.bm25_search import search_bm25


def hybrid_search(question, chunks, top_k=3):
    current = [c for c in chunks if c["status"] == "current"]

    # Semantic search
    texts = [{"text": c["text"]} for c in current]
    embeddings = create_embeddings(texts + [{"text": question}])

    scores = embeddings[:-1] @ embeddings[-1]
    semantic_rank = np.argsort(scores)[::-1]

    # BM25 keyword search
    bm25_results = search_bm25(question, current, len(current))

    # Reciprocal Rank Fusion
    rrf_scores = {}

    for rank, i in enumerate(semantic_rank):
        rrf_scores[i] = rrf_scores.get(i, 0) + 1 / (60 + rank + 1)

    for rank, chunk in enumerate(bm25_results):
        i = next(
            j for j, c in enumerate(current)
            if c["chunk_id"] == chunk["chunk_id"]
        )
        rrf_scores[i] = rrf_scores.get(i, 0) + 1 / (60 + rank + 1)

    ranked = sorted(rrf_scores, key=rrf_scores.get, reverse=True)

    return [current[i] for i in ranked[:top_k]]
