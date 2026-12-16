from html import escape

import altair as alt
import pandas as pd
import streamlit as st

import design
from design import AMBER, BLUE, CARD, MUTED_MARK, TEAL, VIOLET, badge, callout, card, card_title, icon, kpi_cards
from core import (TRACK_A, TRACK_SHORT, current_track, fmt_p, interpretation, page_header, show_figure, show_table,
                  table, track_badge)

page_header("Feature selection", "Which of the 30 non-grade variables are most strongly associated with the final grade? "
            "A variable-level consensus of three criteria (notebook Section 6). A descriptive ranking of associations, "
            "not a predictive model.", "Analysis · Variable selection")
track = current_track()
track_badge(track)
TC = BLUE if track == TRACK_A else AMBER

cons = table("24_feature_selection_consensus")
crit = table("22_selectkbest_trackA" if track == TRACK_A else "23_selectkbest_trackB_sensitivity")
sel_col = "Selected" if track == TRACK_A else "Selected in Track B (sensitivity)"
selected = set(cons.loc[cons[sel_col], "Variable"])
stable = set(cons.loc[cons["Selected"] & cons["Selected in Track B (sensitivity)"], "Variable"])

kpi_cards([
    {"label": "Variables screened", "value": f"{len(cons)}", "icon": "dataset", "color": TEAL,
     "note": "All non-grade variables; nominal ones scored as whole variables"},
    {"label": f"Selected · {TRACK_SHORT[track]}", "value": f"{len(selected)}", "icon": "check_circle", "color": TC,
     "accent": True, "note": "Top 10 in at least two of the three criteria"},
    {"label": "Stable core", "value": f"{len(stable)}", "icon": "verified", "color": TEAL,
     "note": "Selected in both Track A and Track B"},
    {"label": "Selection rule", "value": "≥ 2", "unit": "of 3 votes", "icon": "how_to_vote", "color": VIOLET,
     "note": "One vote = top 10 on a criterion"},
])

# ---- How the selection works --------------------------------------------------------------------
design.section("How variables are selected", "Each of the 30 original variables is scored once by three criteria, each "
               "on a scale common to all variable types. A variable is selected when it ranks in the top 10 of at least two.")
METHODS = [
    ("leaderboard", BLUE, "Rank criterion", "Adjusted R² of rank(G3) on the variable: Spearman ρ² for ordinal variables, "
     "Kruskal–Wallis η² for binary and nominal ones. Robust to the skewed, zero-inflated grade."),
    ("functions", TEAL, "Linear criterion · SelectKBest(F)", "Adjusted R² of G3 on the variable's design block. Nominal "
     "variables enter with all their dummies, tested jointly with a grouped F-test."),
    ("hub", VIOLET, "Mutual information · SelectKBest(MI)", "MI between G3 and the whole variable, averaged over 10 seeds, "
     "minus a permutation baseline so variables with many levels gain no advantage."),
]
st.html('<div class="sp-findings" style="grid-template-columns:repeat(3,minmax(0,1fr))">' + "".join(
    f'<div class="sp-finding"><div class="sp-finding-head"><span class="sp-kpi-icon" style="background:{c}22;'
    f'border:1px solid {c}55">{icon(ic, c)}</span></div><div class="sp-finding-q" style="min-height:0">{escape(t)}</div>'
    f'<div class="sp-take-d">{escape(d)}</div></div>' for ic, c, t, d in METHODS) + "</div>")

chips = []
for _, r in cons[cons[sel_col]].iterrows():
    v = r["Variable"]
    votes = int(r["Votes (top 10)"]) if track == TRACK_A else None
    extra = f" · {votes}/3" if votes else ""
    kind = "sig" if v in stable else "trackb" if track != TRACK_A else "robust"
    chips.append(badge(f"{v}{extra}", kind, "verified" if v in stable else None))
st.html('<div class="sp-card" style="margin-top:14px"><div class="sp-card-title">Selected variables · '
        f'{escape(TRACK_SHORT[track])}</div><div class="sp-card-sub">Teal with a check = stable core (selected in both tracks)'
        + (" · number = votes out of 3" if track == TRACK_A else "") + '</div>'
        f'<div class="sp-legend-row" style="gap:8px">{"".join(chips)}</div></div>')
interpretation("fs_head", "Method in full: why selection works at the level of original variables")

st.html('<div style="height:16px"></div>')
tab_crit, tab_votes, tab_screen, tab_decide = st.tabs(
    [":material/leaderboard: Criteria", ":material/how_to_vote: Voting map", ":material/category: Type-specific screening",
     ":material/table_chart: Decisions & PCA sets"])

