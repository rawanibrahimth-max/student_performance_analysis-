import altair as alt
import pandas as pd
import streamlit as st

import design
from design import (AMBER, BG, BLUE, CARD, DIV_RANGE, MUTED_MARK, ROSE, TEAL, TEXT, TEXT_2, VIOLET, callout, card,
                    card_title, kpi_cards)
from core import chart, figure_index, fmt_p, interpretation, page_header, show_figure, show_table, table

page_header("Principal component analysis", "Can the 11 learning-behaviour variables be summarised by fewer dimensions? "
            "Correlation-matrix PCA with parallel analysis and bootstrap stability (notebook Section 9, variant V1).",
            "Analysis · Dimension reduction")
callout("<b>Fitted on all 395 students (Track A).</b> Track B appears only in the supplementary correlations, so the "
        "sidebar data view does not change this page.", "info", "info")

ret = table("38_pca_retention_V1").rename(columns={"Item": "PC"})
load = table("39_pca_loadings_V1").rename(columns={"Item": "Variable"})
n_keep = int(ret["Passes parallel analysis"].sum())
adeq = table("37_pca_adequacy")
v1 = adeq.iloc[0]

kpi_cards([
    {"label": "Components retained", "value": f"{n_keep}", "unit": f"of {len(ret)}", "icon": "stacked_bar_chart",
     "color": BLUE, "accent": True, "note": "Parallel analysis (95th percentile)"},
    {"label": "Variance explained", "value": f"{ret['Cumulative %'].iloc[n_keep - 1]:.1f}%", "icon": "pie_chart",
     "color": TEAL, "note": f"By the first {n_keep} components"},
    {"label": "KMO (V1)", "value": f"{v1['KMO overall']:.2f}", "icon": "straighten", "color": VIOLET,
     "note": "Sampling adequacy; ≥ 0.6 is 'mediocre'", "help": "Kaiser–Meyer–Olkin measure of sampling adequacy"},
    {"label": "Bartlett's test p", "value": fmt_p(v1["p"]), "icon": "functions", "color": AMBER,
     "note": "Correlations differ from an identity matrix"},
])
st.html('<div style="height:14px"></div>')
interpretation("pca_head", "Objective and design (notebook)")

tab_ret, tab_load, tab_stab, tab_var, tab_supp, tab_figs = st.tabs(
    [":material/stacked_line_chart: Retention", ":material/grid_on: Loadings", ":material/verified: Bootstrap stability",
     ":material/alt_route: Coding variants", ":material/link: Relation to grades", ":material/image: Notebook figures"])

