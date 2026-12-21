import re
from math import sqrt

STOP = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "by",
    "do",
    "does",
    "for",
    "how",
    "i",
    "in",
    "is",
    "it",
    "of",
    "on",
    "the",
    "to",
    "what",
    "when",
    "which",
    "why",
    "with",
}


def tokens(text):
    return set(re.findall(r"\w+", text.casefold())) - STOP


def search(chunks, subject, query, k=3, encoder=None):
    pool = [c for c in chunks if c.subject == subject]
    if not pool or not query.strip():
        return []
    if encoder is None:
        q = tokens(query)
        scores = [
            len(q & t) / sqrt(max(1, len(q) * len(t)))
            for t in map(tokens, (c.text for c in pool))
        ]
        threshold = 0
    else:
        vectors = encoder.encode(
            [query] + [c.text for c in pool], normalize_embeddings=True
        )
        scores = vectors[1:] @ vectors[0]
        threshold = 0.32
    ranked = sorted(zip(scores, pool), key=lambda pair: -pair[0])
    return [c for score, c in ranked if score > threshold][:k]


def local_encoder():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