CRITERIA = {
    "Rank R²": ("Rank R² (adj.)", "SelectKBest(rank)", "Rank criterion: adjusted R² of rank(G3)"),
    "Linear R² (F-test)": ("Linear R² (adj.)", "SelectKBest(F)", "Linear criterion: grouped F-test, adjusted R²"),
    "Mutual information": ("MI excess", "SelectKBest(MI)", "Mutual information above permutation baseline"),
}

with tab_crit:
    with card("fs-crit"):
        choice = st.segmented_control("Criterion", list(CRITERIA), default="Rank R²", key="fs_criterion") or "Rank R²"
        col, top_col, long_title = CRITERIA[choice]
        card_title(long_title, f"{TRACK_SHORT[track]} · all 30 variables · faded bars are outside this criterion's top 10 · "
                   "hover for F, df, p-values and MI spread")
        d = crit.copy()
        d["Status"] = d["Variable"].map(lambda v: "Selected (consensus)" if v in selected else "Not selected")
        d["Top 10 on this criterion"] = d[top_col].map({True: "yes", False: "no"})
        d["p (F) fmt"] = d["p (F)"].map(fmt_p)
        d["p (MI) fmt"] = d["p (MI permutation)"].map(fmt_p)
        d["score"] = d[col]                      # plain field name: Vega-Lite reads "." in names as nested access
        d["top10"] = d[top_col]
        bars = alt.Chart(d).mark_bar(cornerRadiusEnd=4, height=14).encode(
            x=alt.X("score:Q", title=long_title),
            y=alt.Y("Variable:N", sort="-x", title=None, axis=alt.Axis(labelOverlap=False, grid=False)),
            color=alt.Color("Status:N", scale=alt.Scale(domain=["Selected (consensus)", "Not selected"], range=[TC, MUTED_MARK]),
                            legend=alt.Legend(orient="top", title=None)),
            opacity=alt.condition(alt.datum.top10, alt.value(1.0), alt.value(0.45)),
            tooltip=["Variable", "Type", "Levels", alt.Tooltip("score:Q", title=col, format=".4f"), "Top 10 on this criterion",
                     alt.Tooltip("F:Q", format=".2f"), "df1", alt.Tooltip("p (F) fmt:N", title="p (F)"),
                     alt.Tooltip("MI mean:Q", format=".4f"), alt.Tooltip("MI SD (10 seeds):Q", format=".4f"),
                     alt.Tooltip("p (MI) fmt:N", title="p (MI permutation)")])
        zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x=alt.datum(0))
        design.chart((zero + bars).properties(height=640))
        if col == "MI excess":
            callout("<b>Mutual information is noisy.</b> The SD across seeds is as large as the mean for most variables and "
                    "the permutation p-value is below 0.05 for only four. Only the leading MI ranks are informative.", "warn")
    with st.expander(f"Full criteria table ({'22' if track == TRACK_A else '23'}) — F-test and MI details", icon=":material/table:"):
        show_table(crit, "22_selectkbest_trackA" if track == TRACK_A else "23_selectkbest_trackB_sensitivity")
    interpretation("fs_kbest_int")

