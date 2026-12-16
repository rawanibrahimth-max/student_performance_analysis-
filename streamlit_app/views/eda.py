import altair as alt
import pandas as pd
import streamlit as st

import design
from design import AMBER, BLUE, CARD, DIV_RANGE, SEQ, TEXT_2, callout, card, card_title
from core import (TRACK_A, TRACK_B, TRACK_SHORT, TRACK_COLORS, PASS_MARK, current_track, figure_index, interpretation,
                  page_header, show_figure, show_table, students, table, track_badge, track_data)

page_header("Explore the data", "An interactive workspace for descriptive summaries of the processed dataset, plus the "
            "notebook's EDA results (Section 5). Summaries here are counts, means and pass rates; inferential results are "
            "on the Hypothesis tests page.", "Analysis · Exploratory data analysis")
track = current_track()
track_badge(track)
TC = BLUE if track == TRACK_A else AMBER          # series colour follows the selected track

df_all = students()
FACTORS = {
    "Weekly study time": "study_category", "Previous failures": "failure_group", "Absence category": "absence_category",
    "Mother's education (Medu)": "Medu", "Father's education (Fedu)": "Fedu", "Mother's job": "Mjob",
    "Father's job": "Fjob", "School support": "schoolsup", "Family support": "famsup", "Paid classes": "paid",
    "Internet at home": "internet", "Wants higher education": "higher", "Going out (goout)": "goout",
    "Workday alcohol (Dalc)": "Dalc", "Weekend alcohol (Walc)": "Walc", "Free time": "freetime",
    "Family relations": "famrel", "Health": "health", "Travel time": "traveltime", "Romantic relationship": "romantic",
    "Extra-curricular activities": "activities", "Attended nursery": "nursery", "Age": "age", "Sex": "sex",
    "School": "school", "Address (urban/rural)": "address", "Family size": "famsize", "Parents' cohabitation": "Pstatus",
    "Reason for school choice": "reason", "Guardian": "guardian",
}
MIN_CELL = 10  # same small-cell threshold as the notebook

# ---- Workspace filters --------------------------------------------------------------------------
with card("eda-filters"):
    f1, f2, f3, f4 = st.columns([2, 2, 1, 1], vertical_alignment="bottom")
    schools = f1.multiselect("School", sorted(df_all["school"].unique()), default=sorted(df_all["school"].unique()),
                             help="GP = Gabriel Pereira, MS = Mousinho da Silveira")
    sexes = f2.multiselect("Sex", sorted(df_all["sex"].unique()), default=sorted(df_all["sex"].unique()))
    mask = df_all["school"].isin(schools) & df_all["sex"].isin(sexes)
    df = track_data(df_all[mask], track)
    f3.metric("Students in view", f"{len(df)}", help="After the track and filter choices")
    f4.metric("Pass rate in view", f"{100 * (df['G3'] >= PASS_MARK).mean():.1f}%" if len(df) else "–")
if len(df) == 0:
    callout("No students match these filters. Select at least one school and one sex.", "warn")
    st.stop()


def level_order(col: str, data: pd.DataFrame) -> list:
    s = data[col]
    if isinstance(s.dtype, pd.CategoricalDtype):
        return [str(c) for c in s.cat.categories if c in set(s)]
    return [str(v) for v in sorted(s.dropna().unique())]


def summarise(data: pd.DataFrame, col: str) -> pd.DataFrame:
    g = data.assign(level=data[col].astype(str)).groupby("level", observed=True)["G3"]
    out = pd.DataFrame({"n": g.size(), "Mean G3": g.mean(), "Median G3": g.median(),
                        "Pass rate %": g.apply(lambda s: 100 * (s >= PASS_MARK).mean())}).reset_index()
    out["Small group"] = out["n"] < MIN_CELL
    return out.rename(columns={"level": "Level"})


tab_factor, tab_heat, tab_trend, tab_corr, tab_figs = st.tabs(
    [":material/bar_chart: Grade by factor", ":material/grid_view: Two-factor view", ":material/timeline: Grades over time",
     ":material/blur_on: Correlations", ":material/photo_library: Notebook EDA figures"])

