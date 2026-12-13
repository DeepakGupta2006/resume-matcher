import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sample_data import SAMPLE_JD, SAMPLE_RESUME


def _analyze(at):
    return next(b for b in at.button if b.label == "Analyze my match")


def _app():
    return AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)


def test_app_runs_and_analyzes():
    at = _app().run()
    assert not at.exception
    at.text_area(key="resume_text").set_value(SAMPLE_RESUME)
    at.text_area(key="jd_text").set_value(SAMPLE_JD)
    at.selectbox[0].set_value("Amazon")
    _analyze(at).click().run()
    assert not at.exception, at.exception
    assert len(at.tabs) == 7
    assert at.session_state["result"].overall > 0

    # second run -> progress tracker delta
    _analyze(at).click().run()
    assert not at.exception
    assert at.session_state["compare"]["delta"] == 0


def test_validation_message():
    at = _app().run()
    _analyze(at).click().run()
    assert at.error


def test_live_preview_and_clear_all():
    at = _app().run()
    at.text_area(key="resume_text").set_value(SAMPLE_RESUME)
    at.text_area(key="jd_text").set_value(SAMPLE_JD).run()
    assert not at.exception
    assert any("Live suggestions" in m.value for m in at.markdown)        # shown before pressing Analyze
    assert at.session_state["result"] is None
    next(b for b in at.button if b.label == "Clear all").click().run()
    assert at.session_state["resume_text"] == "" and at.session_state["clear_pending"] is False
