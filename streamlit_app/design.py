"""Design system for the Student Performance Analysis app.

One place for the palette, the global CSS, the Altair chart theme and small reusable HTML
components (hero, KPI cards, section headers, badges, finding cards). Pages compose these
instead of writing their own CSS. Purely presentational: no data is read or computed here.
"""
from __future__ import annotations

from html import escape

import altair as alt
import streamlit as st

# ---- Palette ------------------------------------------------------------------------------------
BG, SIDEBAR_BG = "#0B1120", "#080D19"
CARD, CARD_2 = "#151F32", "#1B2940"
BORDER, BORDER_SOFT = "#22314B", "#1A2539"
BLUE, TEAL, AMBER = "#3B82F6", "#14B8A6", "#F59E0B"
ROSE, VIOLET = "#F87171", "#A78BFA"
TEXT, TEXT_2, TEXT_3 = "#F1F5F9", "#94A3B8", "#64748B"
GRID, DOMAIN = "#1C2940", "#2A3A55"
MUTED_MARK = "#334155"          # non-highlighted marks (e.g. "not selected", "not significant")
TRACK_A_COLOR, TRACK_B_COLOR = BLUE, AMBER

# Sequential (magnitude) ramp for a dark surface: low values recede into the background.
SEQ = ["#16243C", "#1C3560", "#1F4A86", "#2563EB", "#3B82F6", "#60A5FA", "#93C5FD"]
# Diverging: rose <-> neutral slate <-> blue (the midpoint is a dark neutral, not white).
DIV_RANGE = ["#F87171", "#7F3B4A", "#26324A", "#2B5BA8", "#60A5FA"]
FONT = "Inter, 'Segoe UI Variable Text', 'Segoe UI', system-ui, -apple-system, sans-serif"


# ---- Altair theme -------------------------------------------------------------------------------
@alt.theme.register("sp_dark", enable=True)
def _sp_dark() -> alt.theme.ThemeConfig:
    axis = {
        "domainColor": DOMAIN, "gridColor": GRID, "tickColor": DOMAIN, "labelColor": TEXT_2, "titleColor": "#CBD5E1",
        "labelFont": FONT, "titleFont": FONT, "labelFontSize": 11.5, "titleFontSize": 12, "titleFontWeight": 500,
        "titlePadding": 10, "labelPadding": 6, "gridOpacity": 1,
    }
    return {
        "config": {
            "background": "transparent",
            "font": FONT,
            "view": {"stroke": "transparent"},
            "axis": axis,
            "axisBand": {"grid": False},
            "legend": {"labelColor": "#CBD5E1", "titleColor": TEXT_2, "labelFont": FONT, "titleFont": FONT,
                       "labelFontSize": 12, "titleFontSize": 11.5, "titleFontWeight": 500, "symbolType": "circle",
                       "symbolSize": 90},
            "title": {"color": TEXT, "font": FONT, "fontSize": 14, "fontWeight": 600, "anchor": "start", "offset": 12,
                      "subtitleColor": TEXT_2, "subtitleFont": FONT},
            "header": {"labelColor": "#CBD5E1", "titleColor": TEXT_2, "labelFont": FONT, "titleFont": FONT},
            "range": {"category": [BLUE, AMBER, TEAL, VIOLET, "#F472B6", TEXT_2], "ramp": SEQ, "diverging": DIV_RANGE},
            "bar": {"color": BLUE}, "line": {"color": BLUE}, "point": {"color": BLUE}, "rect": {"color": BLUE},
            "text": {"color": "#CBD5E1", "font": FONT},
            "rule": {"color": TEXT_3},
            "boxplot": {"box": {"color": BLUE}, "median": {"color": TEXT}, "rule": {"color": TEXT_2},
                        "outliers": {"color": TEXT_2}},
        }
    }


def chart(c) -> None:
    """Render an Altair chart with the app theme (not Streamlit's default chart theme)."""
    st.altair_chart(c, theme=None, width="stretch")