# ---- 1. Grade by one factor ---------------------------------------------------------------------
with tab_factor:
    label = st.selectbox("Factor", list(FACTORS), index=0, help="Any of the 30 non-grade variables or their categories")
    col = FACTORS[label]
    order = level_order(col, df)
    data = df.assign(level=df[col].astype(str))
    summ = summarise(df, col)

    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with card("eda-box"):
            card_title(f"Distribution of G3 by {label.lower()}", "Box: middle 50% of students · line: median · "
                       "dashed: pass mark (10)")
            box = alt.Chart(data).mark_boxplot(size=30, color=TC, median={"color": "#F8FAFC", "strokeWidth": 2},
                                               outliers={"size": 20, "color": TEXT_2}, rule={"color": TEXT_2},
                                               ticks=False).encode(
                x=alt.X("level:N", sort=order, title=label, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("G3:Q", title="Final grade G3", scale=alt.Scale(domain=[0, 20])))
            pass_line = alt.Chart(pd.DataFrame({"y": [PASS_MARK]})).mark_rule(strokeDash=[5, 4], color=TEXT_2).encode(
                y=alt.datum(PASS_MARK))
            design.chart((box + pass_line).properties(height=320))
    with c2:
        with card("eda-rate"):
            card_title("Pass rate by level", f"Share with G3 ≥ 10 · faded bars have fewer than {MIN_CELL} students")
            rate = alt.Chart(summ).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, color=TC,
                                            width={"band": 0.62}).encode(
                x=alt.X("Level:N", sort=order, title=label, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Pass rate %:Q", scale=alt.Scale(domain=[0, 100])),
                opacity=alt.condition(alt.datum["Small group"], alt.value(0.35), alt.value(1.0)),
                tooltip=["Level", "n", alt.Tooltip("Mean G3:Q", format=".2f"), alt.Tooltip("Pass rate %:Q", format=".1f")])
            labels = rate.mark_text(dy=-9, color="#E2E8F0", fontSize=11.5, fontWeight=600).encode(
                text=alt.Text("Pass rate %:Q", format=".0f"))
            design.chart((rate + labels).properties(height=320))

    with card("eda-compare"):
        compare = st.toggle("Compare Track A and Track B means", value=False,
                            help="Shows how much each level's mean depends on the 38 G3 = 0 records")
        if compare:
            both = pd.concat([summarise(track_data(df_all[mask], t), col).assign(Track=TRACK_SHORT[t])
                              for t in (TRACK_A, TRACK_B)])
            comp = alt.Chart(both).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("Level:N", sort=order, title=label, axis=alt.Axis(labelAngle=0)), xOffset="Track:N",
                y=alt.Y("Mean G3:Q", scale=alt.Scale(domain=[0, 20])),
                color=alt.Color("Track:N", scale=TRACK_COLORS, legend=alt.Legend(orient="top", title=None)),
                tooltip=["Track", "Level", "n", alt.Tooltip("Mean G3:Q", format=".2f")])
            design.chart(comp.properties(height=280))
        st.html('<div style="height:6px"></div>')
        show_table(summ.round(2), f"g3_by_{col}",
                   column_config={"Pass rate %": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100),
                                  "Small group": st.column_config.CheckboxColumn(help=f"n < {MIN_CELL}")})

