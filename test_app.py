from streamlit.testing.v1 import AppTest

from models import Ollama


def button(app, label):
    return next(b for b in app.button if b.label == label).click().run()


def test_app(monkeypatch):
    app = AppTest.from_file("app.py", default_timeout=30).run()
    assert not app.exception
    button(app, "Load synthetic sample")
    app.text_input[0].set_value("overfitting")
    button(app, "Run")
    assert any("PDF page 2" in t.value for t in app.text)
    app.radio[0].set_value("Study agent").run()
    app.text_input[0].set_value("Draft a task")
    steps = iter(
        [{"tool": "draft_task", "args": {"title": "Revise recall"}}, {"done": True}]
    )
    monkeypatch.setattr(Ollama, "ask", lambda *a: next(steps))
    button(app, "Run")
    assert not app.session_state["tasks"]["Machine Learning"]
    button(app, "Approve and save this task")
    assert app.session_state["tasks"]["Machine Learning"] == ["Revise recall"]
    assert not app.exception


def test_unavailable(monkeypatch):
    def offline(*args):
        raise ConnectionRefusedError()

    monkeypatch.setattr("models.HTTPConnection.request", offline)
    app = AppTest.from_file("app.py", default_timeout=30).run()
    button(app, "Load synthetic sample")
    app.radio[0].set_value("Answer").run()
    app.text_input[0].set_value("overfitting")
    button(app, "Run")
    assert "ollama serve" in app.error[0].value
    app.radio[0].set_value("Search Only").run()
    button(app, "Run")
    assert any("PDF page 2" in t.value for t in app.text)


def test_library_removal_is_subject_scoped():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    button(app, "Load synthetic sample")
    assert any("Readable pages 4" in c.value for c in app.caption)
    app.selectbox[0].select("Networks").run()
    button(app, "Load synthetic sample")
    button(app, "Remove PDF")
    assert not app.exception
    assert not app.session_state["library"]["Networks"]
    app.selectbox[0].select("Machine Learning").run()
    assert len(app.session_state["library"]["Machine Learning"]) == 1
    assert any("PDFs 1" in c.value for c in app.caption)


def test_search_limit_and_explanation():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    button(app, "Load synthetic sample")
    app.text_input[0].set_value("recall overfitting")
    next(s for s in app.slider if s.label == "Maximum results").set_value(1)
    button(app, "Run")
    assert sum("PDF page" in t.value for t in app.text) == 1
    next(s for s in app.slider if s.label == "Maximum results").set_value(2)
    button(app, "Run")
    assert sum("PDF page" in t.value for t in app.text) == 2
    assert {t.value for t in app.text if t.value.startswith("Matched terms")} == {
        "Matched terms: recall",
        "Matched terms: overfitting",
    }


def test_page_filter():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    button(app, "Load synthetic sample")
    app.text_input[0].set_value("overfitting")
    next(s for s in app.slider if s.label == "PDF page range").set_range(3, 4)
    button(app, "Run")
    assert not app.exception and app.info
    assert not any("PDF page 2" in t.value for t in app.text)


def test_results_refresh():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    button(app, "Load synthetic sample")
    app.text_input[0].set_value("recall")
    button(app, "Run")
    app.run()
    assert app.session_state["hits"][0].page == 4
    app.text_input[0].set_value("overfitting").run()
    assert "hits" not in app.session_state


def test_bookmarks():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    button(app, "Load synthetic sample")
    app.text_input[0].set_value("recall")
    button(app, "Run")
    button(app, "Bookmark")
    assert len(app.session_state["bookmarks"]["Machine Learning"]) == 1
    app.selectbox[0].select("Networks").run()
    assert not any(b.label == "Remove bookmark" for b in app.button)
    app.selectbox[0].select("Machine Learning").run()
    button(app, "Remove PDF")
    assert not app.exception and not app.session_state["bookmarks"]["Machine Learning"]


def test_checklist():
    app = AppTest.from_file("app.py", default_timeout=30).run()
    app.session_state["tasks"] = {"Machine Learning": ["Review", "Review"]}
    app.radio[0].set_value("Study agent").run()
    next(c for c in app.checkbox if c.label == "Completed task 2").check().run()
    assert app.session_state["completed"]["Machine Learning"] == {1}
    app.radio[0].set_value("Search Only").run()
    app.radio[0].set_value("Study agent").run()
    next(c for c in app.checkbox if c.label == "Completed task 2").uncheck().run()
    assert not app.session_state["completed"]["Machine Learning"]
