import altair as alt
import pandas as pd
import streamlit as st

import design
from design import AMBER, BLUE, MUTED_MARK, TEAL, VIOLET, callout, card, card_title, kpi_cards
from core import fmt_p, interpretation, page_header, show_figure, show_table, table

page_header("Data & quality", "Dataset inspection, validation checks, the investigation of the 38 zero-grade records, "
            "and every wrangling and feature-engineering decision (notebook Sections 2–4).", "Overview · Dataset")

cols = table("01_column_table")
val = table("02_data_validation")
ref = table("03_reference_counts").rename(columns={"Item": "Quantity"})
outl = table("04_outlier_profile")
facts = table("05_g3_zero_facts").rename(columns={"Item": "Fact"})
n_zero = int(facts.loc[facts["Fact"] == "Records with G3 = 0", "Value"].iloc[0])

kpi_cards([
    {"label": "Columns", "value": f"{len(cols)}", "icon": "view_column", "color": BLUE,
     "note": f"{int((cols['Type'] == 'numeric').sum() + (cols['Type'] == 'ordinal').sum())} numeric/ordinal · "
             f"{int(cols['Type'].isin(['binary', 'nominal']).sum())} categorical"},
    {"label": "Missing values", "value": f"{int(cols['Missing'].sum())}", "icon": "check_circle", "color": TEAL,
     "note": "Across all 33 columns"},
    {"label": "Validation checks", "value": f"{int(val['Passed'].sum())}", "unit": f"of {len(val)}", "icon": "verified",
     "color": TEAL, "accent": bool(val["Passed"].all()), "note": "Schema, ranges, checksums and consistency"},
    {"label": "Reference counts matched", "value": f"{int(ref['Match'].sum())}", "unit": f"of {len(ref)}",
     "icon": "fact_check", "color": VIOLET, "note": "Recomputed against the documented values"},
    {"label": "Zero-grade records", "value": f"{n_zero}", "icon": "exposure_zero", "color": AMBER,
     "note": "Kept in Track A, removed in Track B"},
])
st.html('<div style="height:18px"></div>')

tab_dict, tab_valid, tab_zero, tab_wrangle = st.tabs(
    [":material/menu_book: Data dictionary", ":material/verified: Validation", ":material/exposure_zero: The G3 = 0 records",
     ":material/build: Wrangling & features"])

# ---- Data dictionary ----------------------------------------------------------------------------
with tab_dict:
    with card("dict-filters"):
        f1, f2, f3 = st.columns([1, 1, 2])
        t = f1.selectbox("Variable type", ["All"] + sorted(cols["Type"].unique()))
        r = f2.selectbox("Role", ["All"] + sorted(cols["Role"].unique()))
        q = f3.text_input("Search names and descriptions", placeholder="e.g. alcohol, parent, school",
                          help="Matches any text in the row")
        view = cols.copy()
        if t != "All":
            view = view[view["Type"] == t]
        if r != "All":
            view = view[view["Role"] == r]
        if q:
            view = view[view.apply(lambda row: q.lower() in " ".join(map(str, row.values)).lower(), axis=1)]
        st.html(f'<div class="sp-legend-row" style="margin:4px 0 10px 0">'
                + design.badge(f"{len(view)} of {len(cols)} columns", "robust", "filter_list") + "</div>")
        show_table(view, "01_column_table", max(140, min(35 * (len(view) + 1) + 3, 620)),
                   column_config={"Meaning (UCI documentation)": st.column_config.TextColumn(width="large"),
                                  "Missing": st.column_config.NumberColumn(help="Missing values in the raw file")})

