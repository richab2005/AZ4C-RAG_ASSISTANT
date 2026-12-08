
import re
from rank_bm25 import BM25Okapi


def normalize_word(word):
    word = word.lower()

    # Handle common plural forms
    if word == "leaves":
        return "leave"
    elif word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]

    return word


def tokenize(text):
    words = re.findall(r"\b\w+\b", text.lower())
    return [normalize_word(word) for word in words]


def search_bm25(question, chunks, top_k=3):
    current_chunks = [
        chunk for chunk in chunks
        if chunk["status"] == "current"
    ]

    if not current_chunks:
        return []

    corpus = [
        tokenize(chunk["text"])
        for chunk in current_chunks
    ]

    model = BM25Okapi(corpus)
    query = tokenize(question)

    scores = model.get_scores(query)
    top_indices = scores.argsort()[::-1][:top_k]

    return [current_chunks[i] for i in top_indices]
