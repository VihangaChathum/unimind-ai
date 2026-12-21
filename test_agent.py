from agent import Draft, run_agent
from ingest import ingest, sample
from models import FakeModel


def test_loop():
    chunks, _ = ingest(sample(), "sample", "ML")
    find = {"tool": "search_notes", "args": {"query": "recall"}}
    plan = {"tool": "make_study_plan", "args": {"topics": ["Recall"]}}
    draft = {"tool": "draft_task", "args": {"title": "Review recall"}}
    model = FakeModel(find, plan, draft, find)

    def run(m):
        return run_agent(m, "plan and draft", chunks, "ML", 2, 15)

    s = run(model)
    assert (
        len(model.calls) == 3
        and model.calls[1][1]["history"][0]["result"][0]["page"] == 4
    )
    schedule = s.trace[1]["result"]
    assert len(schedule) == 2 and sum(x["minutes"] for x in schedule) == 30
    saved = []
    assert s.pending.title == "Review recall" and not saved
    assert not s.approve(Draft(title="different"), saved)
    assert s.approve(s.pending, saved) and saved == ["Review recall"]
    assert not s.approve(None, saved)
    assert not run(FakeModel({"tool": "shell", "args": {}})).trace
    assert not run(FakeModel({"tool": "draft_task", "args": {"title": 1}})).trace
    assert len(run(FakeModel(find, find)).trace) == 1
