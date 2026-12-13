"""Resume Matcher Pro - Streamlit app.

Run:  streamlit run app.py
"""
from __future__ import annotations

import streamlit as st

import ui
from matcher import analyze, compare_runs, extract_text_from_file
from matcher.companies import COMPANIES
from matcher.report import build_report
from matcher.skills import category_of
from sample_data import SAMPLE_JD, SAMPLE_RESUME

st.set_page_config(page_title="Resume Matcher Pro", page_icon="🌿", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)

ss = st.session_state
ss.setdefault("resume_text", "")
ss.setdefault("jd_text", "")
ss.setdefault("history", [])
ss.setdefault("result", None)
ss.setdefault("compare", None)
ss.setdefault("ctx", {})

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown("### 🌿 Resume Matcher Pro")
    st.caption("Score, close the gaps, land the role.")
    if st.button("Load sample data", use_container_width=True):
        ss.resume_text, ss.jd_text = SAMPLE_RESUME, SAMPLE_JD
        st.rerun()
    if st.button("Clear everything", use_container_width=True):
        for k in ("resume_text", "jd_text", "result", "compare"):
            ss[k] = "" if k.endswith("text") else None
        ss.history = []
        st.rerun()
    st.markdown("---")
    st.markdown("**Progress tracker**")
    tracker = st.empty()
    st.markdown("---")
    st.caption("Scores are estimates from keyword and structure analysis. They do not guarantee interviews or offers.")

def render_tracker() -> None:
    with tracker.container():
        if ss.history:
            for i, h in enumerate(ss.history, 1):
                st.markdown(f"Run {i}: **{h['overall']:.0f}%**" + (f"  ·  {h['company']}" if h["company"] else ""))
        else:
            st.caption("Each analysis is saved here. Edit your resume, run again, and see what improved.")


render_tracker()

