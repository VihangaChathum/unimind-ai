# UniMind • AI University Assistant

Find the lecture page behind an answer without scrolling through multiple PDFs. This single-student Streamlit app runs on localhost. Keyword search needs neither a model nor a network connection after setup.

## Windows quick start

From the repository in PowerShell, with Python 3.12 or newer installed, run

```powershell
python -m venv .venv
$p = ".\.venv\Scripts\python.exe"
& $p -m pip install -r requirements.txt
& $p ingest.py
& $p ingest.py sample.pdf
& $p -m streamlit run app.py --server.address 127.0.0.1
```

The first CLI command creates an original four-page synthetic PDF and prints its pages. It refuses to overwrite an existing file. Pass a path to read an existing PDF.

In the sidebar, choose Machine Learning and **Load synthetic sample**, or upload sample.pdf and click **Add to subject**. Select **Search Only**, ask “What is overfitting?” and click **Run**. Expect sample.pdf, PDF page 2 and a passage about training and test accuracy. Switch subjects to check isolation. Try “cosine similarity” for page 3.

## Optional local models

Install Ollama for Windows. Start the local service with `ollama serve` if it is stopped. In another terminal run `ollama pull qwen2.5:3b`. Choose that installed local model or enter another local tag in the sidebar. Use only locally hosted weights and disable cloud features in your Ollama installation. The app calls 127.0.0.1 on port 11434. Downloads require internet and disk space. CPU is sufficient, though inference can be slow.

- **Answer** — ask “What does gradient descent minimize?”
- **Summary** — enter “overfitting” for up to three cited extracts.
- **Quiz** — enter “recall”, try the question and expand **Reveal answer**.
- **Study agent** — try “Search for recall, plan my revision and draft a practice task.” Set days and minutes per day. Inspect the trace, then approve or discard the exact proposal. Saved tasks live only in this browser session.

For semantic retrieval run the following in a terminal with the same $p variable.

```powershell
& $p -m pip install -r requirements-semantic.txt
& $p evaluate.py --semantic
```

The first use downloads sentence-transformers/all-MiniLM-L6-v2. Enable **Semantic search** after setup. Inference uses CPU. Only the encoder is cached. Small collections are re-encoded per query to keep the scoring visible.

## Architecture

```text
app.py → ingest.py → session library of page chunks
                         ↓
              retrieval.py (subject first)
                 ├─ Search Only → excerpts
                 └─ rag.py → models.py → ID and quote checks → cited UI
app.py → agent.py ↔ models.py (Ollama or test stub)
            ├─ search_notes → retrieval.py
            ├─ make_study_plan → bounded daily schedule
            └─ draft_task → UI approval → session tasks
```

## Verification and evaluation

```powershell
& $p -m pytest -q
& $p -m pytest -q test_app.py
& $p evaluate.py
```

CI runs offline tests after dependency installation. AppTest executes the Streamlit entry point. Model decisions in tests are **stubs**. The six fixed evaluation cases in evaluate.py use only the synthetic sample. For each answerable query, Recall@2 is 1 if either of the first two chunks has the labeled PDF page. Absent questions have no target page, so we count empty result sets separately.

| Retriever | Exact Recall@2 | Paraphrase Recall@2 | Absent empty rate |
|---|---|---|---|
| Binary keyword cosine | 2/2 | 0/2 | 1/2 |
| MiniLM cosine | Unmeasured | Unmeasured | Unmeasured |

Keyword search missed “Which method changes parameters to reduce error?” and matched “test date” to test accuracy on page 2. On the verification machine, sentence-transformers 6.3.0 and CPU Torch 2.16.0 installed, but Windows refused to load torch._C with “An Application Control policy has blocked this file.” Use an approved environment for semantic evaluation. Keyword mode remains available. Run the semantic command to compare both on the same labels. Keep these cases held out from threshold tuning. These tiny results cannot estimate performance on real lectures.

## Limits and next steps

Use trusted files up to 10 MiB. Size limits do not protect against decompression bombs. Extraction can scramble columns, equations and tables. Blank pages are flagged. OCR is unavailable. Subject filtering organizes notes and provides no authentication. Refreshing or ending a session can erase notes and tasks.

Answers and summaries are extractive. The app abstains on missing hits, empty replies, invalid IDs and mismatched quotes. A real quote can be irrelevant or misleading. Check the context and quiz question yourself. Prompt instructions reduce injection risk but cannot ensure model compliance. Tool execution is independently restricted in Python. Plans rotate topics across available days and may omit excess topics.

See the [learning guide](docs/learning-guide.md) and [unimplemented extensions](docs/follow-ups.md).