# ---- 2. Two-factor heatmap ----------------------------------------------------------------------
with tab_heat:
    with card("eda-heat"):
        h1, h2, h3 = st.columns([2, 2, 2], vertical_alignment="bottom")
        rlab = h1.selectbox("Rows", list(FACTORS), index=0, key="heat_rows")
        clab = h2.selectbox("Columns", list(FACTORS), index=2, key="heat_cols")
        metric = h3.segmented_control("Cell value", ["Mean G3", "Pass rate %"], default="Mean G3", key="heat_metric")
        metric = metric or "Mean G3"
        rc, cc = FACTORS[rlab], FACTORS[clab]
        if rc == cc:
            callout("Choose two different factors.", "info")
        else:
            d = df.assign(r=df[rc].astype(str), c=df[cc].astype(str))
            g = d.groupby(["r", "c"], observed=True)["G3"]
            cells = pd.DataFrame({"n": g.size(), "Mean G3": g.mean(),
                                  "Pass rate %": g.apply(lambda s: 100 * (s >= PASS_MARK).mean())}).reset_index()
            cells["shown"] = cells[metric].where(cells["n"] >= MIN_CELL)
            cells["label"] = cells.apply(lambda x: f"{x[metric]:.1f}" if x["n"] >= MIN_CELL else f"n={x['n']}", axis=1)
            mid = cells["shown"].quantile(0.6)
            base = alt.Chart(cells).encode(
                x=alt.X("c:N", sort=level_order(cc, df), title=clab, axis=alt.Axis(labelAngle=0, orient="top", grid=False)),
                y=alt.Y("r:N", sort=level_order(rc, df), title=rlab, axis=alt.Axis(grid=False)))
            heat = base.mark_rect(stroke=CARD, strokeWidth=3, cornerRadius=6).encode(
                color=alt.Color("shown:Q", title=metric, scale=alt.Scale(range=SEQ),
                                legend=alt.Legend(orient="right", gradientLength=180)),
                tooltip=[alt.Tooltip("r:N", title=rlab), alt.Tooltip("c:N", title=clab), "n",
                         alt.Tooltip("Mean G3:Q", format=".2f"), alt.Tooltip("Pass rate %:Q", format=".1f")])
            text = base.mark_text(fontSize=12.5, fontWeight=600).encode(
                text="label:N",
                color=alt.condition(alt.datum.shown > mid, alt.value("#0B1120"), alt.value("#E2E8F0")))
            design.chart((heat + text).properties(height=70 + 52 * cells["r"].nunique()))
            st.caption(f"Cells with fewer than {MIN_CELL} students are left blank and show their n instead.")

# ---- 3. Grades over time ------------------------------------------------------------------------
with tab_trend:
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        with card("eda-period"):
            card_title("Mean grade by period", "With 95% confidence intervals, both tracks (notebook table 17)")
            pm = table("17_period_means").assign(Track=lambda t: t["Track"].map(TRACK_SHORT))
            line = alt.Chart(pm).mark_line(point=alt.OverlayMarkDef(size=80, filled=True), strokeWidth=2.5).encode(
                x=alt.X("Period:N", sort=["G1", "G2", "G3"], axis=alt.Axis(labelAngle=0)),
                y=alt.Y("mean:Q", title="Mean grade", scale=alt.Scale(zero=False)),
                color=alt.Color("Track:N", scale=TRACK_COLORS, legend=alt.Legend(orient="top", title=None)),
                tooltip=["Track", "Period", "n", alt.Tooltip("mean:Q", format=".2f"), alt.Tooltip("ci_lo:Q", format=".2f"),
                         alt.Tooltip("ci_hi:Q", format=".2f")])
            band = alt.Chart(pm).mark_errorbar(thickness=2, ticks=True).encode(
                x=alt.X("Period:N", sort=["G1", "G2", "G3"]), y=alt.Y("ci_lo:Q", title="Mean grade"), y2="ci_hi:Q",
                color=alt.Color("Track:N", scale=TRACK_COLORS, legend=None))
            design.chart((band + line).properties(height=300))
    with c2:
        with card("eda-change"):
            card_title("Direction of change G2 → G3", f"Current view, n = {len(df)}")
            tg = df["trend_group"].value_counts().reindex(["Declined", "Stable", "Improved"]).fillna(0).reset_index()
            tg.columns = ["Change", "Students"]
            tg["Share %"] = 100 * tg["Students"] / tg["Students"].sum()
            bars = alt.Chart(tg).mark_bar(cornerRadiusEnd=5, height=26).encode(
                y=alt.Y("Change:N", sort=["Declined", "Stable", "Improved"], title=None, axis=alt.Axis(grid=False)),
                x=alt.X("Students:Q"),
                color=alt.Color("Change:N", scale=alt.Scale(domain=["Declined", "Stable", "Improved"],
                                                            range=["#F87171", "#475569", "#14B8A6"]), legend=None),
                tooltip=["Change", "Students", alt.Tooltip("Share %:Q", format=".1f")])
            txt = bars.mark_text(align="left", dx=6, color="#E2E8F0", fontWeight=600).encode(
                text=alt.Text("Share %:Q", format=".1f"), color=alt.value("#E2E8F0"))
            design.chart((bars + txt).properties(height=190))
            st.caption("Labels: % of students in view. Track B removes every student whose grade fell to 0, so it "
                       "understates declines.")
    with card("eda-pcorr"):
        card_title("Correlations between periods", "Pearson r with 95% CI and Spearman ρ (notebook table 19)")
        show_table(table("19_period_correlations"), "19_period_correlations")
    interpretation("eda_trend_int")

