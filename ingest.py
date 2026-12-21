import sys
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from reportlab.pdfgen.canvas import Canvas

LIMIT = 10 * 1024**2
LESSONS = [
    ("Gradient descent", "Gradient descent updates weights to minimize loss."),
    (
        "Overfitting",
        "Overfitting occurs when training accuracy is high but test accuracy is low.",
    ),
    (
        "Cosine similarity",
        "Cosine similarity measures the angle between vectors using a normalized dot product.",
    ),
    ("Recall", "Recall divides true positives by the number of actual positives."),
]


def sample():
    buf = BytesIO()
    pdf = Canvas(buf, pagesize=(600, 320), invariant=True)
    for i, (title, body) in enumerate(LESSONS, 1):
        pdf.setFillColorRGB(0.05, 0.4, 0.4)
        pdf.drawString(
            35,
            270,
            f"UNIMIND    /    MACHINE LEARNING                                     LESSON  0{i}",
        )
        pdf.setFont("Helvetica-Bold", 24)
        pdf.drawString(35, 190, title)
        pdf.setFillColorRGB(0.1, 0.15, 0.25)
        pdf.setFont("Helvetica", 12)
        pdf.drawString(35, 145, body)
        pdf.showPage()
    pdf.save()
    return buf.getvalue()


@dataclass(frozen=True)
class Chunk:
    subject: str
    document: str
    filename: str
    page: int
    id: str
    text: str


def pages(data):
    if not data:
        raise ValueError("Empty file.")
    if len(data) > LIMIT:
        raise ValueError("PDF exceeds 10 MiB.")
    try:
        reader = PdfReader(BytesIO(data))
        encrypted = reader.is_encrypted
        count = 0 if encrypted else len(reader.pages)
    except Exception as exc:
        raise ValueError("Corrupt or invalid PDF.") from exc
    if encrypted:
        raise ValueError("Encrypted PDF. Upload an unlocked copy.")
    if not count:
        raise ValueError("Empty PDF without pages.")
    result = []
    for i in range(count):
        try:
            result.append((reader.pages[i].extract_text() or "").strip())
        except Exception:  # noqa: BLE001 - malformed pages can raise parser-specific errors
            result.append("")
    if not any(result):
        raise ValueError("No readable text. Blank or image-only PDF. OCR unavailable.")
    return result


def ingest(data, name, subject):
    doc = sha256(data).hexdigest()
    chunks, missing = [], []
    for number, page in enumerate(pages(data), 1):
        words = page.split()
        if not words:
            missing.append(number)
        for start in range(0, len(words), 100):
            chunks.append(
                Chunk(
                    subject,
                    doc,
                    name,
                    number,
                    f"{doc}-{number}-{start}",
                    " ".join(words[start : start + 120]),
                )
            )
            if start + 120 >= len(words):
                break
    return chunks, missing


if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            data = sample()
            with open("sample.pdf", "xb") as f:
                f.write(data)
        else:
            with Path(sys.argv[1]).open("rb") as f:
                data = f.read(LIMIT + 1)
        for n, t in enumerate(pages(data), 1):
            print(f"Page {n}", t or "[Unreadable page]", sep="\n")
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
