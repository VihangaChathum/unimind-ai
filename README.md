# UniMind • AI University Assistant

UniMind helps students find answers in lecture PDFs and check the original page. Choose a subject, add your notes and ask a question. For example, “What is overfitting?” brings up the relevant passage, its filename and PDF page number. You can then turn the passage into a quiz or plan a revision session.

**Start with Search Only.** It runs locally on a CPU without an API key, Ollama or a model download. The built-in sample works even if you have no lecture PDFs.

[Run the app](#run-the-app) · [Try the sample](#try-the-sample) · [Study with your notes](#study-with-your-notes) · [Optional models](#optional-models) · [Troubleshooting](#troubleshooting) · [Developer guide](#developer-guide) · [Tests and evaluation](#tests-and-evaluation)

## Run the app

### Already set up on Windows

Open PowerShell in the folder containing `app.py`. If UniMind is already running, open [localhost:8501](http://127.0.0.1:8501). Otherwise run this command.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Keep that terminal open. Use the local URL printed by Streamlit if the browser does not open automatically. Press **Ctrl+C** in the terminal to stop the server. Use the same command next time.

### First installation on Windows

Install Python 3.12 or newer and Git. Internet access is needed to download the project and packages. If you already have the repository, open its root folder in PowerShell and skip the clone step.

```powershell
git clone --branch develop https://github.com/VihangaChathum/unimind-ai.git
cd unimind-ai
```

Create a virtual environment, install the [base dependencies](requirements.txt) and start the app.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

These commands call the environment’s Python directly. No activation script or PowerShell policy change is required.

## Try the sample

1. Choose **Machine Learning** in the sidebar and click **Load synthetic sample**. The app creates four original sample pages in memory.
2. Leave **Semantic search** unchecked and select **Search Only**.
3. Enter **What is overfitting?** under **Question or topic** and click **Run**.
4. Look for this result in the excerpt.

> **sample.pdf • PDF page 2**
>
> Overfitting occurs when training accuracy is high but test accuracy is low.

Try **gradient descent** for page 1, **cosine similarity** for page 3 or **recall** for page 4. Switch to an empty subject and run the same query. UniMind will ask you to add notes. Switch back to Machine Learning to use the sample again.

## Study with your notes

Select **Machine Learning**, **Databases**, **Networks** or **Other** for a custom subject. Choose a text-based PDF up to **10 MiB** and click **Add to subject**. Repeat for more files. Confirm the filenames in the sidebar before asking a question. Adding identical PDF bytes twice to one subject replaces the existing entry.

The sidebar counts PDFs and readable pages for the selected subject. Overlapping chunks on the same page count once.

Click **Remove PDF** under a filename to forget it in this subject. Your original file, other subjects and approved tasks remain unchanged.

In **Search Only**, adjust **Maximum results** from 1 to 10. The default is three. Other study modes keep their own retrieval limit.

Keyword results list **Matched terms** so you can see which words contributed to the score. Semantic search uses vector similarity and omits this list.

| Study mode | Example input | What you get | Requires Ollama |
|---|---|---|---|
| Search Only | What is overfitting? | Matching excerpts with filenames and pages | No |
| Answer | What does gradient descent minimize? | Quoted answers with source passages | Yes |
| Summary | Cosine similarity | Up to three relevant extracts with citations | Yes |
| Quiz | Recall | One question. Expand **Reveal answer** to see the answer and evidence | Yes |
| Study agent | Search for recall, plan my revision and draft a practice task. | A trace of the actions the model chose, which may include a schedule and a draft | Yes |

**Check the evidence.** Page numbers start at 1 and follow the PDF viewer’s page order. Printed slide numbers may differ. A quote can match the source exactly and still miss the point of your question. Read the surrounding passage before relying on it.

### Review a study plan or task

Choose **Study agent** with notes loaded. Set **Available days** (1–30) and **Minutes per day** (1–240). For example, three days at 20 minutes gives a 60-minute budget. Click **Run** and expand the entries in **Tool trace** to inspect arguments and results.

If **Review draft** appears, read the exact title. Choose **Approve and save this task** to add it to **Saved this session**, or **Discard** to reject it. Running again replaces the previous proposal. Changing the goal, subject or study budget clears the pending draft.

### Revision tools

Select multiple PDFs in the upload dialog to add them together. A bad file is identified by name and does not prevent the remaining files from loading.

With multiple files, **Source PDF** restricts retrieval across all modes. The short document hash distinguishes files with the same name.

With one file in scope, set **PDF page range** to include only the pages you want to study. Both endpoints are included.

Search results remain visible during unrelated interactions. Changing the query, filters, study mode or library clears them. Click **Run** to search again.

**Bookmark** saves a search excerpt with its source in **Subject bookmarks** for this session. Bookmarks span all files in that subject, regardless of the active filter. Removing a PDF clears its bookmarks.

Use **Download bookmarks** to keep a UTF-8 text file with the subject, filenames, pages and excerpts. Store the downloaded file privately.

Under **Study agent**, check a saved task to mark it complete. Uncheck it to reopen it. Drafts stay outside the checklist until approved.

The progress bar shows completed tasks out of all approved tasks for this subject. It resets with the session.

### Privacy and storage

UniMind is a single-student app. The [Streamlit configuration](.streamlit/config.toml) binds it to the local computer. Notes, results and approved tasks are temporary. Reloading the tab or restarting the server can clear them. Copy anything you want to keep. Subject filtering organizes notes and provides no login or access control.

Use trusted PDFs. The size limit cannot prevent every malicious PDF from consuming excessive memory. Keep private files out of Git. Keyword search runs locally. Semantic search encodes passages on the CPU. Ollama modes send your input and selected evidence or tool history to the local Ollama service. Use local model weights and disable cloud features before working with private material.

## Optional models

These options are independent. Semantic search changes how UniMind finds passages. Ollama selects quoted answers, creates quiz questions and chooses agent actions. You can use Ollama with keyword search.

### Ollama for answers, summaries, quizzes and the agent

Install Ollama for Windows. If its local service is stopped, run `ollama serve` in a separate PowerShell window. Leave that process running. In another window, download the example model once and check that it is installed.

```powershell
ollama pull qwen2.5:3b
ollama list
```

Enter the installed tag in **Local Ollama model**. The default is `qwen2.5:3b`. Try **Answer** with the sample question about gradient descent. Check the citation against page 1. The adapter uses `127.0.0.1:11434` with a 120-second request timeout. CPU generation can be slow.

### MiniLM for semantic search

From the repository root in another PowerShell window, install the [optional dependencies](requirements-semantic.txt) and run the comparison.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-semantic.txt
.\.venv\Scripts\python.exe evaluate.py --semantic
```

The first run downloads `sentence-transformers/all-MiniLM-L6-v2`. After the comparison succeeds, enable **Semantic search** in the sidebar. Model downloads require internet and disk space.

## Troubleshooting

| Symptom | What to do |
|---|---|
| Python or the virtual environment is missing | Check `python --version`. If your Windows launcher is `py`, use `py -3 -m venv .venv` and repeat the dependency installation. |
| Streamlit cannot find app.py | Open PowerShell in the repository root. Check `Test-Path .\app.py` returns `True`. |
| Port 8501 is busy | Check whether UniMind is already running. Otherwise append `--server.port 8502` to the launch command and open the printed URL. |
| Empty, corrupt or encrypted PDF | Export a readable, unlocked copy. Split files larger than 10 MiB. |
| No readable text or missing pages | Try selecting text in the PDF viewer. Scans need OCR outside UniMind. Mixed files list skipped pages. Columns, tables and equations may extract poorly. |
| No answer or an irrelevant match | Confirm the subject and filenames. Try **Search Only** with a distinctive term from the lecture. If a passage is missing, a model cannot cite it. |
| Ollama unavailable | Check `ollama list`, the service and the exact model tag. Use **Search Only** while troubleshooting. |
| Torch DLL blocked by Windows Application Control | Turn off **Semantic search**. Use an approved environment for PyTorch. The base app still works. |

## Developer guide

UniMind demonstrates two ways to build a study assistant. **Retrieval-augmented generation (RAG)** follows a fixed sequence to answer a question from retrieved text. The **study agent** lets the model choose the next allowed action after seeing prior results. Python validates the decisions and controls side effects.

```text
Streamlit UI (app.py)
  ├─ PDF → ingest.py → page chunks in session memory
  ├─ Search Only → retrieval.py → ranked excerpts
  ├─ Answer / Summary / Quiz
  │    └─ rag.py → retrieval.py → models.py → validate IDs and quotes → UI
  └─ Study agent → agent.py ↔ models.py
       ├─ search_notes → retrieval.py
       ├─ make_study_plan → daily schedule
       └─ draft_task → review in UI → approved session task
```

### Follow a question through the code

| File | Where to start | Design decision |
|---|---|---|
| [ingest.py](ingest.py) | `pages()`, `ingest()`, `Chunk` | pypdf reads one page at a time. Windows of 120 words overlap by 20 and stay on one page. Each chunk carries its subject, document hash, filename, page, ID and text. |
| [retrieval.py](retrieval.py) | `tokens()`, `search()`, `local_encoder()` | Filter by subject first. Keyword cosine compares sets of distinct words after stop-word removal. Semantic cosine uses normalized vectors and a score above 0.32. The encoder is cached, while passages are re-encoded per query. |
| [rag.py](rag.py) | `grounded()`, `Reply` | Give the model temporary source IDs and only the retrieved passages as evidence. Validate the response shape, source IDs and quote inclusion. Missing evidence or invalid citations trigger abstention. |
| [models.py](models.py) | `Ollama.ask()`, `FakeModel.ask()` | Keep local HTTP requests separate from application logic. Scripted responses let tests inspect prompts and decisions offline. |
| [agent.py](agent.py) | `TOOLS`, `run_agent()`, `Session.approve()` | Pydantic validates typed inputs. Stop after three calls, on invalid actions or on a repeated tool and arguments. Only the exact pending draft can be approved. |
| [app.py](app.py) | `add()`, `evidence()`, `st.session_state` | Manage subject libraries, display original excerpts and keep task approval under user control. |
| [evaluate.py](evaluate.py) | `CASES`, `evaluate()` | Compare retrievers against fixed page labels without involving a language model. |

The agent can only search notes, rotate topics across the available days and propose a task. Excess topics may be omitted. It has no shell, web, email or calendar tools. Prompts tell the model to treat uploaded text as untrusted. Prompt instructions cannot guarantee compliance, so Python enforces the tool allowlist and approval rule separately.

### Inspect extraction without Streamlit

```powershell
.\.venv\Scripts\python.exe ingest.py
.\.venv\Scripts\python.exe ingest.py sample.pdf
```

The first command creates `sample.pdf` with ReportLab and prints all four pages. It refuses to overwrite an existing file. If the file exists, use the second command directly. Replace `sample.pdf` with a quoted path to inspect your own PDF.

## Tests and evaluation

Run these commands from the repository root after installing the base dependencies.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q test_app.py
.\.venv\Scripts\python.exe evaluate.py
```

The full suite covers PDF errors and metadata, overlap, subject isolation, retrieval, abstention, citation checks, agent limits and approval. [Streamlit AppTest](test_app.py) runs the actual entry point, including the Ollama outage fallback. [GitHub Actions](.github/workflows/tests.yml) runs tests and keyword evaluation on pushes and pull requests using Python 3.12.

**Verification scope.** The local suite passed the offline tests. Tests use scripted model decisions and controlled vectors. Live Ollama generation was unavailable during verification. Windows Application Control blocked the Torch DLL, so no MiniLM scores are reported.

### Synthetic retrieval results

There are six fixed questions, two per category. Each answerable case has one target PDF page. **Recall@2** measures how often either of the first two retrieved chunks comes from that page. For unanswerable questions the desired result is an empty list, measured separately.

| Retriever | Exact Recall@2 | Paraphrase Recall@2 | Unanswerable empty rate |
|---|---|---|---|
| Keyword cosine | 2/2 | 0/2 | 1/2 |
| MiniLM cosine | Unmeasured | Unmeasured | Unmeasured |

Keyword search missed “Which method changes parameters to reduce error?” because the sample says “Gradient descent updates weights to minimize loss.” It also returned page 2 for “What is the test date?” because the passage mentions test accuracy. These examples illustrate why retrieval and evidence checks both matter.

Keep these cases held out from tuning. Use a separate development set for experiments. Six synthetic questions cannot establish performance on real lectures.

## Learn more and future work

Read the [learning guide](docs/learning-guide.md) for a guided code walkthrough. The [follow-up notes](docs/follow-ups.md) cover planned Sinhala and Singlish evaluation, OCR, persistent indexing, FastAPI and per-user authorization. These features are not implemented.