# ---- Validation ---------------------------------------------------------------------------------
with tab_valid:
    if val["Passed"].all():
        callout(f"<b>All {len(val)} validation checks passed.</b> The raw file matches its official checksum, the schema "
                "and value ranges agree with the UCI documentation, and the grades are internally consistent.", "ok")
    else:
        callout(f"<b>{int((~val['Passed']).sum())} validation checks failed.</b> See the table below.", "warn")
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        with card("valid"):
            card_title("Validation checks", "Each check as run in notebook Section 2.")
            show_table(val.assign(Status=val["Passed"].map({True: "✓ Passed", False: "✗ Failed"}))[["Status", "Check", "Detail"]],
                       "02_data_validation", 455,
                       column_config={"Status": st.column_config.TextColumn(width="small"),
                                      "Check": st.column_config.TextColumn(width="large")})
    with c2:
        with card("refcounts"):
            card_title("Recomputed reference counts", "Key counts recomputed and compared with documented values.")
            show_table(ref.assign(Match=ref["Match"].map({True: "✓", False: "✗"})), "03_reference_counts")
    with card("outliers"):
        card_title("Outlier profile", "Share of values outside the IQR fences per variable. Nothing was removed or capped.")
        o = outl.copy()
        o["pct"] = o["% flagged"]
        bars = alt.Chart(o).mark_bar(cornerRadiusEnd=4, height=14).encode(
            x=alt.X("pct:Q", title="% of students flagged (IQR rule)"),
            y=alt.Y("Variable:N", sort="-x", title=None, axis=alt.Axis(labelOverlap=False)),
            color=alt.condition(alt.datum.pct > 0, alt.value(BLUE), alt.value(MUTED_MARK)),
            tooltip=["Variable", "N flagged", alt.Tooltip("pct:Q", title="% flagged", format=".1f"),
                     alt.Tooltip("Skew:Q", format=".2f"), "Lower fence", "Upper fence"])
        design.chart(bars.properties(height=22 * len(o) + 30))
        show_table(outl, "04_outlier_profile",
                   column_config={"% flagged": st.column_config.NumberColumn(format="%.1f%%"),
                                  "Skew": st.column_config.NumberColumn(format="%.2f")})

# ---- The G3 = 0 records -------------------------------------------------------------------------
with tab_zero:
    callout(f"<b>{n_zero} students (9.6%) have a final grade of exactly 0.</b> Whether they did not sit the exam, earned a "
            "genuine zero, or are a recording artefact <b>cannot be determined from the data</b>. They stay in the primary "
            "analysis (Track A) and are removed only in the sensitivity analysis (Track B).", "warn", "help")
    c1, c2 = st.columns([2, 3], gap="medium")
    with c1:
        with card("zfacts"):
            card_title("Key facts", "From the notebook's investigation (Section 3.1).")
            show_table(facts, "05_g3_zero_facts", column_config={"Fact": st.column_config.TextColumn(width="large")})
        with card("zport"):
            card_title("Portuguese-course diagnostic", "Matched students only; never merged into the analysis.")
            show_table(table("07_portuguese_diagnostic"), "07_portuguese_diagnostic")
    with c2:
        with card("zprof"):
            card_title("How the zero-grade records differ", "Top 12 variables by effect size. Amber = significant after "
                       "Benjamini–Hochberg adjustment; slate = not significant.")
            prof = table("06_g3_zero_profile").copy()
            prof["p (BH)"] = prof["p (BH-adjusted)"].map(fmt_p)
            prof["effect"] = prof["Effect (rank-biserial / Cramér V)"]
            top = prof.sort_values("|effect|", ascending=False).head(12)
            bar = alt.Chart(top).mark_bar(cornerRadiusEnd=4, height=16).encode(
                x=alt.X("effect:Q", title="Effect size (rank-biserial or Cramér's V)"),
                y=alt.Y("Variable:N", sort=alt.EncodingSortField("|effect|", order="descending"), title=None,
                        axis=alt.Axis(labelOverlap=False)),
                color=alt.condition(alt.datum["p (BH-adjusted)"] < 0.05, alt.value(AMBER), alt.value(MUTED_MARK)),
                tooltip=["Variable", "Kind", "G3=0 median/share", "G3>0 median/share",
                         alt.Tooltip("effect:Q", title="Effect", format=".3f"), "p (BH)"])
            zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x=alt.datum(0))
            design.chart((zero + bar).properties(height=380))
            with st.expander("Full profile table (32 variables)"):
                show_table(prof.drop(columns=["effect"]), "06_g3_zero_profile")
    with st.expander("Figure 1 from the notebook: G3 = 0 records versus others", icon=":material/image:"):
        show_figure(1)

# ---- Wrangling & features -----------------------------------------------------------------------
with tab_wrangle:
    with card("wlog"):
        card_title("Wrangling log", "What was found, how it was detected, and what was done. Raw values were never altered.")
        show_table(table("08_wrangling_log"), "08_wrangling_log",
                   column_config={"Finding": st.column_config.TextColumn(width="large"),
                                  "Action": st.column_config.TextColumn(width="medium")})
    with card("wfeat"):
        feats = table("09_feature_dictionary")
        n_leak = int(feats["Leakage status"].str.contains("Outcome-derived", case=False).sum())
        card_title("Engineered features", f"{len(feats)} derived columns, all created in notebook Section 4. "
                   f"{n_leak} are outcome-derived and are excluded from feature selection and PCA.")
        show_table(feats, "09_feature_dictionary", column_config={"Calculation": st.column_config.TextColumn(width="large")})
    interpretation("fe_int", "Feature checks (notebook)")
