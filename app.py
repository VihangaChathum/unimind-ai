import streamlit as st

from agent import run_agent
from ingest import ingest, sample
from models import Ollama
from rag import ABSTAIN, grounded
from retrieval import local_encoder, search, tokens

st.set_page_config(page_title="UniMind", page_icon="📚")
st.title("UniMind")
st.caption("Study your lecture notes • PDF page references • Session only")
state = st.session_state
library = state.setdefault("library", {})
subject = st.sidebar.selectbox(
    "Subject", ["Machine Learning", "Databases", "Networks", "Other"]
)
if subject == "Other":
    subject = st.sidebar.text_input("Subject name").strip()
    if not subject:
        st.stop()
docs = library.setdefault(subject, {})


marks = state.setdefault("bookmarks", {}).setdefault(subject, {})


def toggle_mark(c):
    if c.id in marks:
        del marks[c.id]
    else:
        marks[c.id] = c


def remove_pdf(key):
    docs.pop(key, None)
    for chunk_id, c in list(marks.items()):
        if c.document == key:
            del marks[chunk_id]


def add(data, name):
    try:
        parts, missing = ingest(data, name, subject)
        docs[parts[0].document] = (parts, missing)
    except ValueError as exc:
        st.text(name)
        st.error(str(exc))


if st.sidebar.button("Load synthetic sample"):
    add(sample(), "sample.pdf")
with st.sidebar.form("upload", clear_on_submit=True):
    files = st.file_uploader(
        "Text PDFs • up to 10 MiB each", type="pdf", accept_multiple_files=True
    )
    if st.form_submit_button("Add to subject"):
        for file in files:
            add(file.getvalue(), file.name)
if docs:
    page_count = sum(len({c.page for c in parts}) for parts, _ in docs.values())
    st.sidebar.caption(f"PDFs {len(docs)} • Readable pages {page_count}")
chunks = []
for parts, missing in docs.values():
    chunks.extend(parts)
    st.sidebar.text(parts[0].filename)
    st.sidebar.button(
        "Remove PDF",
        key=f"remove-{subject}-{parts[0].document}",
        on_click=remove_pdf,
        args=(parts[0].document,),
        help="Remove this file from the current subject for this session.",
    )
    if missing:
        st.sidebar.warning(f"Unreadable PDF pages skipped {missing}")
selected = None
if len(docs) > 1:
    selected = st.sidebar.selectbox(
        "Source PDF",
        [None, *docs],
        format_func=lambda key: (
            "All PDFs" if key is None else f"{docs[key][0][0].filename} ({key[:8]})"
        ),
        key=f"source-{subject}-{tuple(docs)}",
    )
    if selected is not None:
        chunks = docs[selected][0]
page_range = None
if chunks and (selected is not None or len(docs) == 1):
    last_page = max(c.page for c in chunks)
    if last_page > 1:
        page_range = st.sidebar.slider(
            "PDF page range",
            1,
            last_page,
            (1, last_page),
            key=f"pages-{subject}-{chunks[0].document}",
        )
        chunks = [c for c in chunks if page_range[0] <= c.page <= page_range[1]]
        if not chunks:
            st.sidebar.info("No readable pages in this range.")
semantic = st.sidebar.checkbox("Semantic search")
mode = st.radio(
    "Study mode",
    ["Search Only", "Answer", "Summary", "Quiz", "Study agent"],
    horizontal=True,
)
if mode == "Search Only":
    result_limit = st.sidebar.slider("Maximum results", 1, 10, 3)
model = Ollama(st.sidebar.text_input("Local Ollama model", "qwen2.5:3b"))
query = st.text_input("Question or topic", placeholder="What is overfitting?")


def evidence(c):
    st.text(f"{c.filename} • PDF page {c.page}")
    st.text(c.text)


if mode == "Study agent":
    days = st.number_input("Available days", 1, 30, 3)
    minutes = st.number_input("Minutes per day", 1, 240, 30)
    context = (
        subject,
        tuple(docs),
        selected,
        page_range,
        query,
        days,
        minutes,
        model.name,
        semantic,
    )
    if state.get("context") != context:
        state.pop("session", None)
        state.context = context
