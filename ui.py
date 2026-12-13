"""Visual layer: green palette, CSS and Plotly charts."""
from __future__ import annotations

import html

import plotly.graph_objects as go

# ---- palette --------------------------------------------------------------
FOREST = "#0A2E22"
PINE = "#12503B"
EMERALD = "#0F9D6B"
SAGE = "#7CC4A0"
MINT = "#DDF5E8"
LIME = "#B6E04A"
CREAM = "#F3F8F2"
AMBER = "#E8A317"
CORAL = "#E5604D"
INK = "#12261E"
MUTED = "#5B7268"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'DM Sans', sans-serif; color: {INK}; }}
.stApp {{ background: radial-gradient(1200px 500px at 90% -10%, #d9f0df 0%, transparent 60%), {CREAM}; }}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding-top: 3.4rem; max-width: 1180px; }}
header[data-testid="stHeader"] {{ background: transparent; }}
/* themed alerts instead of Streamlit's default blue/red/yellow */
div[data-testid="stAlert"] {{ border-radius:14px; border:1px solid #CFE5D7; }}
div[data-testid="stAlert"][kind="info"], div[data-testid="stAlert"]:has(svg[data-testid="stAlertDynamicIcon"]) {{ background:{MINT}; color:{FOREST}; }}
div[data-testid="stAlert"] * {{ color:{FOREST}; }}

h1, h2, h3, .serif {{ font-family: 'Fraunces', serif !important; color: {FOREST}; letter-spacing: -0.01em; }}


.brandrow {{ display:flex; align-items:center; gap:11px; margin: 2px 0 6px 0; }}
.brandicon {{ display:inline-flex; align-items:center; justify-content:center; width:38px; height:38px; flex:none; border-radius:11px; background:#ffffff14; border:1px solid #ffffff26; color:{LIME}; }}
.brandicon svg {{ width:22px; height:22px; display:block; stroke:{LIME} !important; }}
.brand {{ font-family:'Fraunces',serif; font-size:1.4rem; font-weight:700; color:#fff; letter-spacing:-0.01em; line-height:1.1; }}
.brandline {{ height:2px; border-radius:2px; margin:10px 0 18px 0; background: linear-gradient(90deg, {LIME} 0%, {EMERALD} 55%, transparent 100%); }}
/* pull the brand to the very top of the sidebar */
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{ height:2.6rem; padding-bottom:0; }}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{ padding-top:.4rem; }}

/* hero */
.hero {{ background: linear-gradient(135deg, {FOREST} 0%, {PINE} 60%, {EMERALD} 130%); border-radius: 22px; padding: 34px 38px; color: #fff; position: relative; overflow: hidden; margin-bottom: 22px; }}
.hero:after {{ content:''; position:absolute; right:-60px; top:-60px; width:260px; height:260px; border-radius:50%; background: radial-gradient({LIME}55, transparent 70%); }}
.hero h1 {{ color:#fff !important; font-size: 2.4rem; margin: 0 0 6px 0; }}
.hero p {{ color: #CFEBDD; margin: 0; font-size: 1.05rem; max-width: 640px; }}
.hero .pill {{ display:inline-block; background:{LIME}; color:{FOREST}; font-weight:700; font-size:.72rem; letter-spacing:.08em; padding:4px 11px; border-radius:99px; margin-bottom:12px; text-transform:uppercase; }}

/* cards */
.card {{ background:#fff; border:1px solid #D5E6DA; border-radius:18px; padding:20px 22px; box-shadow: 0 6px 22px -14px {FOREST}66; margin-bottom: 14px; }}
.card h4 {{ margin:0 0 8px 0; color:{FOREST}; font-family:'Fraunces',serif; }}
.step {{ display:flex; gap:12px; align-items:flex-start; margin: 8px 0; }}
.step .n {{ min-width:28px; height:28px; border-radius:50%; background:{EMERALD}; color:#fff; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:.85rem; }}

/* chips */
.chip {{ display:inline-block; padding:5px 12px; margin:3px 5px 3px 0; border-radius:99px; font-size:.86rem; font-weight:600; border:1px solid transparent; }}
.chip.ok {{ background:{MINT}; color:{PINE}; border-color:#B4E3C9; }}
.chip.miss {{ background:#FDE7E3; color:#A93A2A; border-color:#F6C3BA; }}
.chip.pref {{ background:#FDF1D3; color:#8A6208; border-color:#F3DB9B; }}
.chip.neutral {{ background:#EEF3EF; color:{MUTED}; border-color:#DCE6DF; }}

/* bars */
.bar-row {{ margin: 10px 0; }}
.bar-row .lbl {{ display:flex; justify-content:space-between; font-size:.9rem; font-weight:600; margin-bottom:4px; }}
.bar {{ height:10px; background:#E6EFE8; border-radius:99px; overflow:hidden; }}
.bar > span {{ display:block; height:100%; border-radius:99px; }}

/* score */
.big {{ font-family:'Fraunces',serif; font-size:3.6rem; font-weight:700; line-height:1; color:{FOREST}; }}
.delta {{ display:inline-block; padding:4px 12px; border-radius:99px; font-weight:700; font-size:.85rem; }}
.delta.up {{ background:{MINT}; color:{PINE}; }}
.delta.down {{ background:#FDE7E3; color:#A93A2A; }}
.badge {{ display:inline-block; padding:3px 10px; border-radius:99px; font-size:.75rem; font-weight:700; }}
.badge.High {{ background:#FDE7E3; color:#A93A2A; }}
.badge.Medium {{ background:#FDF1D3; color:#8A6208; }}
.badge.Low {{ background:#EEF3EF; color:{MUTED}; }}
.gain {{ background:{LIME}; color:{FOREST}; font-weight:700; padding:3px 10px; border-radius:99px; font-size:.78rem; }}
.verdict {{ background: linear-gradient(90deg, {MINT}, #fff); border-left:5px solid {EMERALD}; border-radius:12px; padding:14px 18px; font-weight:600; color:{FOREST}; }}
.note {{ background:#FDF7E4; border-left:5px solid {AMBER}; border-radius:12px; padding:12px 16px; color:#6b5106; margin: 8px 0; font-size:.92rem; }}
.small {{ color:{MUTED}; font-size:.85rem; }}

/* inputs & buttons */
.stButton > button[kind="primary"], .stDownloadButton > button {{ background: linear-gradient(135deg, {EMERALD}, {PINE}); color:#fff; border:0; border-radius:12px; padding:.7rem 1.4rem; font-weight:700; box-shadow: 0 10px 22px -12px {PINE}; }}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button:hover {{ filter: brightness(1.08); color:#fff; }}
.stButton > button:not([kind="primary"]) {{ border-radius:12px; border:1px solid {SAGE}; color:{PINE}; background:#fff; }}
.stTextArea textarea, .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {{ border-radius:12px !important; border:1px solid #BFD9C8 !important; background:#fff !important; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; background:#E3F1E6; padding:6px; border-radius:14px; }}
.stTabs [data-baseweb="tab"] {{ border-radius:10px; padding:8px 16px; font-weight:600; color:{PINE}; height:auto; }}
.stTabs [aria-selected="true"] {{ background:#fff !important; color:{FOREST} !important; box-shadow:0 2px 8px -4px {FOREST}88; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none; }}
section[data-testid="stSidebar"] {{ background: linear-gradient(180deg, {FOREST}, {PINE}); }}
section[data-testid="stSidebar"] * {{ color:#E6F5EC !important; }}
section[data-testid="stSidebar"] .stButton > button {{ background:#ffffff14; border:1px solid #ffffff40; color:#fff !important; }}
details {{ border:1px solid #D5E6DA !important; border-radius:14px !important; background:#fff; }}

/* invisible bridge that keeps your text after a refresh */
div[data-testid="stElementContainer"]:has(iframe[height="0"]) {{ display:none; }}
.stCustomComponentV1 {{ display:none; }}

/* ---------- tablets & phones ---------- */
@media (max-width: 900px) {{
  .block-container {{ padding-left: 1.1rem; padding-right: 1.1rem; }}
  .hero {{ padding: 26px 24px; }}
  .hero h1 {{ font-size: 2rem; }}
}}
@media (max-width: 640px) {{
  .block-container {{ padding: 2.6rem .75rem 2rem .75rem; }}
  .hero {{ padding: 20px 18px; border-radius: 18px; margin-bottom: 14px; }}
  .hero h1 {{ font-size: 1.55rem; line-height: 1.2; }}
  .hero p {{ font-size: .93rem; }}
  .hero:after {{ width: 150px; height: 150px; right: -50px; top: -50px; }}
  .card {{ padding: 14px 15px; border-radius: 15px; }}
  .big {{ font-size: 2.6rem; }}
  h4 {{ font-size: 1.05rem !important; }}
  .chip {{ font-size: .8rem; padding: 4px 10px; margin: 2px 4px 2px 0; }}
  .verdict {{ font-size: .93rem; padding: 12px 14px; }}
  /* 16px inputs stop iOS Safari from zooming in when you tap a box */
  .stTextArea textarea, .stTextInput input, .stSelectbox div[data-baseweb="select"] {{ font-size: 16px !important; }}
  /* tabs: one swipeable row */
  .stTabs [data-baseweb="tab-list"] {{ overflow-x: auto; flex-wrap: nowrap; padding: 4px; scrollbar-width: none; }}
  .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {{ display: none; }}
  .stTabs [data-baseweb="tab"] {{ padding: 7px 12px; font-size: .86rem; white-space: nowrap; flex: 0 0 auto; }}
  .stButton > button, .stDownloadButton > button {{ min-height: 46px; }}
  .step {{ gap: 9px; }}
  .bar-row .lbl {{ font-size: .84rem; }}
}}
</style>
"""


def brand_html() -> str:
    """Sidebar brand: Lucide 'FileSearch' icon on the same line, before the app name."""
    icon = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/>'
        '<path d="M14 2v5a1 1 0 0 0 1 1h5"/><circle cx="11.5" cy="14.5" r="2.5"/><path d="M13.3 16.3 15 18"/></svg>'
    )
    return f"<div class='brandrow'><span class='brandicon'>{icon}</span><span class='brand'>Resume Matcher</span></div>"


def esc(x) -> str:
    return html.escape(str(x))


def chips(items, kind="ok") -> str:
    if not items:
        return "<span class='small'>none</span>"
    return "".join(f"<span class='chip {kind}'>{esc(i)}</span>" for i in items)


def bar(label: str, value: float | None, note: str = "") -> str:
    if value is None:
        return f"<div class='bar-row'><div class='lbl'><span>{esc(label)}</span><span class='small'>not applicable</span></div><div class='bar'></div></div>"
    color = EMERALD if value >= 70 else AMBER if value >= 45 else CORAL
    n = f" <span class='small'>{esc(note)}</span>" if note else ""
    return (f"<div class='bar-row'><div class='lbl'><span>{esc(label)}{n}</span><span>{value:.0f}%</span></div>"
            f"<div class='bar'><span style='width:{max(2, min(100, value))}%;background:{color}'></span></div></div>")


def score_color(v: float) -> str:
    return EMERALD if v >= 65 else AMBER if v >= 45 else CORAL


def gauge(value: float, projected: float | None = None) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value,
        number={"suffix": "%", "font": {"size": 46, "family": "Fraunces, serif", "color": FOREST}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": MUTED, "tickfont": {"size": 10}},
            "bar": {"color": score_color(value), "thickness": 0.28},
            "bgcolor": "#E6EFE8", "borderwidth": 0,
            "steps": [{"range": [0, 45], "color": "#FBE3DE"}, {"range": [45, 65], "color": "#FBF0D0"}, {"range": [65, 100], "color": MINT}],
            **({"threshold": {"line": {"color": FOREST, "width": 4}, "thickness": 0.8, "value": projected}} if projected and projected > value + 0.5 else {}),
        }))
    fig.update_layout(height=230, margin=dict(l=20, r=20, t=20, b=0), paper_bgcolor="rgba(0,0,0,0)", font={"family": "DM Sans"})
    return fig


def radar(categories: list[str], resume_vals: list[float], jd_vals: list[float]) -> go.Figure:
    cats = categories + categories[:1]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=jd_vals + jd_vals[:1], theta=cats, name="Job needs", fill="toself", line=dict(color=CORAL, width=2), fillcolor="rgba(229,96,77,.15)"))
    fig.add_trace(go.Scatterpolar(r=resume_vals + resume_vals[:1], theta=cats, name="Your resume", fill="toself", line=dict(color=EMERALD, width=3), fillcolor="rgba(15,157,107,.25)"))
    fig.update_layout(height=340, margin=dict(l=40, r=40, t=20, b=20), paper_bgcolor="rgba(0,0,0,0)",
                      polar=dict(bgcolor="rgba(255,255,255,.6)", radialaxis=dict(visible=True, gridcolor="#D5E6DA", tickfont=dict(size=9))),
                      legend=dict(orientation="h", y=-0.1), font={"family": "DM Sans", "color": INK})
    return fig


def hbar(labels: list[str], values: list[float]) -> go.Figure:
    fig = go.Figure(go.Bar(x=values[::-1], y=labels[::-1], orientation="h",
                           marker=dict(color=[score_color(v) for v in values[::-1]]),
                           text=[f"{v:.0f}%" for v in values[::-1]], textposition="outside", cliponaxis=False))
    fig.update_layout(height=max(220, 52 * len(labels)), margin=dict(l=10, r=40, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      xaxis=dict(range=[0, 115], showgrid=False, visible=False), yaxis=dict(tickfont=dict(size=12), automargin=True), font={"family": "DM Sans", "color": INK})
    return fig
