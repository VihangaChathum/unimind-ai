import sys

from ingest import ingest, sample
from retrieval import local_encoder, search

CASES = [
    ("exact", "gradient descent", 1),
    ("exact", "cosine similarity", 3),
    ("paraphrase", "Which method changes parameters to reduce error?", 1),
    (
        "paraphrase",
        "Why does my classifier memorize examples and fail on unseen data?",
        2,
    ),
    ("absent", "What is the capital of Japan?", None),
    ("absent", "What is the test date?", None),
]


def evaluate(encoder=None):
    print("MiniLM" if encoder is not None else "Keyword")
    chunks, _ = ingest(sample(), "sample.pdf", "ML")
    for group in ("exact", "paraphrase", "absent"):
        hits = []
        for kind, q, target in CASES:
            if kind != group:
                continue
            found = [c.page for c in search(chunks, "ML", q, 2, encoder)]
            ok = target in found if target else not found
            hits.append(ok)
            if not ok:
                print("MISS", q, "expected", target, "got", found)
        print(
            group,
            "Recall@2" if group != "absent" else "empty rate",
            sum(hits),
            "/",
            len(hits),
        )


if __name__ == "__main__":
    evaluate()
    if "--semantic" in sys.argv:
        evaluate(local_encoder())