# ---- 4. Correlations ----------------------------------------------------------------------------
with tab_corr:
    sp = table("13_spearman_pairs").rename(columns={"Item": "Var 1", "Item 2": "Var 2"})
    rcol = "rho Track A" if track == TRACK_A else "rho Track B (sensitivity)"
    vars_ = list(dict.fromkeys(sp["Var 1"]))
    sp["ρ"] = sp[rcol]
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        with card("eda-corr"):
            card_title("Spearman correlation matrix", f"{TRACK_SHORT[track]} · notebook table 13 · hover a cell for ρ")
            heat = alt.Chart(sp).mark_rect(stroke=CARD, strokeWidth=1).encode(
                x=alt.X("Var 2:N", sort=vars_, title=None, axis=alt.Axis(grid=False, labelAngle=-45)),
                y=alt.Y("Var 1:N", sort=vars_, title=None, axis=alt.Axis(grid=False)),
                color=alt.Color("ρ:Q", scale=alt.Scale(range=DIV_RANGE, domain=[-1, 1], domainMid=0),
                                legend=alt.Legend(orient="right", gradientLength=200)),
                tooltip=["Var 1", "Var 2", alt.Tooltip("ρ:Q", format=".3f")]).properties(height=520)
            design.chart(heat)
    with c2:
        with card("eda-corrtop"):
            card_title("Strongest correlations", "Ranked by |ρ|; both tracks shown")
            var = st.selectbox("Variable", vars_, index=vars_.index("G3") if "G3" in vars_ else 0)
            top = sp[(sp["Var 1"] == var) & (sp["Var 2"] != var)].dropna(subset=["ρ"]).copy()
            top["|ρ|"] = top["ρ"].abs()
            show_table(top.sort_values("|ρ|", ascending=False)[["Var 2", "rho Track A", "rho Track B (sensitivity)"]]
                       .head(10).round(3).rename(columns={"Var 2": "Variable"}), f"spearman_{var}")
    interpretation("eda_corr_int")

# ---- 5. Notebook EDA figures --------------------------------------------------------------------
with tab_figs:
    FIG_TAGS = {2: "eda_grades_int", 3: "eda_abs_int", 4: "eda_ord_int", 5: "eda_cat_int", 6: "eda_study_int",
                7: "eda_absg3_int", 8: "eda_failedu_int", 9: "eda_support_int", 10: "eda_corr_int",
                11: "eda_heat1_int", 12: "eda_heat2_int", 13: "eda_trend_int", 14: "eda_traj_int", 15: "eda_change_int"}
    idx = figure_index().set_index("Figure")
    with card("eda-figs"):
        n = st.selectbox("Figure", list(FIG_TAGS), format_func=lambda i: f"Figure {i} · {idx.loc[i, 'Title']}")
        c1, c2 = st.columns([3, 2], gap="medium")
        with c1:
            show_figure(n)
        with c2:
            interpretation(FIG_TAGS[n], expanded=True)
    if n == 7:
        with card("eda-strat"):
            card_title("Stratified absences analysis", "Spearman ρ between absences and G3 within strata (table 16)")
            show_table(table("16_stratified_absences_g3"), "16_stratified_absences_g3")
            interpretation("eda_strat_int", "Stratified absences analysis (notebook)")
