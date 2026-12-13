<p align="center"><img src="assets/logo.svg" width="72" alt="Resume Matcher logo"></p>

# Resume Matcher

Upload your resume, paste a job description, and get:

- **An accurate match score** from six weighted signals (skills, text similarity, title, experience, education, ATS quality).
- **A ranked change plan** - each missing skill shows the points it would add (simulated), with example bullets.
- **Best-fit roles** for your resume and **best-fit companies** by hiring pattern.
- **A plan for your target company** (e.g. Amazon, TCS, Razorpay): what they screen for, what you lack, what to do.
- **A progress tracker** - edit your resume, run again, and see the score change and new skills detected.
- **Live suggestions** while you type: detected skills, a quick match score and what to add, before you press Analyze.
- **Works on phones**: a single-column layout with swipeable tabs.
- **Keeps your text after a refresh**: saved in your own browser (localStorage), never on a server. *Clear all* erases it.
- A downloadable Markdown report.

100% offline: no API keys, nothing leaves your computer.

> **Honest note:** scores are estimates from keyword and structure analysis. Company profiles are general public hiring patterns, not official requirements. Nothing here guarantees an interview or offer. Only add skills you genuinely have.

## How the score works

| Signal | Weight | What it measures |
|---|---|---|
| Skill coverage | 45% | ~110 skills with aliases; required skills count more than "nice to have"; "Django **or** FastAPI" counts as one |
| Text similarity | 20% | TF-IDF (1-2 word phrases), calibrated |
| Title alignment | 10% | Does your resume reflect the target job title |
| Experience | 10% | Years estimated from your date ranges vs. years asked |
| Education | 5% | Degree level asked vs. found |
| Resume quality | 10% | 10 ATS checks (contact, sections, numbers, action verbs, length) |

Signals that do not apply (e.g. the job asks for no years) are dropped and the rest re-normalised.

## Run it

Requires Python 3.10+.

```bash
# 1. open a terminal in this folder
cd resume-matcher

# 2. create a virtual environment
python -m venv .venv

# 3. activate it
#    Windows (PowerShell):  .venv\Scripts\Activate.ps1
#    Windows (cmd):         .venv\Scripts\activate.bat
#    macOS / Linux:         source .venv/bin/activate

# 4. install
pip install -r requirements.txt

# 5. start
streamlit run app.py
```

Your browser opens at <http://localhost:8501>. Click **Load sample data** for a demo.

Run the tests (optional): `pip install -r requirements-dev.txt && pytest -q`

## Push to GitHub, step by step

**One-time: create an empty repo.** On github.com click **New repository**, name it `resume-matcher`, leave "Add a README" unticked, click **Create**. Copy its URL, e.g. `https://github.com/YOUR-USERNAME/resume-matcher.git`.

**If this folder is not yet a git repo** (you downloaded the ZIP):

```bash
git init
git add .
git commit -m "Upgrade: accurate matcher, role + company suggestions, green UI"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/resume-matcher.git
git push -u origin main
```

**If you cloned the original repo** (it already has a remote):

```bash
git checkout -b upgrade-matcher-pro
git add .
git commit -m "Upgrade: accurate matcher, role + company suggestions, green UI"
git push -u origin upgrade-matcher-pro
```
Then open the link GitHub prints to create a pull request, or merge into `main` yourself.

**Login:** when git asks for a password, GitHub needs a *Personal Access Token*, not your account password (GitHub > Settings > Developer settings > Personal access tokens > generate with `repo` scope). Or install GitHub CLI and run `gh auth login` once.

**Later changes:** `git add . && git commit -m "describe change" && git push`

## Deploy free on Streamlit Community Cloud

1. Push the project to GitHub (steps above). `app.py` and `requirements.txt` must be at the top level of the repo.
2. Go to <https://share.streamlit.io> and sign in with GitHub.
3. Click **Create app** > deploy from an existing repo.
4. Fill in: Repository `YOUR-USERNAME/resume-matcher`, Branch `main`, Main file path `app.py`, and choose an App URL.
5. Open **Advanced settings** and select Python **3.12**.
6. Click **Deploy**. The first build takes a few minutes. Every later `git push` redeploys automatically.

Free apps sleep after a few days without visitors; anyone can wake them with one click. The app keeps nothing between sessions: resumes are processed in memory only.

To keep the app private to your own computer while developing, run
`streamlit run app.py --server.address localhost` (do not put `address` in `config.toml`; it breaks cloud deploys).

## Project layout

```
app.py                  Streamlit UI (live suggestions, tabs, history tracker)
storage.py              Browser-storage bridge so text survives a refresh
storage_frontend/       Tiny HTML component used by storage.py
ui.py                   Green palette, CSS, Plotly charts
sample_data.py          Demo resume + job description
matcher/
  analyzer.py           Scoring engine, ATS checks, change plan, what-if simulation
  skills.py             Skill taxonomy and alias matching
  roles.py              Role catalogue (core/bonus skills)
  companies.py          Company profiles (edit to add your own)
  report.py             Markdown report
.streamlit/config.toml  Theme (green palette) and server settings
tests/                  pytest suite (engine + headless app run)
```

## Customise

- **Colours:** edit the palette constants at the top of `ui.py` and `[theme]` in `.streamlit/config.toml`.
- **Add a skill:** add a line to `SKILLS` in `matcher/skills.py`.
- **Add a company or role:** add an entry to `COMPANIES` / `ROLES`.
