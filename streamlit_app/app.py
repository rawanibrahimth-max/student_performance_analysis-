"""Student Performance Analysis: interactive results app (entry point).

Run from the project folder:
    .venv\\Scripts\\streamlit run streamlit_app/app.py
"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design  # noqa: E402
from core import TRACK_A, TRACK_B, OUT, NOTEBOOK  # noqa: E402

st.set_page_config(page_title="Student Performance Analysis", page_icon=":material/school:", layout="wide",
                   initial_sidebar_state="expanded")
design.inject_css()

missing = [p for p in (OUT / "tables", OUT / "figures", OUT / "processed", NOTEBOOK) if not p.exists()]
if missing:
    st.error("The analysis outputs were not found. Run StudentPerformance_UCI_Analysis_v2.ipynb first. Missing: "
             + ", ".join(str(m) for m in missing))
    st.stop()

# ---- Pages (same nine pages; navigation is drawn by hand in the sidebar below) ------------------
SECTIONS = {
    "Overview": [
        st.Page("views/home.py", title="Home", icon=":material/space_dashboard:", default=True),
        st.Page("views/data_quality.py", title="Data & quality", icon=":material/verified:"),
    ],
    "Analysis": [
        st.Page("views/eda.py", title="Explore the data", icon=":material/insights:"),
        st.Page("views/feature_selection.py", title="Feature selection", icon=":material/tune:"),
        st.Page("views/probability.py", title="Probability", icon=":material/percent:"),
        st.Page("views/hypothesis_tests.py", title="Hypothesis tests", icon=":material/science:"),
        st.Page("views/pca.py", title="PCA", icon=":material/bubble_chart:"),
    ],
    "Report": [
        st.Page("views/conclusions.py", title="Conclusions", icon=":material/article:"),
        st.Page("views/catalogue.py", title="Tables & figures", icon=":material/inventory_2:"),
    ],
}
nav = st.navigation(SECTIONS, position="hidden")

TRACK_LABELS = {TRACK_A: "Track A · Primary (n = 395)", TRACK_B: "Track B · Sensitivity (n = 357)"}

with st.sidebar:
    st.html(
        '<div class="sp-brand"><div class="sp-brand-mark">' + design.icon("school") + "</div>"
        '<div><div class="sp-brand-name">Student Performance</div>'
        '<div class="sp-brand-sub">Analytics · UCI Mathematics course</div></div></div>'
    )
    for label, pages in SECTIONS.items():
        st.html(f'<div class="sp-nav-label">{label}</div>')
        for page in pages:
            st.page_link(page, label=page.title, icon=page.icon)

    st.html('<div class="sp-nav-label" style="margin-top:22px">Data view</div>')
    with st.container(key="track-switch"):
        st.radio("Data view", [TRACK_A, TRACK_B], format_func=TRACK_LABELS.get, key="track",
                 label_visibility="collapsed",
                 help="Track A (all 395 students) is the primary analysis. Track B drops the 38 students with "
                      "G3 = 0 and is a sensitivity check only.")
    if st.session_state.get("track", TRACK_A) == TRACK_B:
        st.html('<div class="sp-side-warn"><b>Sensitivity view.</b> The 38 students with G3 = 0 are excluded. '
                'Use this to check robustness; conclusions come from Track A.</div>')
    else:
        st.html('<div class="sp-side-ok"><b>Primary view.</b> All students as recorded. '
                'Every conclusion in this app comes from this view.</div>')
    st.html('<div class="sp-side-note">Observational data · associations only, no causal claims. '
            'All results are read from the v2 notebook outputs.</div>')

nav.run()
