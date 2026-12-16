"""Shared, read-only access to the v2 analysis results for the Streamlit app.

The app never recomputes the analysis: every statistic shown comes from the files written by
StudentPerformance_UCI_Analysis_v2.ipynb (outcomes_v2/) or from the notebook's own interpretation
cells. The only calculations done here are descriptive group summaries of the processed dataset
for the interactive explorer (counts, means, pass rates), which are clearly labelled as such.
Nothing in this module writes to disk.
"""
from __future__ import annotations

import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

# ---- Locations (read-only) ----------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outcomes_v2"
TAB_DIR, FIG_DIR, PROC_DIR = OUT / "tables", OUT / "figures", OUT / "processed"
NOTEBOOK = ROOT / "StudentPerformance_UCI_Analysis_v2.ipynb"

# ---- Constants mirrored from the notebook (labels only, no analysis settings are changed) ------
TRACK_A = "Track A (primary, as recorded)"
TRACK_B = "Track B (sensitivity, G3 > 0)"
TRACK_SHORT = {TRACK_A: "Track A (primary)", TRACK_B: "Track B (sensitivity)"}
PASS_MARK = 10

# Palette comes from the design system (dark theme). ORANGE is the Track B amber; AQUA is the secondary teal.
import design  # noqa: E402
from design import BLUE, TEAL as AQUA, AMBER as ORANGE, MUTED_MARK as GREY, SEQ as SEQ_BLUE, DIV_RANGE  # noqa: E402

TRACK_COLORS = alt.Scale(domain=[TRACK_SHORT[TRACK_A], TRACK_SHORT[TRACK_B]], range=[design.TRACK_A_COLOR, design.TRACK_B_COLOR])
DIVERGING = alt.Scale(range=DIV_RANGE, domainMid=0)    # rose <-> dark neutral <-> blue

ORDERS = {
    "study_category": ["<2 h", "2–5 h", "5–10 h", ">10 h"],
    "absence_category": ["None (0)", "Low (1–5)", "High (≥6)"],
    "failure_group": ["0", "1", "2+"],
    "trend_group": ["Declined", "Stable", "Improved"],
}


# ---- Loaders ------------------------------------------------------------------------------------
def _table_path(stem: str) -> Path:
    """Accept a full stem ('35_all_hypothesis_tests') or just its number ('35')."""
    exact = TAB_DIR / f"{stem}.csv"
    if exact.exists():
        return exact
    hits = sorted(TAB_DIR.glob(f"{stem}_*.csv"))
    if len(hits) != 1:
        raise FileNotFoundError(f"Table '{stem}' not found uniquely in {TAB_DIR}")
    return hits[0]


@st.cache_data(show_spinner=False)
def table(stem: str) -> pd.DataFrame:
    """Load a saved results table; unnamed index columns get readable names."""
    df = pd.read_csv(_table_path(stem))
    unnamed = [c for c in df.columns if str(c).startswith("Unnamed")]
    return df.rename(columns={c: ("Item" if i == 0 else f"Item {i + 1}") for i, c in enumerate(unnamed)})


@st.cache_data(show_spinner=False)
def table_catalogue() -> pd.DataFrame:
    rows = [{"No.": p.stem[:2], "Table": p.stem[3:].replace("_", " "), "File": p.name, "Rows": len(pd.read_csv(p))}
            for p in sorted(TAB_DIR.glob("*.csv"))]
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def students() -> pd.DataFrame:
    """Processed feature dataset written by the notebook (Section 4)."""
    df = pd.read_csv(PROC_DIR / "student_mat_features.csv", dtype={"failure_group": str})
    for col, order in ORDERS.items():
        if col in df:
            df[col] = pd.Categorical(df[col].astype(str), categories=order, ordered=True)
    return df


@st.cache_data(show_spinner=False)
def notebook_markdown() -> dict[str, str]:
    """Markdown cells of the v2 notebook keyed by their 'tag' metadata (interpretations, headers)."""
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    out = {"intro": "".join(nb["cells"][0]["source"])}   # first cell: title, objective and research questions
    for cell in nb["cells"]:
        tag = cell.get("metadata", {}).get("tag")
        if cell["cell_type"] == "markdown" and tag:
            out[tag] = "".join(cell["source"])
    return out


@st.cache_data(show_spinner=False)
def figure_index() -> pd.DataFrame:
    return table("99_figure_index")


def track_data(df: pd.DataFrame, track: str) -> pd.DataFrame:
    return df if track == TRACK_A else df[df["G3"] > 0]


# ---- UI helpers ---------------------------------------------------------------------------------
def current_track() -> str:
    return st.session_state.get("track", TRACK_A)


def track_badge(track: str | None = None) -> None:
    track = track or current_track()
    if track == TRACK_A:
        st.html('<div class="sp-legend-row" style="margin:-0.6rem 0 0.9rem 0">'
                + design.badge("Track A · primary", "robust", "check_circle")
                + "<span>All 395 students as recorded. All conclusions come from this view.</span></div>")
    else:
        st.html('<div class="sp-side-warn" style="margin:-0.4rem 0 1rem 0;font-size:0.84rem">'
                + design.icon("science", "#F59E0B", 16)
                + " <b>Track B · sensitivity only.</b> The 38 students with G3 = 0 are excluded. This subgroup is "
                  "selected on the outcome; use it to judge robustness, not as the main result.</div>")


def interpretation(tag: str, label: str = "Notebook interpretation", expanded: bool = False) -> None:
    text = notebook_markdown().get(tag)
    if text:
        with st.expander(label, expanded=expanded, icon=":material/menu_book:"):
            st.markdown(text.replace("$", r"\$"))


def show_figure(number: int, caption_prefix: str = "") -> None:
    idx = figure_index()
    row = idx[idx["Figure"] == number].iloc[0]
    path = ROOT / row["File"]
    st.image(str(path), caption=f"{caption_prefix}Figure {number}: {row['Title']} (from the notebook)", width="stretch")


def table_height(n_rows: int, max_height: int = 460) -> int:
    """Fit the table to its rows (35 px each plus header) so short tables never scroll internally."""
    return min(35 * (n_rows + 1) + 3, max_height)


def show_table(df: pd.DataFrame, file_stem: str, height: int | None = None, column_config: dict | None = None,
               download: bool = True) -> None:
    st.dataframe(df, hide_index=True, width="stretch", column_config=column_config,
                 height=height or table_height(len(df)))
    if download:
        st.download_button("Download CSV", df.to_csv(index=False).encode("utf-8"), f"{file_stem}.csv", "text/csv",
                           key=f"dl_{file_stem}_{id(df)}", icon=":material/download:", type="tertiary")


def fmt_p(p: float) -> str:
    if pd.isna(p):
        return "–"
    return "< 0.0001" if p < 1e-4 else f"{p:.4f}"


def pct(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}%"


def page_header(title: str, subtitle: str, eyebrow: str = "") -> None:
    design.page_head(title, subtitle, eyebrow)


def chart(c: alt.Chart) -> None:
    design.chart(c)