with tab_votes:
    rank_cols = ["Rank: rank R²", "Rank: linear R² (F)", "Rank: MI excess"]
    with card("fs-votes"):
        top_l, top_r = st.columns([3, 1], vertical_alignment="center")
        with top_l:
            card_title("Rank of each variable under each criterion", "Track A · a blue cell = top 10 = one vote · "
                       "rows sorted by votes")
        show_all = top_r.toggle("Show all 30 variables", value=False)
        v = cons if show_all else cons[cons["Votes (top 10)"] >= 1]
        order = list(v["Variable"])
        long = v.melt(id_vars=["Variable", "Votes (top 10)", "Selected", "Selected in Track B (sensitivity)"],
                      value_vars=rank_cols, var_name="Criterion", value_name="Rank")
        long["Top 10"] = long["Rank"] <= 10
        long["Criterion"] = long["Criterion"].str.replace("Rank: ", "", regex=False)
        crit_order = [c.replace("Rank: ", "") for c in rank_cols]
        base = alt.Chart(long).encode(
            x=alt.X("Criterion:N", sort=crit_order, title=None, axis=alt.Axis(labelAngle=0, orient="top", grid=False)),
            y=alt.Y("Variable:N", sort=order, title=None, axis=alt.Axis(grid=False, labelOverlap=False)))
        heat = base.mark_rect(stroke=CARD, strokeWidth=3, cornerRadius=5).encode(
            color=alt.condition(alt.datum["Top 10"], alt.value(BLUE), alt.value("#1B2940")),
            tooltip=["Variable", "Criterion", "Rank", "Votes (top 10)", "Selected", "Selected in Track B (sensitivity)"])
        txt = base.mark_text(fontSize=12, fontWeight=600).encode(
            text=alt.Text("Rank:Q", format=".0f"),
            color=alt.condition(alt.datum["Top 10"], alt.value("#FFFFFF"), alt.value("#94A3B8")))
        vote_df = v.assign(Outcome=v["Selected"].map({True: "Selected", False: "Not selected"}))
        votes = alt.Chart(vote_df).mark_bar(cornerRadiusEnd=4, height=14).encode(
            y=alt.Y("Variable:N", sort=order, title=None, axis=None),
            x=alt.X("Votes (top 10):Q", title="Votes", scale=alt.Scale(domain=[0, 3]), axis=alt.Axis(tickCount=3)),
            color=alt.Color("Outcome:N", scale=alt.Scale(domain=["Selected", "Not selected"], range=[TEAL, MUTED_MARK]),
                            legend=alt.Legend(orient="top", title=None)),
            tooltip=["Variable", "Votes (top 10)", "Outcome"])
        h = 30 * len(order) + 30
        design.chart(alt.hconcat((heat + txt).properties(height=h, width=330), votes.properties(height=h, width=150),
                                 spacing=18).resolve_scale(color="independent"))
    with card("fs-votes-table"):
        card_title("Votes and robustness", "Screening effect sizes are shown for direction only (within-type measures)")
        vv = v[["Variable", "Votes (top 10)", "Selected", "Selected in Track B (sensitivity)", "Screening measure",
                "Within-type effect (screening)", "p (screening, BH)"]].copy()
        vv["p (screening, BH)"] = vv["p (screening, BH)"].map(fmt_p)
        show_table(vv, "24_feature_selection_consensus_view",
                   column_config={"Within-type effect (screening)": st.column_config.NumberColumn(format="%.3f"),
                                  "Votes (top 10)": st.column_config.ProgressColumn(format="%d", min_value=0, max_value=3)})
    interpretation("fs_consensus_int", expanded=True)
    with st.expander("Figure 16 from the notebook", icon=":material/image:"):
        show_figure(16)

with tab_screen:
    callout("Type-specific effect sizes with Benjamini–Hochberg adjusted p-values. ρ and rank-biserial r are correlations "
            "while ε² is a variance share, so they are compared <b>within</b> a type only and do not vote in the selection.",
            "info")
    scr = table("20_screening_trackA" if track == TRACK_A else "21_screening_trackB_sensitivity")
    cols3 = st.columns(3, gap="medium")
    for holder, typ in zip(cols3, ["numeric/ordinal", "binary", "nominal"]):
        part = scr[scr["Type"] == typ].sort_values("|Effect|", ascending=False).copy()
        part["Significant (BH)"] = part["p (BH-adjusted)"] < 0.05
        measure = part["Measure"].iloc[0].split(" (")[0]
        with holder:
            with card(f"fs-scr-{typ.split('/')[0]}"):
                card_title(typ.capitalize(), f"{measure} · {int(part['Significant (BH)'].sum())} of {len(part)} significant")
                b = alt.Chart(part).mark_bar(cornerRadiusEnd=4, height=13).encode(
                    x=alt.X("Effect:Q", title=measure),
                    y=alt.Y("Variable:N", sort=list(part["Variable"]), title=None, axis=alt.Axis(labelOverlap=False, grid=False)),
                    color=alt.condition(alt.datum["Significant (BH)"], alt.value(TC), alt.value(MUTED_MARK)),
                    tooltip=["Variable", "Measure", alt.Tooltip("Effect:Q", format=".3f"),
                             alt.Tooltip("p (BH-adjusted):Q", format=".4f")])
                zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x=alt.datum(0))
                design.chart((zero + b).properties(height=24 * len(part) + 40))
    st.caption("Coloured: significant after BH adjustment · slate: not significant.")
    interpretation("fs_screen_int")

with tab_decide:
    with card("fs-decide"):
        card_title("Final feature decisions", "For every variable: consensus selection, retention for descriptive analysis, "
                   "and membership of the PCA variable sets (V1 primary, V2 extended).")
        dec = table("25_feature_decisions").rename(columns={"Item": "Variable"})
        show_table(dec, "25_feature_decisions", 600,
                   column_config={"Selected (consensus, Track A)": st.column_config.CheckboxColumn(),
                                  "In PCA V1": st.column_config.CheckboxColumn(), "In PCA V2": st.column_config.CheckboxColumn(),
                                  "Why not in PCA V1": st.column_config.TextColumn(width="large")})
    interpretation("fs_decisions_int")
