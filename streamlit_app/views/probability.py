import altair as alt
import pandas as pd
import streamlit as st

import design
from design import AMBER, BLUE, CARD, SEQ, TEAL, VIOLET, TEXT_2, callout, card, card_title, kpi_cards
from core import (TRACK_A, TRACK_B, TRACK_SHORT, TRACK_COLORS, current_track, interpretation, page_header, show_figure,
                  show_table, table, track_badge)

page_header("Probability", "Conditional pass probabilities P(Pass | group) with 95% Wilson intervals, joint conditions and "
            "Bayes' theorem (notebook Section 7). Pass = G3 ≥ 10.", "Analysis · Probability")
track = current_track()
track_badge(track)

p1 = table("26_P1_pass_given_studytime")
p3 = table("29_P3_pass_given_failures")
p5 = table("31_P5_grade_persistence")
bayes = table("34_P7_bayes")


def row(df: pd.DataFrame, key_col: str, key: str, value_col: str = "P(Pass | group) %") -> float:
    return float(df[(df["Track"] == track) & (df[key_col] == key)][value_col].iloc[0])


t1 = p1[p1["Track"] == track]
overall = 100 * t1["Passing"].sum() / t1["Total students"].sum()
bayes_ok = ((bayes["P(k | Pass), Bayes"] - bayes["P(k | Pass), direct count"]).abs().max() < 1e-9 and
            (bayes["P(k | Fail), Bayes"] - bayes["P(k | Fail), direct count"]).abs().max() < 1e-9)
kpi_cards([
    {"label": "P(Pass) overall", "value": f"{overall:.1f}", "unit": "%", "icon": "task_alt", "color": BLUE if track == TRACK_A else AMBER,
     "note": f"{TRACK_SHORT[track]} · {int(t1['Passing'].sum())} of {int(t1['Total students'].sum())} students"},
    {"label": "P(Pass | 0 failures)", "value": f"{row(p3, 'fail_any', '0 failures'):.1f}", "unit": "%", "icon": "trending_up",
     "color": TEAL, "note": f"vs {row(p3, 'fail_any', '≥1 failure'):.1f}% with ≥ 1 previous failure"},
    {"label": "P(Pass G3 | passed G2)", "value": f"{row(p5, 'Condition', 'G2 passed (≥10)', 'P(G3 pass | cond) %'):.1f}",
     "unit": "%", "icon": "timeline", "color": VIOLET,
     "note": f"vs {row(p5, 'Condition', 'G2 failed (<10)', 'P(G3 pass | cond) %'):.1f}% after failing G2"},
    {"label": "P(Pass) range by study time", "value": f"{t1['P(Pass | group) %'].min():.0f}–{t1['P(Pass | group) %'].max():.0f}",
     "unit": "%", "icon": "schedule", "color": BLUE, "note": "Across the four weekly study-time groups"},
    {"label": "Bayes = direct counts", "value": "Yes" if bayes_ok else "No", "icon": "verified" if bayes_ok else "error",
     "color": TEAL if bayes_ok else "#F87171", "accent": bayes_ok, "note": "Every P(k | Pass) and P(k | Fail) checked"},
])
st.html('<div style="height:14px"></div>')

with card("pr-controls"):
    c1, c2 = st.columns([3, 2], vertical_alignment="center")
    with c1:
        st.html('<div class="sp-card-title">Reading the intervals</div><div class="sp-card-sub" style="margin:0">'
                "Dots are P(Pass | group); bars are 95% Wilson intervals. Overlapping intervals mean the groups are not "
                "clearly different. Hover any point for counts.</div>")
    both = c2.toggle("Show both tracks side by side", value=False,
                     help="Track A is primary; Track B is shown only to judge robustness")
tracks = [TRACK_A, TRACK_B] if both else [track]
interpretation("pr_head", "Definitions (notebook)")