# ---- Retention ----------------------------------------------------------------------------------
with tab_ret:
    with card("pca-scree"):
        card_title("Scree plot with parallel-analysis threshold",
                   "A component is retained when its observed eigenvalue lies above the dashed parallel-analysis line.")
        long = pd.concat([ret[["PC", "Eigenvalue"]].assign(Series="Observed eigenvalue", value=ret["Eigenvalue"]),
                          ret[["PC", "Eigenvalue"]].assign(Series="Parallel analysis (95th pct)",
                                                           value=ret["Parallel-analysis 95th pct"])])
        order = list(ret["PC"])
        lines = alt.Chart(long).mark_line(point=alt.OverlayMarkDef(size=70, filled=True, stroke=CARD, strokeWidth=1.5),
                                          strokeWidth=2).encode(
            x=alt.X("PC:N", sort=order, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("value:Q", title="Eigenvalue"),
            color=alt.Color("Series:N", scale=alt.Scale(range=[BLUE, TEAL]), legend=alt.Legend(orient="top", title=None)),
            strokeDash=alt.StrokeDash("Series:N", legend=None, scale=alt.Scale(range=[[1, 0], [5, 4]])),
            tooltip=["PC", "Series", alt.Tooltip("value:Q", format=".3f")])
        chart(lines.properties(height=320))
        card_title("Retention table", "Eigenvalues, variance explained and the parallel-analysis decision.")
        show_table(ret.round(3), "38_pca_retention_V1",
                   column_config={"Passes parallel analysis": st.column_config.CheckboxColumn()})
    with card("pca-adeq"):
        card_title("Sampling adequacy", "KMO and Bartlett's test for each coding variant.")
        show_table(adeq.round(4), "37_pca_adequacy")
    interpretation("pca_adequacy_int")
    interpretation("pca_fit_int", "Eigenvalues (notebook)")

# ---- Loadings -----------------------------------------------------------------------------------
with tab_load:
    pcs = [c for c in load.columns if c.startswith("PC")]
    with card("pca-load-pick"):
        pick = st.multiselect("Components", pcs, default=pcs[:n_keep])
    if pick:
        long = load.melt(id_vars="Variable", value_vars=pick, var_name="PC", value_name="Loading")
        long["|Loading|"] = long["Loading"].abs()
        c1, c2 = st.columns([2, 3], gap="medium")
        with c1:
            with card("pca-heat"):
                card_title("Loadings heatmap", "Correlation of each variable with each component.")
                base = alt.Chart(long).encode(x=alt.X("PC:N", title=None, axis=alt.Axis(labelAngle=0, orient="top")),
                                              y=alt.Y("Variable:N", sort=list(load["Variable"]), title=None))
                heat = base.mark_rect(stroke=CARD, strokeWidth=2, cornerRadius=3).encode(
                    color=alt.Color("Loading:Q", scale=alt.Scale(range=DIV_RANGE, domain=[-1, 1], domainMid=0),
                                    legend=alt.Legend(orient="bottom", title="Loading", gradientLength=180)),
                    tooltip=["Variable", "PC", alt.Tooltip("Loading:Q", format=".3f")])
                txt = base.mark_text(fontSize=12).encode(
                    text=alt.Text("Loading:Q", format=".2f"),
                    color=alt.condition("abs(datum.Loading) > 0.7", alt.value(BG), alt.value(TEXT)))
                chart((heat + txt).properties(height=380))
        with c2:
            with card("pca-bars"):
                pc = st.radio("Bar chart for", pick, horizontal=True)
                card_title(f"{pc} loadings", "Blue: positive loading; rose: negative loading.")
                one = load[["Variable", pc]].rename(columns={pc: "Loading"})
                bars = alt.Chart(one).mark_bar(cornerRadiusEnd=4, height=16).encode(
                    x=alt.X("Loading:Q", scale=alt.Scale(domain=[-1, 1])),
                    y=alt.Y("Variable:N", sort=alt.EncodingSortField("Loading", order="descending"), title=None,
                            axis=alt.Axis(labelOverlap=False)),
                    color=alt.condition(alt.datum.Loading > 0, alt.value(BLUE), alt.value(ROSE)),
                    tooltip=["Variable", alt.Tooltip("Loading:Q", format=".3f")])
                zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x=alt.datum(0))
                chart((zero + bars).properties(height=330))
    with card("pca-load-table"):
        card_title("Loadings table", "All components (notebook table 39).")
        show_table(load.round(3), "39_pca_loadings_V1")
    with st.expander("Contributions (%) per component (table 40)", icon=":material/table_view:"):
        show_table(table("40_pca_contributions_V1").rename(columns={"Item": "Variable"}).round(2), "40_pca_contributions_V1")
    interpretation("pca_loadings_int", expanded=True)

# ---- Bootstrap stability ------------------------------------------------------------------------
with tab_stab:
    stab = table("42_pca_stability").rename(columns={"Item": "PC"})
    stab["share85"] = stab["Share of resamples ≥ 0.85"]      # "." in a field name breaks Vega-Lite lookups
    c1, c2 = st.columns([2, 3], gap="medium")
    with c1:
        with card("pca-tucker"):
            card_title("Tucker congruence after component matching", "1,000 bootstrap resamples. Bar: median; light "
                       "tick: 5th percentile; dashed line: 0.85 ('fair similarity').")
            sbar = alt.Chart(stab).mark_bar(cornerRadiusEnd=4, height=22, color=BLUE).encode(
                x=alt.X("Median Tucker congruence:Q", scale=alt.Scale(domain=[0, 1])),
                y=alt.Y("PC:N", title=None),
                tooltip=["PC", alt.Tooltip("Median Tucker congruence:Q", format=".3f"),
                         alt.Tooltip("5th percentile:Q", format=".3f"),
                         alt.Tooltip("share85:Q", title="Share of resamples ≥ 0.85", format=".0%")])
            tick = alt.Chart(stab).mark_tick(color=TEXT, thickness=2, size=26).encode(
                x=alt.X("5th percentile:Q", title="Median Tucker congruence"), y="PC:N")
            thr = alt.Chart(pd.DataFrame({"x": [0.85]})).mark_rule(strokeDash=[4, 3], color=AMBER).encode(
                x=alt.datum(0.85))
            chart((sbar + tick + thr).properties(height=200))
            show_table(stab.drop(columns=["share85"]).round(3), "42_pca_stability")
    with c2:
        with card("pca-boot"):
            boot = table("41_pca_bootstrap_loadings").rename(columns={"Item": "PC", "Item 2": "Variable"})
            pc = st.radio("Component", list(boot["PC"].unique()), horizontal=True, key="boot_pc")
            card_title(f"{pc}: bootstrap loadings", "Loading with 95% bootstrap CI. Blue: CI excludes 0; slate: "
                       "CI includes 0.")
            b = boot[boot["PC"] == pc].assign(CI=lambda x: x["CI excludes 0"].map({True: "Excludes 0",
                                                                                   False: "Includes 0"}))
            ci_scale = alt.Scale(domain=["Excludes 0", "Includes 0"], range=[BLUE, "#475569"])
            base = alt.Chart(b).encode(y=alt.Y("Variable:N", sort=alt.EncodingSortField("loading", order="descending"),
                                               title=None, axis=alt.Axis(labelOverlap=False)))
            err = base.mark_rule(strokeWidth=2.5).encode(
                x=alt.X("CI low:Q", title="Loading with 95% bootstrap CI"), x2="CI high:Q",
                color=alt.Color("CI:N", scale=ci_scale, legend=alt.Legend(orient="top", title="95% CI")))
            pt = base.mark_circle(size=90, opacity=1, stroke=CARD, strokeWidth=1.5).encode(
                x="loading:Q", color=alt.Color("CI:N", scale=ci_scale),
                tooltip=["Variable", alt.Tooltip("loading:Q", format=".3f"), alt.Tooltip("CI low:Q", format=".3f"),
                         alt.Tooltip("CI high:Q", format=".3f")])
            zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x=alt.datum(0))
            chart((zero + err + pt).properties(height=340))
    interpretation("pca_boot_head", "How bootstrap matching works (notebook)")
    interpretation("pca_boot_int", expanded=True)