# ---- Global CSS ---------------------------------------------------------------------------------
_CSS = f"""
<style>
:root {{
  --sp-bg:{BG}; --sp-card:{CARD}; --sp-card2:{CARD_2}; --sp-border:{BORDER}; --sp-border-soft:{BORDER_SOFT};
  --sp-blue:{BLUE}; --sp-teal:{TEAL}; --sp-amber:{AMBER}; --sp-rose:{ROSE};
  --sp-text:{TEXT}; --sp-text2:{TEXT_2}; --sp-text3:{TEXT_3};
}}
html, body, [data-testid="stAppViewContainer"] {{ font-feature-settings: "cv11", "ss01"; }}
[data-testid="stAppViewContainer"] {{
  background: radial-gradient(1200px 500px at 85% -10%, rgba(59,130,246,0.07), transparent 60%), var(--sp-bg);
}}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMainBlockContainer"], .block-container {{ max-width: 1360px; padding-top: 2.2rem; padding-bottom: 4rem; }}

/* Typography ----------------------------------------------------------------------------------- */
h1, h2, h3, h4 {{ letter-spacing: -0.015em; color: var(--sp-text); }}
[data-testid="stCaptionContainer"], .stCaption {{ color: var(--sp-text2) !important; }}
.material-symbols-rounded, .sp-icon {{
  font-family: "Material Symbols Rounded"; font-weight: normal; font-style: normal; line-height: 1;
  letter-spacing: normal; text-transform: none; display: inline-block; white-space: nowrap; direction: ltr;
  -webkit-font-feature-settings: "liga"; font-feature-settings: "liga"; -webkit-font-smoothing: antialiased;
  font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24;
}}

/* Sidebar -------------------------------------------------------------------------------------- */
[data-testid="stSidebar"] {{ border-right: 1px solid var(--sp-border-soft); }}
[data-testid="stSidebarContent"] {{ padding-top: 0.25rem; }}
[data-testid="stSidebarHeader"] {{ height: 1.75rem; min-height: 1.75rem; }}
.sp-brand {{ display:flex; align-items:center; gap:12px; padding: 4px 4px 18px 4px; margin-bottom: 6px;
  border-bottom: 1px solid var(--sp-border-soft); }}
.sp-brand-mark {{ width:40px; height:40px; border-radius:11px; display:grid; place-items:center; flex:none;
  background: linear-gradient(135deg, #2563EB 0%, #14B8A6 100%); box-shadow: 0 6px 18px rgba(37,99,235,0.28); }}
.sp-brand-mark .sp-icon {{ color:white; font-size:23px; }}
.sp-brand-name {{ font-weight:700; font-size:0.98rem; color:var(--sp-text); line-height:1.15; }}
.sp-brand-sub {{ font-size:0.74rem; color:var(--sp-text2); margin-top:2px; letter-spacing:0.01em; }}
.sp-nav-label {{ font-size:0.68rem; font-weight:600; letter-spacing:0.09em; text-transform:uppercase;
  color: var(--sp-text3); margin: 14px 0 4px 6px; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a {{
  border-radius: 9px; padding: 5px 10px; margin: 1px 0; border-left: 3px solid transparent; transition: background .12s;
}}
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {{ background: #111A2B; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a span {{ color: #AEBBCF; font-size: 0.9rem; }}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"],
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"][aria-current="page"] {{
  background: linear-gradient(90deg, rgba(59,130,246,0.18), rgba(59,130,246,0.04));
  border-left: 3px solid var(--sp-blue);
}}
[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] span {{ color: var(--sp-text); font-weight: 600; }}

/* Track switch (sidebar radio rendered as two cards) */
.st-key-track-switch [role="radiogroup"] {{ display:grid; grid-template-columns:1fr; gap:8px; }}
.st-key-track-switch [role="radiogroup"] > div {{ width:100%; margin:0; }}
.st-key-track-switch [data-testid="stRadioOption"] {{
  margin:0; padding:10px 12px; border-radius:10px; border:1px solid var(--sp-border); background:#0E1626;
  width:100%; transition: border-color .12s, background .12s;
}}
.st-key-track-switch [data-testid="stRadioOption"]:hover {{ border-color:#33476B; }}
.st-key-track-switch [data-testid="stRadioOption"][data-selected="true"] {{
  border-color: var(--sp-blue); background: linear-gradient(90deg, rgba(59,130,246,0.22), rgba(59,130,246,0.05));
}}
.st-key-track-switch [role="radiogroup"] > div:nth-child(2) [data-testid="stRadioOption"][data-selected="true"] {{
  border-color: var(--sp-amber); background: linear-gradient(90deg, rgba(245,158,11,0.22), rgba(245,158,11,0.05));
}}
.st-key-track-switch [role="radiogroup"] > div:nth-child(2) [data-selected="true"] > div > div:first-child:not([data-testid]) {{
  background-color: var(--sp-amber) !important; border-color: var(--sp-amber) !important;
}}
.st-key-track-switch [role="radiogroup"] p {{ font-size:0.88rem; font-weight:600; }}
.sp-side-note {{ font-size:0.76rem; color:var(--sp-text2); line-height:1.45; padding: 8px 4px 0 4px; }}
.sp-side-warn {{ margin-top:10px; padding:10px 12px; border-radius:10px; font-size:0.78rem; line-height:1.45;
  color:#FCD9A0; background: rgba(245,158,11,0.10); border:1px solid rgba(245,158,11,0.35); }}
.sp-side-ok {{ margin-top:10px; padding:10px 12px; border-radius:10px; font-size:0.78rem; line-height:1.45;
  color:#BFDBFE; background: rgba(59,130,246,0.09); border:1px solid rgba(59,130,246,0.30); }}

/* Cards: any st.container(key="card-...") becomes a card --------------------------------------- */
[class*="st-key-card-"] {{
  background: var(--sp-card); border: 1px solid var(--sp-border-soft); border-radius: 16px;
  padding: 20px 22px 18px 22px; box-shadow: 0 1px 0 rgba(255,255,255,0.02) inset, 0 10px 30px rgba(2,6,23,0.35);
}}
.sp-card {{ background: var(--sp-card); border:1px solid var(--sp-border-soft); border-radius:16px; padding:20px 22px; }}
.sp-card-title {{ font-size:1rem; font-weight:650; color:var(--sp-text); margin:0 0 2px 0; }}
.sp-card-sub {{ font-size:0.82rem; color:var(--sp-text2); margin:0 0 12px 0; }}

/* Native metrics as KPI tiles */
[data-testid="stMetric"] {{
  background: var(--sp-card); border:1px solid var(--sp-border-soft); border-radius:14px; padding:14px 16px;
}}
[data-testid="stMetricLabel"] p {{ color: var(--sp-text2); font-size:0.8rem; font-weight:500; }}
[data-testid="stMetricValue"] {{ font-variant-numeric: tabular-nums; }}

/* Tabs as a segmented bar */
[data-testid="stTabs"] [role="tablist"] {{ gap: 4px; background: #0E1626; padding: 4px; border-radius: 12px;
  border: 1px solid var(--sp-border-soft); width: fit-content; max-width: 100%; overflow-x: auto; box-shadow: none; }}
[data-testid="stTab"] {{ padding: 6px 15px !important; border-radius: 9px; height: auto !important; box-shadow: none !important;
  border-bottom: none !important; transition: background .12s; }}
[data-testid="stTab"]::after, [data-testid="stTab"]::before {{ display: none !important; }}
[data-testid="stTab"] p {{ font-size: 0.86rem; font-weight: 550; color: var(--sp-text2) !important; }}
[data-testid="stTab"]:hover {{ background: #142036; }}
[data-testid="stTab"][aria-selected="true"] {{ background: var(--sp-card2); box-shadow: 0 1px 0 rgba(255,255,255,0.04) inset; }}
[data-testid="stTab"][aria-selected="true"] p {{ color: var(--sp-text) !important; }}
[data-testid="stTabs"] [role="tabpanel"] {{ padding-top: 1.1rem; }}

/* Expanders, inputs, buttons, tables */
[data-testid="stExpander"] details {{ background: var(--sp-card); border: 1px solid var(--sp-border-soft); border-radius: 12px; }}
[data-testid="stExpander"] summary p {{ font-weight: 550; }}
[data-testid="stDownloadButton"] button, [data-testid="stBaseButton-secondary"] {{
  background: #111A2B; border: 1px solid var(--sp-border); font-size: 0.84rem;
}}
[data-testid="stDownloadButton"] button:hover {{ border-color: var(--sp-blue); color: #BFDBFE; }}
[data-testid="stDataFrame"] {{ border-radius: 12px; overflow: hidden; }}
[data-testid="stAlert"] {{ border-radius: 12px; }}
hr {{ border-color: var(--sp-border-soft) !important; }}

/* Page header ---------------------------------------------------------------------------------- */
.sp-page-head {{ margin: 0 0 1.4rem 0; }}
.sp-eyebrow {{ font-size:0.72rem; font-weight:650; letter-spacing:0.12em; text-transform:uppercase; color:var(--sp-teal); }}
.sp-page-title {{ font-size:2rem; font-weight:750; letter-spacing:-0.02em; color:var(--sp-text); margin:4px 0 6px 0; line-height:1.15; }}
.sp-page-sub {{ font-size:0.95rem; color:var(--sp-text2); max-width: 900px; line-height:1.55; }}
.sp-section {{ display:flex; align-items:flex-end; justify-content:space-between; gap:16px; margin: 2.1rem 0 0.9rem 0; }}
.sp-section-title {{ font-size:1.2rem; font-weight:680; color:var(--sp-text); letter-spacing:-0.01em; }}
.sp-section-sub {{ font-size:0.86rem; color:var(--sp-text2); margin-top:3px; }}

/* Hero ----------------------------------------------------------------------------------------- */
.sp-hero {{ position:relative; overflow:hidden; border-radius:20px; padding: 34px 38px 30px 38px;
  border:1px solid #213459;
  background:
    radial-gradient(600px 280px at 92% 0%, rgba(20,184,166,0.20), transparent 60%),
    radial-gradient(700px 320px at 10% 120%, rgba(59,130,246,0.28), transparent 60%),
    linear-gradient(135deg, #12203D 0%, #0F1A30 55%, #0C1426 100%);
}}
.sp-hero::after {{ content:""; position:absolute; inset:0; pointer-events:none;
  background-image: linear-gradient(rgba(148,163,184,0.05) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(148,163,184,0.05) 1px, transparent 1px);
  background-size: 34px 34px; mask-image: linear-gradient(90deg, transparent 35%, black 100%); }}
.sp-hero > * {{ position:relative; z-index:1; }}
.sp-hero-title {{ font-size:2.45rem; font-weight:780; letter-spacing:-0.03em; color:#FFFFFF; line-height:1.1; margin:10px 0 6px 0; }}
.sp-hero-sub {{ font-size:1.15rem; font-weight:500; color:#93C5FD; margin-bottom:14px; }}
.sp-hero-text {{ font-size:0.95rem; color:#CBD5E1; max-width:760px; line-height:1.6; }}
.sp-chips {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:18px; }}
.sp-chip {{ display:inline-flex; align-items:center; gap:6px; padding:5px 11px; border-radius:999px; font-size:0.78rem;
  color:#CBD5E1; background: rgba(15,23,42,0.55); border:1px solid rgba(148,163,184,0.18); }}
.sp-chip .sp-icon {{ font-size:15px; color:#93C5FD; }}

/* KPI cards ------------------------------------------------------------------------------------ */
.sp-kpis {{ display:grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap:14px; margin-top:18px; }}
.sp-kpis.n4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
@media (max-width: 1250px) {{ .sp-kpis {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
  .sp-kpis.n4 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (max-width: 720px) {{ .sp-kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
.sp-kpi {{ position:relative; background: var(--sp-card); border:1px solid var(--sp-border-soft); border-radius:16px;
  padding:16px 18px 15px 18px; overflow:hidden; }}
.sp-kpi.accent {{ border-color: rgba(59,130,246,0.45);
  background: linear-gradient(160deg, rgba(59,130,246,0.16) 0%, rgba(20,184,166,0.06) 60%, var(--sp-card) 100%); }}
.sp-kpi-top {{ display:flex; align-items:center; justify-content:space-between; }}
.sp-kpi-label {{ font-size:0.78rem; font-weight:550; color:var(--sp-text2); letter-spacing:0.01em; }}
.sp-kpi-icon {{ width:30px; height:30px; border-radius:9px; display:grid; place-items:center; }}
.sp-kpi-icon .sp-icon {{ font-size:18px; }}
.sp-kpi-value {{ font-size:2rem; font-weight:750; color:var(--sp-text); letter-spacing:-0.02em; margin-top:10px;
  font-variant-numeric: tabular-nums; line-height:1.1; }}
.sp-kpi-value small {{ font-size:1rem; font-weight:600; color:var(--sp-text2); margin-left:4px; }}
.sp-kpi-note {{ font-size:0.76rem; color:var(--sp-text2); margin-top:6px; line-height:1.4; }}

/* Badges & finding cards ----------------------------------------------------------------------- */
.sp-badge {{ display:inline-flex; align-items:center; gap:5px; padding:3px 9px; border-radius:999px; font-size:0.72rem;
  font-weight:600; letter-spacing:0.01em; white-space:nowrap; }}
.sp-badge .sp-icon {{ font-size:14px; }}
.sp-badge.sig {{ color:#5EEAD4; background:rgba(20,184,166,0.13); border:1px solid rgba(20,184,166,0.40); }}
.sp-badge.ns {{ color:#A3B1C6; background:rgba(100,116,139,0.14); border:1px solid rgba(100,116,139,0.35); }}
.sp-badge.robust {{ color:#BFDBFE; background:rgba(59,130,246,0.12); border:1px solid rgba(59,130,246,0.38); }}
.sp-badge.fragile {{ color:#FECACA; background:rgba(248,113,113,0.10); border:1px solid rgba(248,113,113,0.38); }}
.sp-badge.trackb {{ color:#FCD9A0; background:rgba(245,158,11,0.12); border:1px solid rgba(245,158,11,0.40); }}
.sp-findings {{ display:grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap:14px; }}
@media (max-width: 1250px) {{ .sp-findings {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (max-width: 720px) {{ .sp-findings {{ grid-template-columns: 1fr; }} }}
.sp-finding {{ background: var(--sp-card); border:1px solid var(--sp-border-soft); border-radius:14px; padding:16px 18px;
  display:flex; flex-direction:column; gap:10px; }}
.sp-finding.sig {{ border-color: rgba(20,184,166,0.45);
  background: linear-gradient(170deg, rgba(20,184,166,0.10), var(--sp-card) 55%); }}
.sp-finding-head {{ display:flex; align-items:center; justify-content:space-between; gap:8px; }}
.sp-test-id {{ font-size:0.72rem; font-weight:700; color:#93C5FD; background:rgba(59,130,246,0.12);
  border:1px solid rgba(59,130,246,0.30); padding:2px 8px; border-radius:7px; letter-spacing:0.03em; }}
.sp-finding-q {{ font-size:0.92rem; font-weight:600; color:var(--sp-text); line-height:1.35; min-height:2.5em; }}
.sp-stats {{ display:grid; grid-template-columns: 1fr 1fr 1fr; gap:6px; padding-top:10px; border-top:1px solid var(--sp-border-soft); }}
.sp-stat-k {{ font-size:0.68rem; color:var(--sp-text3); text-transform:uppercase; letter-spacing:0.06em; }}
.sp-stat-v {{ font-size:0.92rem; color:var(--sp-text); font-weight:650; font-variant-numeric: tabular-nums; margin-top:2px; }}
.sp-stat-v.muted {{ color: var(--sp-text2); font-weight:550; }}

/* Takeaway list */
.sp-takeaways {{ display:flex; flex-direction:column; gap:10px; }}
.sp-take {{ display:flex; gap:12px; align-items:flex-start; padding:12px 14px; border-radius:12px; background:#111A2B;
  border:1px solid var(--sp-border-soft); }}
.sp-take .sp-icon {{ font-size:20px; margin-top:1px; }}
.sp-take-t {{ font-size:0.9rem; font-weight:620; color:var(--sp-text); }}
.sp-take-d {{ font-size:0.82rem; color:var(--sp-text2); margin-top:2px; line-height:1.45; }}
.sp-legend-row {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; font-size:0.78rem; color:var(--sp-text2); }}

/* Callouts */
.sp-callout {{ display:flex; gap:12px; align-items:flex-start; padding:12px 16px; border-radius:12px; font-size:0.88rem;
  line-height:1.55; color:#CBD5E1; margin: 0 0 12px 0; }}
.sp-callout .sp-icon {{ font-size:19px; margin-top:1px; }}
.sp-callout b {{ color: var(--sp-text); }}
.sp-callout.info {{ background:rgba(59,130,246,0.08); border:1px solid rgba(59,130,246,0.28); }}
.sp-callout.info .sp-icon {{ color:#60A5FA; }}
.sp-callout.ok {{ background:rgba(20,184,166,0.08); border:1px solid rgba(20,184,166,0.30); }}
.sp-callout.ok .sp-icon {{ color:#2DD4BF; }}
.sp-callout.warn {{ background:rgba(245,158,11,0.08); border:1px solid rgba(245,158,11,0.32); }}
.sp-callout.warn .sp-icon {{ color:#FBBF24; }}
.sp-callout.neutral {{ background:#111A2B; border:1px solid var(--sp-border-soft); }}
.sp-callout.neutral .sp-icon {{ color:var(--sp-text2); }}

/* Images from the notebook: framed so white figures sit cleanly on the dark surface */
[data-testid="stImage"] img, [data-testid="stImageContainer"] img {{ border-radius:10px; border:1px solid var(--sp-border-soft); }}
[data-testid="stImageCaption"], [data-testid="caption"] {{ color: var(--sp-text2) !important; font-size:0.8rem; }}

/* Inputs */
[data-baseweb="select"] > div, [data-testid="stTextInput"] input {{ background:#0E1626; }}
[data-testid="stWidgetLabel"] p {{ color: var(--sp-text2); font-size:0.8rem; font-weight:550; }}

/* Report (conclusions) */
.sp-report {{ font-size:0.95rem; line-height:1.7; color:#CBD5E1; }}
.sp-rq-grid {{ display:grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap:14px; }}
@media (max-width: 1100px) {{ .sp-rq-grid {{ grid-template-columns: 1fr; }} }}
.sp-rq {{ background:var(--sp-card); border:1px solid var(--sp-border-soft); border-radius:14px; padding:16px 18px;
  border-left:4px solid var(--sp-text3); }}
.sp-rq.strong {{ border-left-color: var(--sp-teal); }}
.sp-rq.cond {{ border-left-color: var(--sp-amber); }}
.sp-rq.modest {{ border-left-color: var(--sp-blue); }}
.sp-rq-head {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px; }}
.sp-rq-title {{ font-weight:680; color:var(--sp-text); font-size:0.98rem; }}
.sp-rq-k {{ font-size:0.68rem; color:var(--sp-text3); text-transform:uppercase; letter-spacing:0.07em; margin-top:10px; }}
.sp-rq-v {{ font-size:0.86rem; color:#CBD5E1; line-height:1.55; margin-top:3px; }}
.sp-rq-v strong, .sp-rq-v b {{ color: var(--sp-text); }}

@media (max-width: 900px) {{
  .sp-hero {{ padding: 24px 22px; }}
  .sp-hero-title {{ font-size: 1.8rem; }}
  .sp-page-title {{ font-size: 1.6rem; }}
}}
</style>
"""