else:
    state.pop("session", None)
search_key = (
    subject,
    tuple((key, parts[0].filename) for key, (parts, _) in docs.items()),
    selected,
    page_range,
    query,
    semantic,
    mode,
)
if mode == "Search Only":
    search_key += (result_limit,)
if state.get("search_key") != search_key:
    state.pop("hits", None)
    state.search_key = search_key
if st.button("Run", type="primary"):
    state.pop("hits", None)
    if not chunks or not query.strip():
        st.info("Add notes and enter a question or topic.")
        st.stop()
    encoder = None
    if semantic:
        try:
            encoder = st.cache_resource(local_encoder)()
        except (ImportError, OSError, RuntimeError, ValueError) as exc:
            st.text(str(exc))
            st.error(
                "Install requirements-semantic.txt and download MiniLM, or turn off semantic search."
            )
            st.stop()
    try:
        if mode == "Study agent":
            state.session = run_agent(
                model, query, chunks, subject, days, minutes, encoder
            )
            state.version = state.get("version", 0) + 1
        elif mode == "Search Only":
            state.hits = search(chunks, subject, query, k=result_limit, encoder=encoder)
        else:
            result = grounded(mode, query, chunks, subject, model, encoder)
            if not result:
                st.info(ABSTAIN)
            else:
                reply, sources = result
                if mode == "Quiz":
                    st.text(reply.question)
                area = (
                    st.expander("Reveal answer") if mode == "Quiz" else st.container()
                )
                with area:
                    for item in reply.items:
                        st.text(item.answer)
                        evidence(sources[item.source])
                    st.caption(
                        "Check relevance yourself. A matching quote does not prove the claim."
                    )
    except RuntimeError as exc:
        st.error(str(exc))

if mode == "Search Only" and "hits" in state:
    if not state.hits:
        st.info(ABSTAIN)
    for c in state.hits:
        evidence(c)
        st.button(
            "Unbookmark" if c.id in marks else "Bookmark",
            key=f"mark-{c.id}",
            on_click=toggle_mark,
            args=(c,),
        )
        if not semantic:
            shared = sorted(tokens(query) & tokens(c.text))
            st.text("Matched terms: " + ", ".join(shared))

if marks:
    with st.expander(f"Subject bookmarks ({len(marks)})"):
        lines = [f"UniMind | {subject}"]
        for excerpt in marks.values():
            lines.append(
                f"{excerpt.filename} | PDF page {excerpt.page}\n{excerpt.text}"
            )
        st.download_button(
            "Download bookmarks",
            "\n\n".join(lines).encode("utf-8"),
            file_name="unimind-bookmarks.txt",
            mime="text/plain",
        )
        for marked in marks.values():
            evidence(marked)
            st.button(
                "Remove bookmark",
                key=f"forget-{marked.id}",
                on_click=toggle_mark,
                args=(marked,),
            )

if mode == "Study agent":
    saved = state.setdefault("tasks", {}).setdefault(subject, [])
    session = state.get("session")
    if session:
        st.subheader("Tool trace")
        st.json(session.trace)
        st.text(session.status)
        if session.pending:
            shown = session.pending
            st.subheader("Review draft")
            st.text(shown.title)
            if st.button("Approve and save this task", key=f"approve-{state.version}"):
                session.approve(shown, saved)
                st.rerun()
            if st.button("Discard"):
                session.pending = None
                st.rerun()
    st.subheader("Saved this session")
    completed = state.setdefault("completed", {}).setdefault(subject, set())
    for index, title in enumerate(saved):
        st.text(title)
        if st.checkbox(
            f"Completed task {index + 1}",
            value=index in completed,
            key=f"done-{subject}-{index}",
        ):
            completed.add(index)
        else:
            completed.discard(index)
    if saved:
        st.progress(
            len(completed) / len(saved),
            text=f"{len(completed)} of {len(saved)} tasks completed",
        )
    else:
        st.caption("Approve a draft to start your checklist.")