# ---- Coding variants ----------------------------------------------------------------------------
with tab_var:
    with card("pca-var"):
        card_title("Do other codings give the same components?", "Tucker congruence of each variant's components with "
                   "the main variant V1 (1 = identical).")
        var = table("43_pca_variants")
        long = var.melt(id_vars="Variant", value_vars=["Tucker PC1 vs V1", "Tucker PC2 vs V1", "Tucker PC3 vs V1"],
                        var_name="Comparison", value_name="Tucker")
        dots = alt.Chart(long).mark_circle(size=130, opacity=1, stroke=CARD, strokeWidth=1.5).encode(
            x=alt.X("Tucker:Q", scale=alt.Scale(domain=[0, 1.02]), title="Tucker congruence with V1"),
            y=alt.Y("Variant:N", title=None, sort=list(var["Variant"]), axis=alt.Axis(labelLimit=320)),
            color=alt.Color("Comparison:N", scale=alt.Scale(range=[BLUE, TEAL, VIOLET]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=["Variant", "Comparison", alt.Tooltip("Tucker:Q", format=".3f")])
        chart(dots.properties(height=220))
        show_table(var.round(3), "43_pca_variants")

# ---- Relation to grades -------------------------------------------------------------------------
with tab_supp:
    with card("pca-supp"):
        card_title("Component scores versus grades and outcomes", "Supplementary variables were not used to build the "
                   "components. Blue: significant after Holm correction; slate: not significant.")
        sup = table("44_pca_supplementary").copy()
        sup["Holm p"] = sup["p (Holm)"].map(fmt_p)
        sup["Significant (Holm)"] = sup["p (Holm)"] < 0.05
        bars = alt.Chart(sup).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("Spearman ρ:Q", scale=alt.Scale(domain=[-0.5, 0.5])),
            y=alt.Y("Supplementary variable:N", title=None, axis=alt.Axis(labelLimit=300)),
            row=alt.Row("PC:N", title=None, header=alt.Header(labelAngle=0, labelAlign="left", labelFontWeight="bold",
                                                              labelColor=TEXT_2)),
            color=alt.condition(alt.datum["Significant (Holm)"], alt.value(BLUE), alt.value(MUTED_MARK)),
            tooltip=["PC", "Supplementary variable", "n", alt.Tooltip("Spearman ρ:Q", format=".3f"), "Holm p"],
        ).properties(height=120)
        chart(bars)
        show_table(sup.drop(columns=["Significant (Holm)"]).round(4), "44_pca_supplementary")
    interpretation("pca_supp_int", expanded=True)

# ---- Notebook figures ---------------------------------------------------------------------------
with tab_figs:
    FIGS = {22: None, 23: "pca_scree_int", 24: "pca_scores_int", 25: "pca_loadplot_int", 26: "pca_biplot_int",
            27: "pca_stabplot_int", 28: None}
    idx = figure_index().set_index("Figure")
    with card("pca-figpick"):
        n = st.selectbox("Figure", list(FIGS), format_func=lambda i: f"Figure {i}: {idx.loc[i, 'Title']}", index=4)
    if FIGS[n]:
        c1, c2 = st.columns([3, 2], gap="medium")
        with c1:
            with card("pca-fig"):
                show_figure(n)
        with c2:
            interpretation(FIGS[n], expanded=True)
    else:
        with card("pca-fig"):
            show_figure(n)
