"""Markdown report so the user can keep / share the analysis."""
from __future__ import annotations

from datetime import date

from .analyzer import Result


def build_report(r: Result, target_company: str = "") -> str:
    L = [f"# Resume match report - {date.today():%d %b %Y}", ""]
    L += [f"**Target role:** {r.title or 'n/a'}" + (f"  \n**Target company:** {target_company}" if target_company else ""), ""]
    L += [f"## Score: {r.overall:.0f}/100", r.verdict, "",
          f"Potential after the suggested changes: **{r.projected:.0f}/100** (only if you can truthfully add those skills).", ""]
    L += ["| Component | Score |", "|---|---|"]
    for k, v in r.components.items():
        L.append(f"| {k} | {'n/a' if v is None else f'{v:.0f}'} |")
    L += ["", "## Skills", f"- Matched: {', '.join(r.matched) or 'none'}",
          f"- Missing (required): {', '.join(r.missing_required) or 'none'}",
          f"- Missing (preferred): {', '.join(r.missing_preferred) or 'none'}", "", "## Change plan"]
    for i, c in enumerate(r.changes, 1):
        gain = f" (+{c['gain']:.1f} pts)" if c["gain"] else ""
        L.append(f"{i}. **[{c['priority']}] {c['title']}**{gain} - {c['detail']}")
        if c["example"]:
            L.append(f"   - Example bullet: {c['example']}")
    L += ["", "## Best-fit roles"]
    for x in r.roles:
        L.append(f"- {x['role']}: {x['fit']}% (missing: {', '.join(x['missing_core']) or 'nothing core'})")
    L += ["", "## Company fit (general hiring patterns, not guarantees)"]
    for x in r.companies:
        L.append(f"- {x['company']} ({x['type']}): {x['fit']}%")
    if r.target:
        L += ["", f"## Plan for {r.target['company']}"]
        if r.target["known"]:
            L.append(f"Profile fit {r.target['profile_fit']}%, combined with this job {r.target['combined']:.0f}%.")
            L += [f"- {t}" for t in r.target["tips"]]
        else:
            L.append("No built-in profile for this company; analysis is based on the job description only.")
    L += ["", "## Suggested Skills section", "```", r.skills_section, "```", "",
          "_Scores are estimates from keyword and structure analysis. They do not guarantee interviews or offers._"]
    return "\n".join(L)
