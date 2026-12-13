import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from matcher import analyze, compare_runs, extract_text_from_file
from matcher.analyzer import _alt_groups, _years_from_ranges, required_years
from matcher.skills import skill_counts
from sample_data import SAMPLE_JD, SAMPLE_RESUME


def test_skill_boundaries():
    s = skill_counts("I know JavaScript, C++ and C#, built with Node.js. No java here? Actually Java too.")
    assert "JavaScript" in s and "C++" in s and "C#" in s and "Node.js" in s
    assert s["Java"] == 2  # two explicit "java" mentions; "JavaScript" must not add a third
    assert "Go" not in skill_counts("We will go to the rest of the spring and express interest")
    assert "REST APIs" not in skill_counts("the rest of the team")


def test_alternatives():
    assert _alt_groups("Strong Python and Django or FastAPI") == [["Django", "FastAPI"]]
    assert _alt_groups("Python, Java, SQL") == []


def test_alternative_satisfied_not_penalised():
    jd = "Backend Engineer\nRequirements:\n- Django or FastAPI\n- SQL\n"
    with_django = "Skills\nDjango, SQL, Python, Git, Docker\n" + "x " * 40
    r = analyze(with_django, jd)
    assert "FastAPI" not in r.missing_required and "Django" not in r.missing_required


def test_years():
    assert required_years("3+ years of experience") == 3
    y = _years_from_ranges("Jan 2020 - Jan 2023 Dev\nJun 2022 - Jun 2024 Dev2")  # overlap merged
    assert 4.0 <= y <= 4.6


def test_sample_scores_and_plan():
    r = analyze(SAMPLE_RESUME, SAMPLE_JD, target_company="Amazon")
    assert 40 < r.overall < 90
    assert r.projected >= r.overall
    assert "AWS" in r.missing_required and "Kubernetes" in r.missing_required
    assert "Python" in r.matched
    assert r.target and r.target["known"] and r.target["company"] == "Amazon"
    assert r.roles and r.companies and r.changes
    assert any(c["gain"] > 0 for c in r.changes)


def test_better_resume_scores_higher():
    base = analyze(SAMPLE_RESUME, SAMPLE_JD)
    better = analyze(SAMPLE_RESUME + "\nSkills: AWS, Kubernetes, CI/CD, Terraform, Kafka, Redis\nBackend Engineer\n", SAMPLE_JD)
    assert better.overall > base.overall
    cmp = compare_runs({"overall": base.overall, "skills": list(base.resume_skills)}, better)
    assert cmp["delta"] > 0 and "AWS" in cmp["gained"]


def test_irrelevant_resume_scores_low():
    r = analyze("Chef with ten years cooking Italian food. " * 10, SAMPLE_JD)
    assert r.overall < 40


def test_unknown_company_and_empty_skills():
    r = analyze(SAMPLE_RESUME, "We need someone friendly to help at our shop counter every day. " * 3, target_company="Corner Shop Ltd")
    assert r.target and not r.target["known"]
    assert r.notes  # explains missing JD skills


def test_txt_and_docx_reading():
    class F(io.BytesIO):
        name = "r.txt"
    assert "hello" in extract_text_from_file(F(b"hello world"))
    import docx
    d = docx.Document(); d.add_paragraph("Python developer"); b = io.BytesIO(); d.save(b)
    class D(io.BytesIO):
        name = "r.docx"
    assert "Python developer" in extract_text_from_file(D(b.getvalue()))


def test_quick_preview_stages():
    from matcher import quick_preview
    only_jd = quick_preview("", SAMPLE_JD)
    assert only_jd["jd_skills"] and only_jd["overall"] is None and only_jd["title"] == "Backend Engineer"
    only_resume = quick_preview(SAMPLE_RESUME, "")
    assert "Python" in only_resume["resume_skills"] and only_resume["overall"] is None
    both = quick_preview(SAMPLE_RESUME, SAMPLE_JD)
    full = analyze(SAMPLE_RESUME, SAMPLE_JD)
    assert both["overall"] == full.overall  # preview and full analysis agree
    assert "AWS" in both["missing_required"] and both["tips"]