def inject_css() -> None:
    st.html(_CSS)


# ---- Components ---------------------------------------------------------------------------------
def icon(name: str, color: str | None = None, size: int | None = None) -> str:
    style = ";".join(s for s in (f"color:{color}" if color else "", f"font-size:{size}px" if size else "") if s)
    return f'<span class="sp-icon" style="{style}">{escape(name)}</span>'


def page_head(title: str, subtitle: str, eyebrow: str = "") -> None:
    eb = f'<div class="sp-eyebrow">{escape(eyebrow)}</div>' if eyebrow else ""
    st.html(f'<div class="sp-page-head">{eb}<div class="sp-page-title">{escape(title)}</div>'
            f'<div class="sp-page-sub">{subtitle}</div></div>')


def section(title: str, subtitle: str = "", right_html: str = "") -> None:
    sub = f'<div class="sp-section-sub">{subtitle}</div>' if subtitle else ""
    st.html(f'<div class="sp-section"><div><div class="sp-section-title">{escape(title)}</div>{sub}</div>'
            f'<div>{right_html}</div></div>')


def card(key: str):
    """A bordered card container; use as `with card("name"):`."""
    return st.container(key=f"card-{key}")


def card_title(title: str, subtitle: str = "") -> None:
    sub = f'<div class="sp-card-sub">{subtitle}</div>' if subtitle else '<div style="height:8px"></div>'
    st.html(f'<div class="sp-card-title">{escape(title)}</div>{sub}')


