import re
from html import escape

import altair as alt
import pandas as pd
import streamlit as st

import design
from design import AMBER, BLUE, ROSE, TEAL, TEXT_2, VIOLET, badge, card, card_title, icon, kpi_cards, section
from core import TRACK_A, fmt_p, notebook_markdown, students, table

df = students()
tests = table("35_all_hypothesis_tests")
primary = tests[(tests["Track"] == TRACK_A) & tests["Pre-specified family"]]
n_reject = int(primary["Decision"].eq("Reject H0").sum())
selection = table("24_feature_selection_consensus")
n_selected = int(selection["Selected"].sum())
n_pc = int(table("38_pca_retention_V1")["Passes parallel analysis"].sum())
sens = table("36_sensitivity_trackB")
n_robust = int(sens["Same decision (robust)"].sum())
pass_rate = 100 * (df["G3"] >= 10).mean()
n_zero = int((df["G3"] == 0).sum())

intro = notebook_markdown()["intro"]
objective = re.search(r"\*\*Objective\.\*\*\s*(.+?)\n", intro)
objective = objective.group(1) if objective else ""
objective_html = re.sub(r"`([^`]+)`", r"<b>\1</b>", re.sub(r"\*([^*]+)\*", r"<i>\1</i>", escape(objective)))

# ---- Hero ---------------------------------------------------------------------------------------
st.html(
    '<div class="sp-hero">'
    '<div class="sp-eyebrow">Data science project · UCI Student Performance</div>'
    '<div class="sp-hero-title">Student Performance Analysis</div>'
    '<div class="sp-hero-sub">Discovering the Factors Affecting Academic Success</div>'
    f'<div class="sp-hero-text">{objective_html}</div>'
    '<div class="sp-chips">'
    f'<span class="sp-chip">{icon("menu_book")}Mathematics course</span>'
    f'<span class="sp-chip">{icon("groups")}{len(df)} students · 2 schools</span>'
    f'<span class="sp-chip">{icon("grade")}Final grade G3 on a 0–20 scale · pass ≥ 10</span>'
    f'<span class="sp-chip">{icon("analytics")}Analytical, not predictive</span>'
    f'<span class="sp-chip">{icon("rule")}Holm-adjusted primary family of 8 tests</span>'
    "</div></div>"
)

# ---- KPI cards ----------------------------------------------------------------------------------
kpi_cards([
    {"label": "Total students", "value": f"{len(df)}", "icon": "groups", "color": BLUE,
     "note": "Two Portuguese secondary schools", "help": "UCI student-mat.csv, all records"},
    {"label": "Pass rate", "value": f"{pass_rate:.1f}", "unit": "%", "icon": "task_alt", "color": TEAL,
     "note": "Share of students with G3 ≥ 10 (Track A)"},
    {"label": "Zero-grade students", "value": f"{n_zero}", "icon": "exposure_zero", "color": AMBER,
     "note": f"{100 * n_zero / len(df):.1f}% · excluded only in Track B"},
    {"label": "Significant primary tests", "value": f"{n_reject}", "unit": f"of {len(primary)}", "icon": "science",
     "color": VIOLET, "accent": True, "note": "Holm-adjusted, α = 0.05, Track A"},
    {"label": "Selected variables", "value": f"{n_selected}", "unit": f"of {len(selection)}", "icon": "tune",
     "color": BLUE, "note": "Consensus of three variable-level criteria"},
])

# ---- Research findings --------------------------------------------------------------------------
legend = ('<div class="sp-legend-row">' + badge("Significant", "sig", "check_circle")
          + badge("Not significant", "ns", "remove") + badge("Robust to G3 = 0", "robust", "verified")
          + badge("Changes without G3 = 0", "fragile", "warning") + "</div>")
section("Research findings", f"The eight pre-specified tests (Track A, Holm-adjusted). {n_reject} are significant; "
        f"{n_robust} of 8 decisions are unchanged when the 38 zero grades are removed.", legend)

TOPIC = {"T1": "Study time", "T3": "Absences", "T5": "Grade progression", "T6": "Previous failures",
         "T7": "Parental education"}
SUPPORT = {"schoolsup": "School support", "famsup": "Family support", "internet": "Internet at home"}


def topic(test: str, contrast: str) -> str:
    if test == "T8":
        return SUPPORT.get(contrast.split(":")[0], "Support & resources")
    return TOPIC.get(test, test)


def fmt_effect(v: float) -> str:
    return f"{v:.3f}" if abs(v) < 0.1 else f"{v:.2f}"


