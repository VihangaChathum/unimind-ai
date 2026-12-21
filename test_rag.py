from ingest import ingest, sample
from models import FakeModel
from rag import grounded


def test_grounding():
    chunks, _ = ingest(sample(), "sample.pdf", "ML")

    def run(source, answer):
        return grounded(
            "Answer",
            "overfitting",
            chunks,
            "ML",
            FakeModel({"items": [{"source": source, "answer": answer}]}),
        )

    assert not grounded("Answer", "volcano", chunks, "ML", FakeModel())
    assert not run("S9", chunks[1].text)
    assert not run("S1", "Overfitting always improves generalization.")
    assert run("S1", chunks[1].text)
    assert not grounded("Answer", "overfitting", chunks, "ML", FakeModel({"items": []}))


def test_summary_and_quiz():
    chunks, _ = ingest(sample(), "sample.pdf", "ML")
    item = {"source": "S1", "answer": chunks[3].text}
    for mode in ("Summary", "Quiz"):
        model = FakeModel({"items": [item], "question": "How is recall calculated?"})
        reply, sources = grounded(mode, "recall", chunks, "ML", model)
        assert sources[reply.items[0].source].page == 4
    assert not grounded("Quiz", "recall", chunks, "ML", FakeModel({"items": [item]}))
