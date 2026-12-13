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