def cond_chart(df: pd.DataFrame, group: str, order: list | None = None, height: int | None = None) -> alt.LayerChart:
    """Dot-and-interval chart of P(Pass | group) with 95% Wilson CI; colour = track."""
    d = df[df["Track"].isin(tracks)].copy()
    d["Track"] = d["Track"].map(TRACK_SHORT)
    d["CI"] = d.apply(lambda r: f"[{r['95% CI low %']:.1f}, {r['95% CI high %']:.1f}]", axis=1)
    d["p"] = d["P(Pass | group) %"]
    d["lo"], d["hi"] = d["95% CI low %"], d["95% CI high %"]
    order = order or list(dict.fromkeys(d[group]))
    y = alt.Y(f"{group}:N", sort=order, title=None, axis=alt.Axis(grid=False, labelLimit=180, labelFontSize=12))
    yoff = alt.YOffset("Track:N")
    x = alt.X("lo:Q", title="P(Pass | group) %", scale=alt.Scale(domain=[0, 100]))
    tip = (["Track", alt.Tooltip(f"{group}:N", title="Group")]
           + [c for c in ("Total students", "Passing", "G3 passing") if c in d]
           + [alt.Tooltip("p:Q", title="P(Pass) %", format=".1f"), alt.Tooltip("CI:N", title="95% CI (%)")]
           + [c for c in ("Small group (n<10)",) if c in d])
    color = alt.Color("Track:N", scale=TRACK_COLORS, legend=alt.Legend(orient="top", title=None))
    ci = alt.Chart(d).mark_rule(strokeWidth=3, opacity=0.55, strokeCap="round").encode(y=y, yOffset=yoff, x=x, x2="hi:Q",
                                                                                       color=color, tooltip=tip)
    dot = alt.Chart(d).mark_circle(size=150, opacity=1, stroke=CARD, strokeWidth=2).encode(
        y=y, yOffset=yoff, x=alt.X("p:Q"), color=color, tooltip=tip)
    lab = alt.Chart(d).mark_text(dy=-13, fontSize=11, fontWeight=600, color="#E2E8F0").encode(
        y=y, yOffset=yoff, x="p:Q", text=alt.Text("p:Q", format=".0f"))
    pass_all = alt.Chart(pd.DataFrame({"x": [overall]})).mark_rule(strokeDash=[4, 4], color="#475569").encode(
        x=alt.datum(overall))
    n_rows = d[group].nunique() * len(tracks)
    return (pass_all + ci + dot + lab).properties(height=height or max(150, 48 * n_rows + 40))


tab1, tab2, tab3, tab4 = st.tabs([":material/schedule: Study time · P1", ":material/rule: Absences, failures, support · P2–P4",
                                  ":material/timeline: Persistence & joint · P5–P6", ":material/function: Bayes · P7"])

with tab1:
    with card("pr-p1"):
        card_title("P1 · P(Pass | weekly study time)", f"Dashed line: overall pass rate in {TRACK_SHORT[track]} "
                   f"({overall:.1f}%)")
        design.chart(cond_chart(p1, "study_category", ["<2 h", "2–5 h", "5–10 h", ">10 h"]))
        show_table(p1[p1["Track"].isin(tracks)].round(2), "26_P1_pass_given_studytime")
    interpretation("pr_p1_int", expanded=True)

with tab2:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        with card("pr-p2"):
            card_title("P2 · by absence category", "None (0), Low (1–5), High (≥ 6) absences")
            design.chart(cond_chart(table("27_P2_pass_given_absences"), "absence_category",
                                    ["None (0)", "Low (1–5)", "High (≥6)"]))
    with c2:
        with card("pr-p3"):
            card_title("P3 · by previous failures", "No previous failure vs at least one")
            design.chart(cond_chart(p3, "fail_any"))
    with card("pr-p4"):
        card_title("P4 · by support and resources", "School support, family support, paid classes and internet at home")
        design.chart(cond_chart(table("30_P4_pass_given_support"), "group"))
    with st.expander("Median-split check for absences (table 28)", icon=":material/call_split:"):
        design.chart(cond_chart(table("28_P2_pass_given_absences_median_split"), "abs_median"))
    interpretation("pr_p2p4_int", expanded=True)

