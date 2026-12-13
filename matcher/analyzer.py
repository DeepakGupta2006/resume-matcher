"""Resume <-> job description analysis engine.

Overall score = weighted blend of
  skills (45%)      weighted skill coverage, required skills count more than preferred ones
  text sim (20%)    TF-IDF cosine on 1-2 grams, calibrated (raw cosine of two documents is low)
  title (10%)       how well the target job title is reflected in the resume
  experience (10%)  estimated years in resume vs years asked in the JD
  education (5%)    degree level asked vs found
  ATS quality (10%) structure / readability checks
Components that do not apply (e.g. JD asks no years) are dropped and the rest re-normalised.
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from datetime import date

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .companies import COMPANIES, COMPANY_TYPES, find_company
from .roles import ROLES
from .skills import SKILLS, category_of, skill_counts, weight_of

WEIGHTS = {"skills": 0.45, "similarity": 0.20, "title": 0.10, "experience": 0.10, "education": 0.05, "ats": 0.10}

# --------------------------------------------------------------------------- file reading


def extract_text_from_file(uploaded) -> str:
    """Read text from a PDF, DOCX or TXT file-like object (Streamlit UploadedFile ok)."""
    name = (getattr(uploaded, "name", "") or "").lower()
    data = uploaded.read() if hasattr(uploaded, "read") else uploaded
    if hasattr(uploaded, "seek"):
        try:
            uploaded.seek(0)
        except Exception:
            pass
    if name.endswith(".pdf") or data[:4] == b"%PDF":
        import pdfplumber

        parts = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    parts.append(t)
        return "\n".join(parts)
    if name.endswith(".docx"):
        import docx

        d = docx.Document(io.BytesIO(data))
        lines = [p.text for p in d.paragraphs]
        for table in d.tables:
            for row in table.rows:
                lines.append(" ".join(c.text for c in row.cells))
        return "\n".join(lines)
    return data.decode("utf-8", errors="ignore")


# --------------------------------------------------------------------------- helpers

_SECTION_HEADINGS = {
    "summary": ["summary", "profile", "objective", "about me", "professional summary", "career objective"],
    "experience": ["experience", "work experience", "professional experience", "employment", "work history", "internship", "internships"],
    "education": ["education", "academics", "academic background", "qualifications"],
    "skills": ["skills", "technical skills", "key skills", "core competencies", "technologies", "tech stack"],
    "projects": ["projects", "personal projects", "academic projects", "key projects"],
    "certifications": ["certifications", "certificates", "courses", "licenses"],
    "achievements": ["achievements", "awards", "accomplishments", "honors", "publications"],
}

_ACTION_VERBS = set(
    """built developed designed implemented created led managed improved reduced increased optimized optimised
    automated deployed launched delivered architected migrated analysed analyzed trained engineered integrated
    owned drove streamlined resolved collaborated mentored scaled refactored established researched produced
    achieved generated maintained configured tested secured negotiated coordinated""".split()
)

_MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}

_GENERIC_TITLE_WORDS = set("senior junior sr jr lead principal staff associate intern trainee fresher i ii iii iv the and of for a an at in with to remote hybrid".split())
_TITLE_SYNONYMS = {"developer": "engineer", "programmer": "engineer", "sde": "engineer", "swe": "engineer"}


def _split_sections(text: str) -> dict[str, str]:
    lines = text.splitlines()
    sections: dict[str, list[str]] = {"_top": []}
    current = "_top"
    for line in lines:
        stripped = line.strip().strip(":-–|•*# ").lower()
        matched = None
        if 0 < len(stripped) <= 40:
            for key, heads in _SECTION_HEADINGS.items():
                if stripped in heads:
                    matched = key
                    break
        if matched:
            current = matched
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return {k: "\n".join(v) for k, v in sections.items()}


def _years_from_ranges(text: str, today: date | None = None) -> float:
    today = today or date.today()
    pat = re.compile(
        r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+)?((?:19|20)\d{2})\s*(?:-|–|—|to)\s*"
        r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+)?((?:19|20)\d{2}|present|current|now|till date|ongoing)",
        re.IGNORECASE,
    )
    spans = []
    for m in pat.finditer(text):
        sm, sy, em, ey = m.groups()
        start = int(sy) + ((_MONTHS[sm.lower()] - 1) / 12 if sm else 0.5)
        if ey.isdigit():
            end = int(ey) + ((_MONTHS[em.lower()] - 1) / 12 if em else 0.5)
        else:
            end = today.year + (today.month - 1) / 12
        if 0 < end - start < 40:
            spans.append((start, end))
    spans.sort()
    total, cur_s, cur_e = 0.0, None, None
    for s, e in spans:  # union of overlapping spans
        if cur_s is None:
            cur_s, cur_e = s, e
        elif s <= cur_e:
            cur_e = max(cur_e, e)
        else:
            total += cur_e - cur_s
            cur_s, cur_e = s, e
    if cur_s is not None:
        total += cur_e - cur_s
    return round(total, 1)


def estimate_resume_years(text: str, sections: dict[str, str]) -> float:
    explicit = [float(x) for x in re.findall(r"(\d{1,2}(?:\.\d)?)\+?\s*(?:years|yrs)\s+(?:of\s+)?(?:professional\s+|relevant\s+|total\s+)?experience", text, re.I)]
    if "experience" in sections and sections["experience"].strip():
        calc = _years_from_ranges(sections["experience"])
    else:
        body = "\n".join(v for k, v in sections.items() if k not in ("education",))
        calc = _years_from_ranges(body)
    return max([calc, *explicit]) if (calc or explicit) else 0.0


def required_years(jd: str) -> float:
    found = [float(x) for x in re.findall(r"(\d{1,2})\s*\+?\s*(?:-\s*\d{1,2}\s*)?(?:years|yrs)", jd, re.I)]
    found = [f for f in found if f <= 20]
    return min(found) if found else 0.0


def _degree_level(text: str) -> int:
    t = text.lower()
    if re.search(r"ph\.?d|doctorate", t):
        return 4
    if re.search(r"\bm\.?tech\b|\bmaster|\bm\.?sc\b|\bmba\b|\bmca\b|\bm\.?e\.?\b|\bms\b", t):
        return 3
    if re.search(r"\bb\.?tech\b|\bbachelor|\bb\.?e\.?\b|\bb\.?sc\b|\bbca\b|\bb\.?com\b|\bbba\b|\bb\.?a\.?\b|undergraduate|\bdegree\b", t):
        return 2
    if re.search(r"diploma|\bhsc\b|12th|higher secondary", t):
        return 1
    return 0


def guess_title(jd: str, target_role: str = "") -> str:
    if target_role.strip():
        return target_role.strip()
    for line in jd.splitlines():
        line = line.strip()
        if line:
            if len(line) <= 70 and not line.endswith("."):
                return re.sub(r"^(job title|role|position)\s*[:\-]\s*", "", line, flags=re.I)
            break
    m = re.search(r"(?:hiring|looking for|seeking)\s+(?:an?\s+)?([A-Za-z][A-Za-z /&\-]{3,50}?)(?:\s+to\s|\s+who\s|\s+with\s|\.|,|\n)", jd)
    return m.group(1).strip() if m else ""


def _title_tokens(title: str) -> list[str]:
    toks = re.findall(r"[a-z][a-z+#.]*", title.lower())
    out = []
    for t in toks:
        if t in _GENERIC_TITLE_WORDS or len(t) < 2:
            continue
        out.append(_TITLE_SYNONYMS.get(t, t))
    return out


def title_score(resume: str, title: str) -> float | None:
    toks = _title_tokens(title)
    if not toks:
        return None
    r = resume.lower()
    r_norm = re.sub(r"\b(developer|programmer|sde|swe)\b", "engineer", r)
    hit = sum(1 for t in toks if re.search(rf"(?<![a-z]){re.escape(t)}", r_norm))
    return hit / len(toks)


def split_jd_requirements(jd: str) -> tuple[str, str]:
    """Return (required_text, preferred_text) using section hints like 'nice to have'."""
    pref_re = re.compile(r"(preferred|nice to have|good to have|bonus|plus|desirable|optional)", re.I)
    req_lines, pref_lines, in_pref = [], [], False
    for line in jd.splitlines():
        s = line.strip()
        if not s:
            continue
        is_heading = len(s) <= 60 and (s.endswith(":") or s.isupper() or not re.search(r"[.;]$", s))
        if pref_re.search(s) and (is_heading or len(s) < 90):
            in_pref = True
        elif is_heading and re.search(r"(requirement|qualification|responsibilit|must have|what you|skills|required)", s, re.I):
            in_pref = False
        (pref_lines if in_pref else req_lines).append(s)
    return "\n".join(req_lines), "\n".join(pref_lines)


# --------------------------------------------------------------------------- ATS quality


@dataclass
class Check:
    label: str
    ok: bool
    tip: str


def ats_checks(text: str, sections: dict[str, str]) -> tuple[int, list[Check]]:
    words = len(re.findall(r"\w+", text))
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    bullets = [l for l in lines if re.match(r"^[•\-\*▪●◦·]\s*\S", l) or len(l) > 40]
    metric_lines = [l for l in lines if re.search(r"\d+\s*%|\d+\s*[xX]\b|[$₹€£]\s*\d|\b\d{2,}\+?\s*(users|clients|customers|requests|records|ms|hours|days|projects|members)", l, re.I)]
    verb_lines = [l for l in lines if (re.sub(r"^[•\-\*▪●◦·\s]+", "", l).split(" ")[0].lower() in _ACTION_VERBS)]
    checks = [
        Check("Email address present", bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text)), "Add a professional email at the top."),
        Check("Phone number present", bool(re.search(r"(\+?\d[\d\s\-().]{8,}\d)", text)), "Add a phone number so recruiters can reach you."),
        Check("LinkedIn / GitHub / portfolio link", bool(re.search(r"linkedin\.com|github\.com|portfolio|gitlab\.com|behance\.net", text, re.I)), "Add your LinkedIn and GitHub (or portfolio) links."),
        Check("Skills section", "skills" in sections and len(sections["skills"].split()) >= 5, "Add a dedicated Skills section listing tools and technologies."),
        Check("Experience or internships", "experience" in sections and len(sections["experience"].split()) >= 15, "Add an Experience / Internship section (even short ones count)."),
        Check("Projects section", "projects" in sections and len(sections["projects"].split()) >= 10, "Add 2-3 projects with tech stack and result."),
        Check("Education section", "education" in sections, "Add an Education section."),
        Check("Quantified achievements (3+ lines with numbers)", len(metric_lines) >= 3, "Add numbers: %, users, time saved, revenue, scale."),
        Check("Action verbs start bullets (4+)", len(verb_lines) >= 4, "Start bullets with verbs like Built, Optimised, Led, Automated."),
        Check("Length 250-900 words", 250 <= words <= 900, "Aim for 1 page (fresher) or 2 pages (experienced)."),
    ]
    score = round(100 * sum(c.ok for c in checks) / len(checks))
    return score, checks


# --------------------------------------------------------------------------- scoring


@dataclass
class Result:
    overall: float
    components: dict
    matched: list
    missing_required: list
    missing_preferred: list
    resume_skills: dict
    jd_skills: dict
    title: str
    resume_years: float
    required_years: float
    ats_score: int
    ats_checks: list
    roles: list = field(default_factory=list)
    companies: list = field(default_factory=list)
    target: dict | None = None
    changes: list = field(default_factory=list)
    projected: float = 0.0
    projected_resume_skills: list = field(default_factory=list)
    verdict: str = ""
    skills_section: str = ""
    notes: list = field(default_factory=list)


def _similarity(resume: str, jd: str) -> float:
    try:
        vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True, token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z+#.]+\b")
        m = vec.fit_transform([resume.lower(), jd.lower()])
        cos = float(cosine_similarity(m[0:1], m[1:2])[0][0])
    except ValueError:
        return 0.0
    return min(1.0, cos / 0.45)  # calibrated: ~0.45 raw cosine is an excellent textual match


def _alt_groups(jd: str) -> list[list[str]]:
    """'Django or FastAPI' / 'AWS, Azure or GCP': skills directly joined by 'or' are alternatives."""
    from .skills import _compiled

    groups: list[list[str]] = []
    for line in jd.splitlines():
        if not re.search(r"\bor\b", line, re.I):
            continue
        hits = []
        for name, pat in _compiled().items():
            for m in pat.finditer(line):
                hits.append((m.start(), m.end(), name))
        hits.sort()
        chain, has_or = ([hits[0][2]] if hits else []), False
        for (s0, e0, n0), (s1, e1, n1) in zip(hits, hits[1:]):
            between = line[e0:s1]
            if n1 != n0 and re.fullmatch(r"\s*(?:,\s*)?(?:or\s*)?", between, re.I) and between.strip():
                chain.append(n1)
                has_or = has_or or bool(re.search(r"\bor\b", between, re.I))
            else:
                if has_or and len(chain) >= 2:
                    groups.append(chain)
                chain, has_or = [n1], False
        if has_or and len(chain) >= 2:
            groups.append(chain)
    return [list(dict.fromkeys(g)) for g in groups if 2 <= len(set(g)) <= 4]


def _jd_skill_weights(jd: str, r_sk: dict | None = None) -> tuple[dict[str, float], set[str], dict[str, list[str]]]:
    req_text, pref_text = split_jd_requirements(jd)
    req, pref = skill_counts(req_text), skill_counts(pref_text)
    weights: dict[str, float] = {}
    preferred_only: set[str] = set()
    for s, c in req.items():
        weights[s] = weight_of(s) * (1 + 0.25 * (min(c, 4) - 1))
    for s, c in pref.items():
        if s not in weights:
            weights[s] = 0.5 * weight_of(s)
            preferred_only.add(s)
    alternatives: dict[str, list[str]] = {}
    if r_sk is not None:
        for g in _alt_groups(jd):
            g = [x for x in g if x in weights]
            if len(g) < 2:
                continue
            have = [x for x in g if x in r_sk]
            keep = max(have or g, key=lambda x: weights[x])
            for x in g:
                if x != keep:
                    weights.pop(x, None)
                    preferred_only.discard(x)
            alternatives[keep] = [x for x in g if x != keep]
    return weights, preferred_only, alternatives


def _core_score(resume: str, jd: str, target_role: str, sections: dict[str, str]) -> tuple[float, dict, dict]:
    """Return (overall, components, details). Used for the real run and for what-if simulation."""
    r_sk = skill_counts(resume)
    weights, preferred_only, alts = _jd_skill_weights(jd, r_sk)
    comps: dict[str, float | None] = {}
    total_w = sum(weights.values())
    if total_w > 0:
        got = sum(w for s, w in weights.items() if s in r_sk)
        comps["skills"] = got / total_w
    else:
        comps["skills"] = None
    comps["similarity"] = _similarity(resume, jd)
    title = guess_title(jd, target_role)
    comps["title"] = title_score(resume, title)
    req_y = required_years(jd)
    res_y = estimate_resume_years(resume, sections)
    comps["experience"] = min(1.0, res_y / req_y) if req_y else None
    need_deg = _degree_level(jd)
    have_deg = _degree_level(resume)
    comps["education"] = (1.0 if have_deg >= need_deg else max(0.0, 0.4 + 0.3 * (have_deg - need_deg + 1))) if need_deg else None
    ats, checks = ats_checks(resume, sections)
    comps["ats"] = ats / 100

    used = {k: v for k, v in comps.items() if v is not None}
    wsum = sum(WEIGHTS[k] for k in used)
    overall = 100 * sum(WEIGHTS[k] * v for k, v in used.items()) / wsum
    details = dict(r_sk=r_sk, weights=weights, preferred_only=preferred_only, alts=alts, title=title, req_y=req_y, res_y=res_y, ats=ats, checks=checks)
    return round(overall, 1), {k: (None if v is None else round(v * 100, 1)) for k, v in comps.items()}, details


def _verdict(score: float) -> str:
    if score >= 80:
        return "Excellent match. Apply with confidence and polish the details."
    if score >= 65:
        return "Good match. A few targeted edits can push you to the top of the pile."
    if score >= 50:
        return "Moderate match. Tailor your resume to this job before applying."
    if score >= 35:
        return "Weak match. Close the key skill gaps or target a closer-fit role."
    return "Low match for this posting. Consider the suggested roles below first."


def rank_roles(resume: str, resume_skills: dict, top: int = 5) -> list[dict]:
    out = []
    low = resume.lower()
    for role, spec in ROLES.items():
        core, bonus = list(spec["core"]), spec["bonus"]
        any_of = spec.get("any_of", [])
        c_hit = [s for s in core if s in resume_skills]
        if any_of:
            core = core + ["one of: " + " / ".join(any_of)]
            c_hit += [s for s in any_of if s in resume_skills][:1]
        b_hit = [s for s in bonus if s in resume_skills]
        cov = 0.7 * (len(c_hit) / len(core)) + 0.3 * (len(b_hit) / max(1, len(bonus)))
        title_bonus = 0.08 if any(t in low for t in spec["titles"]) else 0.0
        out.append({
            "role": role,
            "fit": round(min(1.0, cov + title_bonus) * 100),
            "have": c_hit + b_hit,
            "missing_core": [s for s in core if s not in resume_skills and not s.startswith("one of:")] + ([core[-1]] if any_of and not any(a in resume_skills for a in any_of) else []),
            "missing_bonus": [s for s in bonus if s not in resume_skills][:5],
        })
    out.sort(key=lambda r: r["fit"], reverse=True)
    return out[:top]


def rank_companies(resume_skills: dict, top: int = 8) -> list[dict]:
    out = []
    for name, prof in COMPANIES.items():
        focus = [s for s in prof["focus"] if s in SKILLS]
        hit = [s for s in focus if s in resume_skills]
        out.append({
            "company": name,
            "type": prof["type"],
            "fit": round(100 * len(hit) / max(1, len(focus))),
            "have": hit,
            "missing": [s for s in focus if s not in resume_skills],
            "roles": prof["roles"],
        })
    out.sort(key=lambda c: (c["fit"], len(c["have"])), reverse=True)
    return out[:top]


def _bullet_template(skill: str) -> str:
    cat = category_of(skill)
    if cat in ("Soft skill", "Process"):
        return f"Applied {skill} to coordinate a team of N people and deliver <project> X weeks early."
    if cat == "Language":
        return f"Built <feature/tool> in {skill} that cut <metric> by N% (or served N users)."
    return f"Used {skill} to <build/deploy/analyse> <what>, improving <metric> by N%."


def _what_if_gain(resume: str, jd: str, target_role: str, base: float, skill: str) -> float:
    add = resume + f"\nSkills: {skill}\n"
    new, _, _ = _core_score(add, jd, target_role, _split_sections(add))
    return round(new - base, 1)


def analyze(resume: str, jd: str, target_role: str = "", target_company: str = "") -> Result:
    resume, jd = resume.strip(), jd.strip()
    sections = _split_sections(resume)
    overall, comps, d = _core_score(resume, jd, target_role, sections)
    r_sk, weights, pref_only, alts = d["r_sk"], d["weights"], d["preferred_only"], d["alts"]

    matched = sorted([s for s in weights if s in r_sk], key=lambda s: -weights[s])
    missing_req = sorted([s for s in weights if s not in r_sk and s not in pref_only], key=lambda s: -weights[s])
    missing_pref = sorted([s for s in weights if s not in r_sk and s in pref_only], key=lambda s: -weights[s])

    res = Result(
        overall=overall, components=comps, matched=matched, missing_required=missing_req,
        missing_preferred=missing_pref, resume_skills=r_sk, jd_skills=weights, title=d["title"],
        resume_years=d["res_y"], required_years=d["req_y"], ats_score=d["ats"], ats_checks=d["checks"],
        verdict=_verdict(overall),
    )
    if not weights:
        res.notes.append("No known skills were detected in the job description, so the score relies on text similarity. Paste the full JD with its requirements for a sharper result.")
    if not r_sk:
        res.notes.append("No known skills were detected in the resume. If you uploaded a scanned PDF, paste the text instead.")

    res.roles = rank_roles(resume, r_sk)

    # ---- target company
    fit_company = find_company(target_company) if target_company.strip() else None
    all_comp = rank_companies(r_sk)
    res.companies = all_comp
    if target_company.strip():
        if fit_company:
            name, prof = fit_company
            focus = [s for s in prof["focus"] if s in SKILLS]
            hit = [s for s in focus if s in r_sk]
            cov = len(hit) / max(1, len(focus))
            combined = round(0.6 * overall + 0.4 * cov * 100, 1)
            res.target = {
                "company": name, "known": True, "type": prof["type"], "type_note": COMPANY_TYPES.get(prof["type"], ""),
                "profile_fit": round(cov * 100), "combined": combined, "have": hit,
                "missing": [s for s in focus if s not in r_sk], "tips": prof["tips"], "roles": prof["roles"],
            }
        else:
            res.target = {"company": target_company.strip(), "known": False, "combined": overall, "tips": [], "missing": [], "have": [], "roles": []}

    # ---- change plan, ranked by simulated score gain
    plan = []
    for s in missing_req[:8]:
        gain = _what_if_gain(resume, jd, target_role, overall, s)
        alt_txt = f" (or {' / '.join(alts[s])})" if s in alts else ""
        plan.append({"priority": "High", "kind": "skill", "title": f"Add {s}{alt_txt}", "gain": gain,
                     "detail": f"The job asks for {s} and your resume does not show it. If you have used it, add it to Skills and to a project/experience bullet. If not, build a small project or take a short course first.",
                     "example": _bullet_template(s)})
    for s in missing_pref[:4]:
        gain = _what_if_gain(resume, jd, target_role, overall, s)
        plan.append({"priority": "Medium", "kind": "skill", "title": f"Nice-to-have: {s}", "gain": gain,
                     "detail": f"Listed as preferred. Worth adding only if you genuinely have it.", "example": _bullet_template(s)})
    for c in d["checks"]:
        if not c.ok:
            plan.append({"priority": "Medium" if "Quantified" in c.label or "Skills" in c.label else "Low", "kind": "ats", "title": c.label, "gain": 0.0, "detail": c.tip, "example": ""})
    if comps.get("title") is not None and comps["title"] < 60:
        plan.append({"priority": "High", "kind": "title", "title": f"Mirror the job title: \"{d['title']}\"", "gain": 0.0,
                     "detail": "Put the target title in your headline/summary (e.g. 'Aspiring ' + title if you are a fresher) so ATS and recruiters see the match immediately.", "example": ""})
    if d["req_y"] and d["res_y"] < d["req_y"]:
        plan.append({"priority": "Medium", "kind": "experience", "title": f"Experience gap: JD wants ~{d['req_y']:g} yrs, resume shows ~{d['res_y']:g}", "gain": 0.0,
                     "detail": "Count internships, freelance work and substantial projects as experience, with dates. Be honest, and show depth through measurable projects.", "example": ""})
    if res.target and res.target["known"]:
        for s in res.target["missing"][:4]:
            if s not in missing_req:
                plan.append({"priority": "Medium", "kind": "company", "title": f"{res.target['company']} focus skill: {s}", "gain": 0.0,
                             "detail": f"{res.target['company']}-type employers commonly screen for {s}. Add it if true, or build evidence of it.", "example": _bullet_template(s)})
    order = {"High": 0, "Medium": 1, "Low": 2}
    plan.sort(key=lambda p: (order[p["priority"]], -p["gain"]))
    res.changes = plan

    # ---- projected score after truthfully adding the missing required skills
    add_skills = missing_req
    sim = resume + ("\nSkills: " + ", ".join(add_skills) + "\n" if add_skills else "")
    if d["title"] and (comps.get("title") or 0) < 60:
        sim = d["title"] + "\n" + sim
    proj, _, _ = _core_score(sim, jd, target_role, _split_sections(sim))
    res.projected = max(proj, overall)
    res.projected_resume_skills = add_skills

    # ---- rewritten skills section
    by_cat: dict[str, list[str]] = {}
    for s in sorted(r_sk, key=lambda x: -r_sk[x]):
        by_cat.setdefault(category_of(s), []).append(s)
    lines = [f"{cat}: {', '.join(v)}" for cat, v in by_cat.items()]
    if missing_req:
        lines.append("To add if true: " + ", ".join(missing_req))
    res.skills_section = "\n".join(lines)
    return res


def compare_runs(prev: dict, new: Result) -> dict:
    """Compare a previous run snapshot ({'overall', 'skills'}) with a new Result."""
    ps = set(prev.get("skills", []))
    ns = set(new.resume_skills)
    return {"delta": round(new.overall - prev.get("overall", 0), 1), "gained": sorted(ns - ps), "lost": sorted(ps - ns)}


def quick_preview(resume: str, jd: str, target_role: str = "") -> dict:
    """Cheap, instant feedback shown while the user is still typing (no simulations)."""
    resume, jd = (resume or "").strip(), (jd or "").strip()
    r_sk = skill_counts(resume) if resume else {}
    out: dict = {"resume_skills": list(r_sk), "jd_skills": [], "title": "", "overall": None,
                 "matched": [], "missing_required": [], "missing_preferred": [], "tips": []}
    if not jd:
        return out
    weights, pref_only, alts = _jd_skill_weights(jd, r_sk if resume else None)
    out["jd_skills"] = sorted(weights, key=lambda s: -weights[s])
    out["title"] = guess_title(jd, target_role)
    if not resume:
        return out
    sections = _split_sections(resume)
    overall, comps, d = _core_score(resume, jd, target_role, sections)
    out["overall"] = overall
    out["matched"] = sorted([s for s in weights if s in r_sk], key=lambda s: -weights[s])
    out["missing_required"] = sorted([s for s in weights if s not in r_sk and s not in pref_only], key=lambda s: -weights[s])
    out["missing_preferred"] = sorted([s for s in weights if s not in r_sk and s in pref_only], key=lambda s: -weights[s])
    tips = []
    if out["missing_required"]:
        tips.append("Add these to your Skills section and a project bullet if you really have them: " + ", ".join(out["missing_required"][:4]) + ".")
    if comps.get("title") is not None and comps["title"] < 60 and d["title"]:
        tips.append(f"Put the job title \"{d['title']}\" in your headline or summary.")
    if d["req_y"] and d["res_y"] < d["req_y"]:
        tips.append(f"The job asks ~{d['req_y']:g} years; your resume shows ~{d['res_y']:g}. Add dates for internships and projects.")
    bad = [c for c in d["checks"] if not c.ok]
    if bad:
        tips.append(bad[0].tip)
    out["tips"] = tips[:3]
    return out