cards = []
for _, r in sens.iterrows():
    sig = r["Decision | A (primary)"] == "Reject H0"
    robust = bool(r["Same decision (robust)"])
    cards.append(
        f'<div class="sp-finding{" sig" if sig else ""}">'
        f'<div class="sp-finding-head"><span class="sp-test-id">{escape(r["Test"])}</span>'
        + (badge("Significant", "sig", "check_circle") if sig else badge("Not significant", "ns", "remove"))
        + f'</div><div><div class="sp-finding-q" style="min-height:0">{escape(topic(r["Test"], r["Contrast"]))}</div>'
        f'<div class="sp-stat-k" style="text-transform:none;letter-spacing:0;font-size:0.78rem;margin-top:3px">'
        f'{escape(r["Contrast"])} · {escape(r["Test used"])}</div></div>'
        '<div class="sp-stats">'
        f'<div><div class="sp-stat-k">{escape(r["Effect size | A (primary)"])}</div>'
        f'<div class="sp-stat-v">{fmt_effect(r["Effect value | A (primary)"])}</div></div>'
        f'<div><div class="sp-stat-k">Holm p · A</div><div class="sp-stat-v">{fmt_p(r["p (Holm, within track) | A (primary)"])}</div></div>'
        f'<div><div class="sp-stat-k">Holm p · B</div><div class="sp-stat-v muted">{fmt_p(r["p (Holm, within track) | B (sensitivity)"])}</div></div>'
        "</div><div>"
        + (badge("Robust to G3 = 0", "robust", "verified") if robust else badge("Changes without G3 = 0", "fragile", "warning"))
        + "</div></div>"
    )
st.html(f'<div class="sp-findings">{"".join(cards)}</div>')

# ---- Takeaways + grade distribution -------------------------------------------------------------
section("At a glance", "What the evidence supports, and the distribution of the outcome.")
left, right = st.columns([5, 6], gap="medium")
with left:
    with card("takeaways"):
        card_title("Key takeaways", "Associations from observational data, not causal effects.")
        items = [
            ("trending_down", ROSE, "Previous failures", "The strongest and most robust association: students with "
             "earlier class failures have markedly lower final grades."),
            ("family_restroom", BLUE, "Parental education", "Positively associated with the final grade in both the "
             "primary and the sensitivity analysis."),
            ("help", AMBER, "Study time, absences, school support", "Significant only when the G3 = 0 records are "
             "removed, so they are reported as conditional findings."),
            ("timeline", TEAL, "Grade persistence", "Grades are highly persistent across the three periods, with no "
             "systematic drift."),
            ("bubble_chart", VIOLET, f"{n_pc} behavioural dimensions",
             "PCA retains two modest components: social/alcohol activity and support/study engagement."),
        ]
        st.html('<div class="sp-takeaways">' + "".join(
            f'<div class="sp-take">{icon(ic, col)}<div><div class="sp-take-t">{escape(t)}</div>'
            f'<div class="sp-take-d">{escape(d)}</div></div></div>' for ic, col, t, d in items) + "</div>")

with right:
    with card("g3dist"):
        card_title("Final grade distribution", f"G3 for all {len(df)} students. Dashed line: pass mark (10). "
                   f"Amber: the {n_zero} records with G3 = 0, whose meaning is undocumented.")
        counts = df["G3"].value_counts().reindex(range(21), fill_value=0).rename_axis("G3").reset_index(name="Students")
        counts["Group"] = counts["G3"].map(lambda g: "G3 = 0" if g == 0 else ("Pass (≥ 10)" if g >= 10 else "Fail (< 10)"))
        counts["Share"] = counts["Students"] / counts["Students"].sum()
        bars = alt.Chart(counts).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, width={"band": 0.78}).encode(
            x=alt.X("G3:O", title="Final grade G3", axis=alt.Axis(labelAngle=0, grid=False)),
            y=alt.Y("Students:Q", title="Students", axis=alt.Axis(tickCount=5)),
            color=alt.Color("Group:N", scale=alt.Scale(domain=["Fail (< 10)", "Pass (≥ 10)", "G3 = 0"],
                                                       range=["#1F4A86", BLUE, AMBER]),
                            legend=alt.Legend(orient="top", title=None, direction="horizontal")),
            tooltip=[alt.Tooltip("G3:O", title="Grade"), "Students", alt.Tooltip("Share:Q", format=".1%"), "Group"],
        )
        rule = alt.Chart(pd.DataFrame({"x": [10]})).mark_rule(strokeDash=[5, 4], color=TEXT_2, strokeWidth=1.5).encode(
            x=alt.X("x:O"))
        design.chart((bars + rule).properties(height=330))

# ---- Research questions & rules -----------------------------------------------------------------
st.html('<div style="height:10px"></div>')
with st.expander("Research questions and analysis rules (from the notebook)", icon=":material/menu_book:"):
    rules = re.search(r"### Analysis rules.*?\n(.*?)\n### Research questions", intro, re.S)
    rq = re.search(r"### Research questions\n(.*?)\n### ", intro, re.S)
    c1, c2 = st.columns(2, gap="large")
    if rq:
        c1.markdown("**Research questions**\n" + rq.group(1))
    if rules:
        c2.markdown("**Analysis rules**\n" + rules.group(1))
