import streamlit as st

import design
from design import AMBER, BLUE, TEAL, VIOLET, card, card_title, kpi_cards
from core import FIG_DIR, NOTEBOOK, PROC_DIR, ROOT, figure_index, page_header, show_table, table, table_catalogue

page_header("Tables & figures", "Every saved output of the v2 notebook, browsable and downloadable. "
            "Files are read from outcomes_v2/ and never modified.", "Report · Outputs")

cat = table_catalogue()
idx = figure_index()
n_png = len(list(FIG_DIR.glob("*.png")))
kpi_cards([
    {"label": "Tables", "value": f"{len(cat)}", "icon": "table_view", "color": BLUE, "accent": True,
     "note": "CSV files in outcomes_v2/tables/"},
    {"label": "Figures", "value": f"{n_png}", "icon": "image", "color": TEAL, "note": "PNG files in outcomes_v2/figures/"},
    {"label": "Analysis areas", "value": f"{idx['Analysis'].str.split(':').str[0].nunique()}", "icon": "category",
     "color": VIOLET, "note": "Grouping used in the figure index"},
    {"label": "Processed datasets", "value": f"{len(list(PROC_DIR.glob('*.csv')))}", "icon": "dataset",
     "color": AMBER, "note": "Feature data used by the explorer"},
])
st.html('<div style="height:14px"></div>')

tab_t, tab_f, tab_src = st.tabs([f":material/table_view: Tables ({len(cat)})", f":material/image: Figures ({len(idx)})",
                                 ":material/source: Sources"])

# ---- Tables -------------------------------------------------------------------------------------
with tab_t:
    c1, c2 = st.columns([1, 2.6], gap="medium")
    with c1:
        with card("cat-tpick"):
            card_title("Find a table", "Search by number or name.")
            q = st.text_input("Search tables", placeholder="e.g. pca, sensitivity, 35", label_visibility="collapsed")
            hits = cat if not q else cat[cat.apply(lambda r: q.lower() in f"{r['No.']} {r['Table']}".lower(), axis=1)]
            st.html('<div class="sp-legend-row" style="margin:2px 0 8px 0">'
                    + design.badge(f"{len(hits)} of {len(cat)} tables", "robust", "filter_list") + "</div>")
            if hits.empty:
                st.caption("No table matches the search.")
                choice = None
            else:
                with st.container(height=min(30 * len(hits) + 20, 520), border=False):
                    choice = st.radio("Table", hits["File"], label_visibility="collapsed",
                                      format_func=lambda f: f"{f[:2]} · {f[3:-4].replace('_', ' ')}")
    with c2:
        with card("cat-tview"):
            if choice:
                stem = choice[:-4]
                df = table(stem)
                card_title(f"Table {choice[:2]} · {choice[3:-4].replace('_', ' ')}",
                           f"<code>outcomes_v2/tables/{choice}</code> · {len(df)} rows × {df.shape[1]} columns")
                show_table(df, stem, height=min(35 * (len(df) + 1) + 3, 560))
            else:
                card_title("No table selected", "Clear the search to see all tables.")
    with st.expander("All tables (index)", icon=":material/list:"):
        st.dataframe(cat, hide_index=True, width="stretch", height=min(35 * (len(cat) + 1) + 3, 520))

# ---- Figures ------------------------------------------------------------------------------------
with tab_f:
    with card("cat-ffilter"):
        f1, f2 = st.columns([1, 2])
        analyses = ["All"] + list(dict.fromkeys(idx["Analysis"].str.split(":").str[0]))
        a = f1.selectbox("Analysis area", analyses)
        fq = f2.text_input("Search figure titles", placeholder="e.g. heatmap, PCA, G3")
        view = idx if a == "All" else idx[idx["Analysis"].str.startswith(a)]
        if fq:
            view = view[view.apply(lambda r: fq.lower() in f"{r['Figure']} {r['Title']} {r['Analysis']}".lower(), axis=1)]
        st.html('<div class="sp-legend-row" style="margin:2px 0 0 0">'
                + design.badge(f"{len(view)} of {len(idx)} figures", "robust", "filter_list") + "</div>")
    if view.empty:
        st.caption("No figure matches the filters.")
    cols = st.columns(2, gap="medium")
    for i, (_, row) in enumerate(view.iterrows()):
        with cols[i % 2]:
            with card(f"cat-fig-{row['Figure']}"):
                path = ROOT / row["File"]
                card_title(f"Figure {row['Figure']} · {row['Title']}", row["Analysis"])
                st.image(str(path), width="stretch")
                st.download_button("Download PNG", path.read_bytes(), path.name, "image/png", key=f"fig_{row['Figure']}",
                                   icon=":material/download:", type="tertiary")

# ---- Sources ------------------------------------------------------------------------------------
with tab_src:
    with card("cat-src"):
        card_title("Where the app reads from", "All paths are relative to the project folder and opened read-only.")
        st.markdown(
            f"* Notebook: `{NOTEBOOK.name}`\n"
            f"* Tables: `outcomes_v2/tables/` ({len(cat)} CSV files)\n"
            f"* Figures: `outcomes_v2/figures/` ({n_png} PNG files)\n"
            "* Processed data: `outcomes_v2/processed/student_mat_features.csv` (used for the interactive explorer)\n\n"
            "To refresh the app after changing the analysis, re-run the notebook; the app reads the new outputs on restart "
            "(or after *Clear cache* in the app menu)."
        )