with tab3:
    with card("pr-p5"):
        card_title("P5 · grade persistence", "P(pass G3 | passed or failed G2)")
        p5v = p5.rename(columns={"P(G3 pass | cond) %": "P(Pass | group) %", "Condition": "group"})
        design.chart(cond_chart(p5v, "group"))
    MIN_CELL = 10
    c1, c2 = st.columns(2, gap="medium")
    for holder, key, stem, other, order, title in [
        (c1, "p6a", "32_P6a_joint_study_failures", "failure_group", ["0", "1", "2+"], "P6a · Study time × previous failures"),
        (c2, "p6b", "33_P6b_joint_study_absences", "absence_category", ["None (0)", "Low (1–5)", "High (≥6)"],
         "P6b · Study time × absences"),
    ]:
        j = table(stem).copy()
        j[other] = j[other].astype(str)
        j["shown"] = j["P(Pass) %"].where(j["n"] >= MIN_CELL)
        j["label"] = j.apply(lambda r: f"{r['P(Pass) %']:.0f}%" if r["n"] >= MIN_CELL else f"n={r['n']}", axis=1)
        base = alt.Chart(j).encode(
            x=alt.X(f"{other}:N", sort=order, title=other.replace("_", " "), axis=alt.Axis(labelAngle=0, orient="top", grid=False)),
            y=alt.Y("study_category:N", sort=["<2 h", "2–5 h", "5–10 h", ">10 h"], title="Weekly study time",
                    axis=alt.Axis(grid=False)))
        heat = base.mark_rect(stroke=CARD, strokeWidth=3, cornerRadius=6).encode(
            color=alt.Color("shown:Q", title="P(Pass) %", scale=alt.Scale(range=SEQ, domain=[0, 100]),
                            legend=alt.Legend(orient="bottom", gradientLength=160)),
            tooltip=["study_category", other, "n", alt.Tooltip("P(Pass) %:Q", format=".1f"),
                     alt.Tooltip("CI low %:Q", format=".1f"), alt.Tooltip("CI high %:Q", format=".1f")])
        txt = base.mark_text(fontSize=13, fontWeight=600).encode(
            text="label:N", color=alt.condition(alt.datum.shown > 62, alt.value("#0B1120"), alt.value("#E2E8F0")))
        with holder:
            with card(f"pr-{key}"):
                card_title(title, f"Track A · cells with n < {MIN_CELL} are blank and show their n")
                design.chart((heat + txt).properties(height=250))
    interpretation("pr_p5p6_int", expanded=True)

with tab4:
    if bayes_ok:
        callout("<b>Verified.</b> Every Bayes result P(k | Pass) and P(k | Fail) equals the direct count from the data.", "ok")
    else:
        callout("<b>Mismatch.</b> A Bayes result differs from its direct count.", "warn")
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        with card("pr-bayes"):
            card_title("P7 · Inverting the conditional with Bayes' theorem",
                       "From P(Pass | study time) to P(study time | Pass): how study time is distributed among passers and "
                       "failers compared with everyone")
            long = bayes.melt(id_vars="study_category", value_vars=["P(k)", "P(k | Pass), Bayes", "P(k | Fail), Bayes"],
                              var_name="Probability", value_name="value")
            long["Probability"] = long["Probability"].str.replace(", Bayes", "", regex=False)
            bars = alt.Chart(long).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
                x=alt.X("study_category:N", sort=["<2 h", "2–5 h", "5–10 h", ">10 h"], title="Weekly study time (k)",
                        axis=alt.Axis(labelAngle=0)),
                xOffset=alt.XOffset("Probability:N", sort=["P(k)", "P(k | Pass)", "P(k | Fail)"]),
                y=alt.Y("value:Q", title="Probability", axis=alt.Axis(format="%")),
                color=alt.Color("Probability:N", sort=["P(k)", "P(k | Pass)", "P(k | Fail)"],
                                scale=alt.Scale(domain=["P(k)", "P(k | Pass)", "P(k | Fail)"], range=["#64748B", TEAL, "#F87171"]),
                                legend=alt.Legend(orient="top", title=None)),
                tooltip=["study_category", "Probability", alt.Tooltip("value:Q", format=".3f")])
            design.chart(bars.properties(height=300))
    with c2:
        with card("pr-bayes-formula"):
            card_title("The calculation", "For each study-time group k")
            st.latex(r"P(k \mid \text{Pass}) = \frac{P(\text{Pass} \mid k)\,P(k)}{\sum_j P(\text{Pass} \mid j)\,P(j)}")
            st.caption("The denominator is the law of total probability, i.e. the overall pass rate. The direct count "
                       "P(k | Pass) = passers in k / all passers must give the same value.")
    with card("pr-bayes-table"):
        card_title("Bayes results and direct-count verification", "Notebook table 34")
        show_table(bayes.round(4), "34_P7_bayes")
    interpretation("pr_p7_int", expanded=True)

with st.expander("Notebook figures 17–18", icon=":material/image:"):
    c1, c2 = st.columns(2)
    with c1:
        show_figure(17)
    with c2:
        show_figure(18)
