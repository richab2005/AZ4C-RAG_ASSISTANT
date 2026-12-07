
import re
from rank_bm25 import BM25Okapi


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def search_bm25(question, chunks, top_k=3):
    current_chunks = [
        chunk for chunk in chunks
        if chunk["status"] == "current"
    ]

    corpus = [
        tokenize(chunk["text"])
        for chunk in current_chunks
    ]

    model = BM25Okapi(corpus)
    query = tokenize(question)

    scores = model.get_scores(query)
    top_indices = scores.argsort()[::-1][:top_k]

    return [current_chunks[i] for i in top_indices]