# ------------------------------------------------------------------ hero
st.markdown(
    """<div class='hero'><span class='pill'>ATS-aware analyzer</span>
    <h1>Match your resume to the job you want.</h1>
    <p>Get an accurate score, the exact changes to make, the roles you fit best, and a plan for the company you are aiming at.</p></div>""",
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------ inputs
c1, c2 = st.columns(2, gap="large")
with c1:
    st.markdown("#### 1 · Your resume")
    up = st.file_uploader("Upload PDF, DOCX or TXT", type=["pdf", "docx", "txt"], label_visibility="collapsed")
    if up is not None and ss.get("last_upload") != up.file_id:
        try:
            ss.resume_text = extract_text_from_file(up)
            ss.last_upload = up.file_id
        except Exception as e:  # corrupted / scanned file
            st.error(f"Could not read that file ({e}). Paste the text instead.")
    st.text_area("Resume text (extracted from your file, or paste here)", height=260, key="resume_text")
with c2:
    st.markdown("#### 2 · The job you want")
    st.text_area("Paste the full job description", height=260, key="jd_text")
    t1, t2 = st.columns(2)
    target_role = t1.text_input("Target role (optional)", placeholder="e.g. Backend Engineer")
    company_pick = t2.selectbox("Target company", ["(none)"] + sorted(COMPANIES) + ["Other (type below)"])
    other_company = st.text_input("Other company name", placeholder="Any company not in the list") if company_pick == "Other (type below)" else ""
    target_company = other_company if company_pick == "Other (type below)" else ("" if company_pick == "(none)" else company_pick)

go = st.button("Analyze my match", type="primary", use_container_width=True)

if go:
    if len(ss.resume_text.strip()) < 50 or len(ss.jd_text.strip()) < 50:
        st.error("Please add your resume and a job description (at least a few lines each).")
    else:
        with st.spinner("Analyzing..."):
            res = analyze(ss.resume_text, ss.jd_text, target_role, target_company)
        ss.compare = compare_runs(ss.history[-1], res) if ss.history else None
        ss.history.append({"overall": res.overall, "skills": list(res.resume_skills), "company": target_company})
        ss.result, ss.ctx = res, {"company": target_company, "role": target_role}
        render_tracker()

r = ss.result
if r is None:
    st.info("Add your resume and a job description, then press **Analyze my match**. Use *Load sample data* in the sidebar to see a demo.")
    st.stop()

# ------------------------------------------------------------------ results
for n in r.notes:
    st.markdown(f"<div class='note'>{ui.esc(n)}</div>", unsafe_allow_html=True)

tabs = st.tabs(["Overview", "Skills gap", "Change plan", "Roles for you", "Companies", "ATS check", "Report"])

# ---- Overview
with tabs[0]:
    a, b = st.columns([1, 1.2], gap="large")
    with a:
        st.plotly_chart(ui.gauge(r.overall, r.projected), use_container_width=True, config={"displayModeBar": False})
        if ss.compare:
            d = ss.compare["delta"]
            cls = "up" if d >= 0 else "down"
            st.markdown(f"<span class='delta {cls}'>{'▲' if d >= 0 else '▼'} {abs(d):.1f} pts since last run</span>", unsafe_allow_html=True)
            if ss.compare["gained"]:
                st.markdown("**New skills detected:** " + ui.chips(ss.compare["gained"], "ok"), unsafe_allow_html=True)
            if ss.compare["lost"]:
                st.markdown("**No longer detected:** " + ui.chips(ss.compare["lost"], "miss"), unsafe_allow_html=True)
        st.markdown(f"<div class='verdict'>{ui.esc(r.verdict)}</div>", unsafe_allow_html=True)
        if r.projected > r.overall + 0.5:
            st.markdown("<p class='small'>The dark marker on the dial shows your potential score after the suggested changes.</p>", unsafe_allow_html=True)
    with b:
        gain = r.projected - r.overall
        st.markdown(
            f"<div class='card'><h4>Potential score</h4><span class='big'>{r.projected:.0f}%</span> "
            f"<span class='gain'>+{gain:.0f} pts</span><p class='small' style='margin-top:8px'>"
            "What you could reach by truthfully adding the missing required skills and mirroring the job title. "
            "Never list skills you do not have.</p></div>", unsafe_allow_html=True)
        labels = {"skills": "Skill coverage", "similarity": "Text similarity", "title": "Title alignment",
                  "experience": "Experience", "education": "Education", "ats": "Resume quality (ATS)"}
        notes = {"title": f"“{r.title}”" if r.title else "", "experience": f"you ~{r.resume_years:g}y / job ~{r.required_years:g}y" if r.required_years else ""}
        bars = "".join(ui.bar(labels[k], v, notes.get(k, "")) for k, v in r.components.items())
        st.markdown(f"<div class='card'><h4>Score breakdown</h4>{bars}</div>", unsafe_allow_html=True)

# ---- Skills gap
with tabs[1]:
    a, b = st.columns([1.1, 1], gap="large")
    with a:
        st.markdown(f"<div class='card'><h4>✅ Matched ({len(r.matched)})</h4>{ui.chips(r.matched, 'ok')}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='card'><h4>❌ Missing - required ({len(r.missing_required)})</h4>{ui.chips(r.missing_required, 'miss')}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='card'><h4>⭐ Missing - preferred ({len(r.missing_preferred)})</h4>{ui.chips(r.missing_preferred, 'pref')}</div>", unsafe_allow_html=True)
        extra = [s for s in r.resume_skills if s not in r.jd_skills]
        st.markdown(f"<div class='card'><h4>Other skills on your resume</h4>{ui.chips(extra, 'neutral')}</div>", unsafe_allow_html=True)
    with b:
        cats = sorted({category_of(s) for s in r.jd_skills})
        if len(cats) >= 3:
            jd_v, rs_v = [], []
            for c in cats:
                js = [s for s in r.jd_skills if category_of(s) == c]
                jd_v.append(100 if js else 0)
                rs_v.append(100 * sum(s in r.resume_skills for s in js) / len(js) if js else 0)
            st.markdown("<div class='card'><h4>Coverage by category</h4>", unsafe_allow_html=True)
            st.plotly_chart(ui.radar(cats, rs_v, jd_v), use_container_width=True, config={"displayModeBar": False})
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("The job lists fewer than three skill categories, so a radar chart would not be meaningful.")

# ---- Change plan
with tabs[2]:
    st.markdown(
        f"<div class='card'><h4>What to change</h4><span class='small'>Ranked by priority and by the points each skill would add (simulated). "
        f"Doing everything honestly moves you from <b>{r.overall:.0f}%</b> to about <b>{r.projected:.0f}%</b>.</span></div>", unsafe_allow_html=True)
    if not r.changes:
        st.success("Nothing major to change. Proofread and apply.")
    for i, c in enumerate(r.changes, 1):
        g = f" <span class='gain'>+{c['gain']:.1f} pts</span>" if c["gain"] else ""
        with st.expander(f"{i}. {c['title']}  ·  {c['priority']}", expanded=i <= 3):
            st.markdown(f"<span class='badge {c['priority']}'>{c['priority']} priority</span>{g}", unsafe_allow_html=True)
            st.write(c["detail"])
            if c["example"]:
                st.markdown("**Example bullet (edit with your real numbers):**")
                st.code(c["example"], language=None)
    st.markdown("<div class='card'><h4>Suggested Skills section</h4><span class='small'>Built from what we detected. Lines starting with “To add if true” are for you to verify.</span></div>", unsafe_allow_html=True)
    st.code(r.skills_section or "(no skills detected)", language=None)

# ---- Roles
with tabs[3]:
    st.markdown("<div class='card'><h4>Roles your resume fits best</h4><span class='small'>Based on core and bonus skills for each role, independent of the job you pasted.</span></div>", unsafe_allow_html=True)
    st.plotly_chart(ui.hbar([x["role"] for x in r.roles], [x["fit"] for x in r.roles]), use_container_width=True, config={"displayModeBar": False})
    for x in r.roles[:3]:
        miss = x["missing_core"] + x["missing_bonus"]
        st.markdown(
            f"<div class='card'><h4>{ui.esc(x['role'])} · {x['fit']}%</h4>"
            f"<b>You have:</b> {ui.chips(x['have'], 'ok')}<br><b>Add to level up:</b> {ui.chips(miss, 'miss')}</div>", unsafe_allow_html=True)

# ---- Companies
with tabs[4]:
    if r.target:
        t = r.target
        if t["known"]:
            steps = []
            for s in t["missing"][:3]:
                steps.append(f"Show evidence of <b>{ui.esc(s)}</b> (project, bullet, or certificate), if you truly have it.")
            steps += [ui.esc(x) for x in t["tips"][:2]]
            steps.append(f"Target roles there that fit you: <b>{ui.esc(', '.join(t['roles'][:3]))}</b>.")
            steps.append("Tailor this resume to each posting; re-run the analyzer until the match is 70%+.")
            li = "".join(f"<div class='step'><div class='n'>{i}</div><div>{s}</div></div>" for i, s in enumerate(steps, 1))
            st.markdown(
                f"<div class='card'><h4>🎯 Plan for {ui.esc(t['company'])} <span class='small'>({ui.esc(t['type'])})</span></h4>"
                f"<span class='big'>{t['combined']:.0f}%</span> <span class='small'>combined fit (60% this job, 40% {ui.esc(t['company'])}-style profile {t['profile_fit']}%)</span>"
                f"<p class='small'>{ui.esc(t['type_note'])}</p>"
                f"<b>You have:</b> {ui.chips(t['have'], 'ok')}<br><b>Employer focus you lack:</b> {ui.chips(t['missing'], 'miss')}<hr style='border:none;border-top:1px solid #E1EDE4'>{li}</div>",
                unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='note'>No built-in profile for <b>{ui.esc(t['company'])}</b>. The score uses the job description only. Read the company's careers page and add its stack to the job text for a sharper result.</div>", unsafe_allow_html=True)
    st.markdown("<div class='card'><h4>Companies your skills fit best</h4><span class='small'>General hiring patterns of each employer, not official requirements or a promise of an offer.</span></div>", unsafe_allow_html=True)
    st.plotly_chart(ui.hbar([f"{x['company']}" for x in r.companies], [x["fit"] for x in r.companies]), use_container_width=True, config={"displayModeBar": False})
    top = r.companies[:3]
    cols = st.columns(len(top)) if top else []
    for col, x in zip(cols, top):
        with col:
            st.markdown(f"<div class='card'><h4>{ui.esc(x['company'])}</h4><span class='small'>{ui.esc(x['type'])} · roles: {ui.esc(', '.join(x['roles'][:2]))}</span><br><b>Missing:</b> {ui.chips(x['missing'][:5], 'miss')}</div>", unsafe_allow_html=True)

# ---- ATS
with tabs[5]:
    st.markdown(f"<div class='card'><h4>Resume quality score</h4><span class='big'>{r.ats_score}%</span></div>", unsafe_allow_html=True)
    for c in r.ats_checks:
        icon = "✅" if c.ok else "⚠️"
        st.markdown(f"{icon} **{c.label}**" + ("" if c.ok else f"  \n<span class='small'>{ui.esc(c.tip)}</span>"), unsafe_allow_html=True)

# ---- Report
with tabs[6]:
    md = build_report(r, ss.ctx.get("company", ""))
    st.download_button("Download full report (.md)", md, file_name="resume-match-report.md", mime="text/markdown")
    st.markdown(md)
