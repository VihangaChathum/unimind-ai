# Future work

These extensions are unimplemented.

- Sinhala and Singlish evaluation — collect consented bilingual questions with page labels, spelling variants and unanswerable cases. Compare multilingual embeddings on a separate test split.
- OCR — detect scanned pages, preserve original page numbers and flag low-confidence text.
- Persistent indexing — key local vectors by document hash, chunk settings and encoder version. Support deletion and re-indexing.
- FastAPI — place an authenticated API around the tested Python functions with request limits and isolated workers.
- Per-user authorization — check ownership before every upload, retrieval and task operation. Test cross-user denial independently of subject selection.
