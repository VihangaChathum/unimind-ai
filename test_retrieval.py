import numpy as np

from ingest import ingest, sample
from retrieval import search


def test_search():
    a, _ = ingest(sample(), "a", "ML")
    b, _ = ingest(sample(), "b", "Other")
    assert search(b + a, "ML", "overfitting") == [a[1]]
    assert not search(a, "ML", "volcano")

    class Encoder:
        def encode(self, texts, normalize_embeddings):
            assert normalize_embeddings and len(texts) == 5
            return np.array([[1, 0], [0, 1], [1, 0], [0, 1], [-1, 0]])

    assert search(b + a, "ML", "memorization", encoder=Encoder()) == [a[1]]