def kpi_cards(items: list[dict]) -> None:
    """items: dicts with label, value, note, icon, color, optional unit and accent."""
    html = []
    for it in items:
        col = it.get("color", BLUE)
        unit = f"<small>{escape(it['unit'])}</small>" if it.get("unit") else ""
        html.append(
            f'<div class="sp-kpi{" accent" if it.get("accent") else ""}" title="{escape(it.get("help", ""))}">'
            f'<div class="sp-kpi-top"><div class="sp-kpi-label">{escape(it["label"])}</div>'
            f'<div class="sp-kpi-icon" style="background:{col}22;border:1px solid {col}55">{icon(it["icon"], col)}</div></div>'
            f'<div class="sp-kpi-value">{escape(str(it["value"]))}{unit}</div>'
            f'<div class="sp-kpi-note">{it.get("note", "")}</div></div>')
    st.html(f'<div class="sp-kpis{" n4" if len(items) == 4 else ""}">{"".join(html)}</div>')


def callout(html: str, kind: str = "info", icon_name: str | None = None) -> None:
    """Coloured note. kind: info (blue), ok (teal), warn (amber), neutral (slate)."""
    ic = icon_name or {"info": "info", "ok": "check_circle", "warn": "warning", "neutral": "notes"}[kind]
    st.html(f'<div class="sp-callout {kind}">{icon(ic)}<div>{html}</div></div>')


def badge(text: str, kind: str, icon_name: str | None = None) -> str:
    ic = icon(icon_name) if icon_name else ""
    return f'<span class="sp-badge {kind}">{ic}{escape(text)}</span>'
