from hashlib import sha256
from io import BytesIO

import pytest
from pypdf import PdfReader, PdfWriter

from ingest import LIMIT, ingest, pages, sample


def test_metadata():
    data = sample()
    c, m = ingest(data, "notes.pdf", "ML")
    assert not m and [x.page for x in c] == [1, 2, 3, 4]
    assert c[1].subject == "ML" and c[1].filename == "notes.pdf"
    assert len({x.id for x in c}) == 4 and c[0].document == sha256(data).hexdigest()
    assert "Overfitting" not in c[0].text


def test_mixed():
    w = PdfWriter()
    w.add_blank_page(100, 100)

    def dump():
        b = BytesIO()
        w.write(b)
        return b.getvalue()

    with pytest.raises(ValueError, match="image-only"):
        pages(dump())
    w.add_page(PdfReader(BytesIO(sample())).pages[0])
    c, m = ingest(dump(), "x", "ML")
    assert m == [1] and c[0].page == 2
    w.encrypt("secret")
    with pytest.raises(ValueError, match="Encrypted"):
        pages(dump())


@pytest.mark.parametrize(
    "data,msg",
    [(b"", "Empty"), (b"bad", "Corrupt"), (b"x" * (LIMIT + 1), "exceeds")],
    ids=["empty", "invalid", "large"],
)
def test_bad(data, msg):
    with pytest.raises(ValueError, match=msg):
        pages(data)


def test_overlap(monkeypatch):
    import ingest as pdf

    words = [str(n) for n in range(220)]
    monkeypatch.setattr(pdf, "pages", lambda data: [" ".join(words), "new page"])
    chunks, _ = pdf.ingest(b"sample", "a.pdf", "ML")
    assert len(chunks) == 3
    assert chunks[0].text.split()[-20:] == chunks[1].text.split()[:20]
    assert chunks[2].page == 2 and chunks[2].text == "new page"
