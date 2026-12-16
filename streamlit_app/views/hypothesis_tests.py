from html import escape

import altair as alt
import pandas as pd
import streamlit as st

import design
from design import AMBER, BLUE, MUTED_MARK, TEAL, TEXT_2, VIOLET, callout, card, card_title, kpi_cards
from core import (TRACK_A, TRACK_B, TRACK_SHORT, TRACK_COLORS, chart, current_track, fmt_p, interpretation,
                  notebook_markdown, page_header, show_figure, show_table, table, track_badge)

page_header("Hypothesis tests", "Eight pre-specified primary tests (Holm-adjusted, Track A), exploratory companions, "
            "and the Track B sensitivity analysis (notebook Section 8).", "Analysis · Statistical inference")
track = current_track()
track_badge(track)

tests = table("35_all_hypothesis_tests")
sens = table("36_sensitivity_trackB")
ALPHA = 0.05
SIG, NS = "Significant", "Not significant"
TESTS = {"T1": "Study time → G3", "T2": "Pass × study time", "T3": "Absences → G3", "T4": "Pass × absences",
         "T5": "Grade progression G1→G3", "T6": "Previous failures → G3", "T7": "Parental education → G3",
         "T8": "Support & resources → G3"}


def rejected(decision: str) -> bool:
    """Read the decision text exactly as the notebook wrote it."""
    d = str(decision).lower()
    return "reject" in d and "fail" not in d


def verdict_card(test_id: str, title: str, ok: bool, stats: list[tuple[str, str]], badge_html: str = "",
                 note: str = "") -> str:
    """Compact result card: test id, decision badge, contrast, optional note and up to three statistics."""
    b = badge_html or (design.badge(SIG, "sig", "check_circle") if ok else design.badge(NS, "ns", "remove"))
    cells = "".join(f'<div><div class="sp-stat-k">{escape(k)}</div><div class="sp-stat-v">{escape(v)}</div></div>'
                    for k, v in stats)
    sub = f'<div class="sp-take-d" style="margin:-4px 0 10px 0">{escape(note)}</div>' if note else ""
    return (f'<div class="sp-finding{" sig" if ok else ""}"><div class="sp-finding-head">'
            f'<span class="sp-test-id">{escape(test_id)}</span>{b}</div>'
            f'<div class="sp-finding-q" style="margin:10px 0">{escape(title)}</div>{sub}'
            f'<div class="sp-stats">{cells}</div></div>')


prim = tests[(tests["Track"] == track) & tests["Pre-specified family"]].copy()
prim["Label"] = prim["Test"] + " · " + prim["Contrast"]
prim["Holm p"] = prim["p (Holm, within track)"].map(fmt_p)
prim["Significant"] = prim["p (Holm, within track)"] < ALPHA
prim["Result"] = prim["Significant"].map({True: SIG, False: NS})
prim["plot_p"] = prim["p (Holm, within track)"].clip(lower=1e-10)
n_sig = int(prim["Significant"].sum())
robust = int(sens["Same decision (robust)"].sum())
in_track = tests[tests["Track"] == track]

kpi_cards([
    {"label": f"Significant · {TRACK_SHORT[track].split(' (')[0]}", "value": f"{n_sig}", "unit": f"of {len(prim)}",
     "icon": "check_circle", "color": TEAL, "accent": True, "note": "Primary family after Holm correction"},
    {"label": "Robust decisions", "value": f"{robust}", "unit": f"of {len(sens)}", "icon": "shield",
     "color": AMBER, "note": "Same decision with and without the G3 = 0 records"},
    {"label": "Results in this track", "value": f"{len(in_track)}", "icon": "functions", "color": BLUE,
     "note": f"{int(in_track['Pre-specified family'].sum())} primary · "
             f"{int((~in_track['Pre-specified family']).sum())} exploratory companions"},
    {"label": "Significance level", "value": "α = 0.05", "icon": "tune", "color": VIOLET,
     "note": "Holm correction within the primary family"},
])
st.html('<div style="height:14px"></div>')
interpretation("ht_head", "Testing protocol (notebook)")

tab_sum, tab_detail, tab_all, tab_sens = st.tabs(
    [":material/leaderboard: Primary family", ":material/science: Test by test", ":material/table_view: All tests",
     ":material/compare_arrows: Sensitivity (Track B)"])

# ---- Primary family -----------------------------------------------------------------------------
with tab_sum:
    with card("ht-pvals"):
        card_title("Holm-adjusted p-values", "Log scale. Points left of the dashed line (α = 0.05) are significant "
                   f"after Holm correction (<span style='color:{TEAL}'>● teal</span>); "
                   "<span style='color:#64748B'>● slate</span> = not significant. Hover a point for the effect size.")
        order = list(prim["Label"])
        dots = alt.Chart(prim).mark_circle(size=150, opacity=1, stroke=design.CARD, strokeWidth=2).encode(
            x=alt.X("plot_p:Q", title="Holm-adjusted p-value (log scale)",
                    scale=alt.Scale(type="log", domain=[1e-10, 1]), axis=alt.Axis(format="~e", tickCount=6)),
            y=alt.Y("Label:N", sort=order, title=None, axis=alt.Axis(labelLimit=380)),
            color=alt.Color("Result:N", scale=alt.Scale(domain=[SIG, NS], range=[TEAL, MUTED_MARK]), legend=None),
            tooltip=["Test", "Contrast", "Test used", "Effect size", alt.Tooltip("Effect value:Q", format=".3f"),
                     "Effect 95% CI", alt.Tooltip("p (unadjusted):Q", format=".4g"), "Holm p", "Result", "Decision"])
        labels = alt.Chart(prim).mark_text(align="left", dx=10, fontSize=11, color=TEXT_2).encode(
            x="plot_p:Q", y=alt.Y("Label:N", sort=order), text="Holm p:N")
        alpha = alt.Chart(pd.DataFrame({"x": [ALPHA]})).mark_rule(strokeDash=[4, 3], color=AMBER).encode(
            x=alt.datum(ALPHA))
        alpha_t = alt.Chart(pd.DataFrame({"x": [ALPHA]})).mark_text(
            text="α = 0.05", align="right", dx=-6, dy=-6, fontSize=11, color=AMBER).encode(
            x=alt.datum(ALPHA), y=alt.value(0))
        chart((alpha + alpha_t + dots + labels).properties(height=300, padding={"left": 5, "top": 5, "bottom": 5,
                                                                                  "right": 56}))
    design.section("Decisions", f"{TRACK_SHORT[track]} · the real Holm-adjusted p-value of each primary test.")
    st.html('<div class="sp-findings">' + "".join(
        verdict_card(r["Test"], r["Contrast"], bool(r["Significant"]),
                     [("Effect", f'{r["Effect value"]:.3f}'), ("Holm p", r["Holm p"]),
                      ("p (unadj.)", fmt_p(r["p (unadjusted)"]))],
                     note=f'{r["Test used"]} · effect size {r["Effect size"]}')
        for _, r in prim.iterrows()) + "</div>")
    st.html('<div style="height:14px"></div>')
    with card("ht-primary-table"):
        card_title("Primary family in full", "Unadjusted and Holm-adjusted p-values, effect sizes and 95% CIs.")
        show_table(prim[["Test", "RQ", "Contrast", "Test used", "Statistic", "p (unadjusted)", "Holm p", "Effect size",
                         "Effect value", "Effect 95% CI", "Decision"]].round(4), "primary_family",
                   column_config={"Contrast": st.column_config.TextColumn(width="medium"),
                                  "p (unadjusted)": st.column_config.NumberColumn(format="%.4g")})
    interpretation("ht_sum_int", expanded=True)
    with st.expander("Assumption checks (notebook figure 19)", icon=":material/rule:"):
        show_figure(19)
        interpretation("ht_assump_int", expanded=True)

# ---- Test by test -------------------------------------------------------------------------------
with tab_detail:
    with card("ht-pick"):
        t = st.segmented_control("Test", list(TESTS), format_func=lambda k: f"{k} · {TESTS[k]}", default="T1",
                                 label_visibility="collapsed")
    if t:
        rows = tests[tests["Test"].str.match(rf"^{t}[a-z]*$")].copy()
        main = rows[(rows["Track"] == track) & (rows["Test"] == t)]
        # Headline: the main result(s) for this test in the current track, exactly as stored.
        cards = []
        for _, r in main.iterrows():
            primary = bool(r["Pre-specified family"])
            p_show = r["p (Holm, within track)"] if primary else r["p (unadjusted)"]
            ok = rejected(r["Decision"])
            b = design.badge(SIG if ok else NS, "sig" if ok else "ns", "check_circle" if ok else "remove")
            role = "Primary · Holm p" if primary else "Exploratory · p"
            ci = r["Effect 95% CI"] if isinstance(r["Effect 95% CI"], str) else "–"
            cards.append(
                f'<div class="sp-finding{" sig" if ok else ""}"><div class="sp-finding-head">'
                f'<span class="sp-test-id">{escape(r["Test"])}</span>{b}</div>'
                f'<div class="sp-finding-q" style="margin:10px 0">{escape(r["Contrast"])}</div>'
                f'<div class="sp-stats"><div><div class="sp-stat-k">{escape(role)}</div>'
                f'<div class="sp-stat-v">{escape(fmt_p(p_show))}</div></div>'
                f'<div><div class="sp-stat-k">{escape(str(r["Effect size"]))}</div>'
                f'<div class="sp-stat-v">{r["Effect value"]:.3f}</div></div>'
                f'<div><div class="sp-stat-k">95% CI</div><div class="sp-stat-v muted">{escape(ci)}</div></div></div>'
                f'<div class="sp-take-d" style="margin-top:8px">{escape(str(r["Test used"]))} · {escape(r["Decision"])}'
                f'</div></div>')
        if cards:
            st.html(f'<div class="sp-findings">{"".join(cards)}</div>')
            st.html('<div style="height:14px"></div>')
        head = notebook_markdown().get(f"{t.lower()}_head", "")
        if head:
            with card("ht-head"):
                card_title("What is tested", "Hypotheses and method, from the notebook.")
                st.markdown(head.replace("$", r"\$"))
        with card("ht-rows"):
            card_title(f"All results for {t}", "Both tracks, the primary test and its exploratory companions.")
            rows["Holm p"] = rows["p (Holm, within track)"].map(fmt_p)
            rows["p"] = rows["p (unadjusted)"].map(fmt_p)
            rows["Track"] = rows["Track"].map(TRACK_SHORT)
            st.dataframe(rows[["Test", "Track", "Pre-specified family", "Contrast", "Test used", "Statistic", "p", "Holm p",
                               "Effect size", "Effect value", "Effect 95% CI", "Decision", "Note"]],
                         hide_index=True, width="stretch", height=min(35 * (len(rows) + 1) + 3, 460),
                         column_config={"Statistic": st.column_config.NumberColumn(format="%.3f"),
                                        "Effect value": st.column_config.NumberColumn(format="%.3f"),
                                        "Pre-specified family": st.column_config.CheckboxColumn("Primary")})
        interpretation(f"{t.lower()}_int", expanded=True)

# ---- All tests ----------------------------------------------------------------------------------
with tab_all:
    with card("ht-filters"):
        f1, f2, f3, f4 = st.columns([2, 2, 1.4, 1.6])
        rqs = f1.multiselect("Research question", sorted(tests["RQ"].unique()), default=sorted(tests["RQ"].unique()))
        fam = f2.radio("Tests", ["All", "Primary family only", "Exploratory only"], horizontal=True)
        trk = f3.radio("Track", ["Current view", "Both"], horizontal=True)
        dec = f4.selectbox("Decision", ["Any", "H0 rejected", "H0 not rejected"])
        v = tests[tests["RQ"].isin(rqs)]
        if fam == "Primary family only":
            v = v[v["Pre-specified family"]]
        elif fam == "Exploratory only":
            v = v[~v["Pre-specified family"]]
        if trk == "Current view":
            v = v[v["Track"] == track]
        if dec != "Any":
            v = v[v["Decision"].map(rejected) == (dec == "H0 rejected")]
        n_rej = int(v["Decision"].map(rejected).sum())
        st.html('<div class="sp-legend-row" style="margin:4px 0 10px 0">'
                + design.badge(f"{len(v)} of {len(tests)} test results", "robust", "filter_list")
                + design.badge(f"{n_rej} reject H0", "sig", "check_circle")
                + design.badge(f"{len(v) - n_rej} do not", "ns", "remove") + "</div>")
        show_table(v, "35_all_hypothesis_tests", height=min(35 * (len(v) + 1) + 3, 520),
                   column_config={"p (unadjusted)": st.column_config.NumberColumn(format="%.2e"),
                                  "p (Holm, within track)": st.column_config.NumberColumn(format="%.2e"),
                                  "Statistic": st.column_config.NumberColumn(format="%.3f"),
                                  "Effect value": st.column_config.NumberColumn(format="%.3f"),
                                  "Contrast": st.column_config.TextColumn(width="medium")})
    callout("Exploratory companions are reported with their <b>unadjusted</b> p-values; only the eight pre-specified "
            "primary tests are Holm-adjusted and used for the main conclusions.", "neutral", "info")

# ---- Sensitivity --------------------------------------------------------------------------------
with tab_sens:
    facts = table("05_g3_zero_facts")
    n_zero = int(facts.loc[facts["Item"] == "Records with G3 = 0", "Value"].iloc[0])
    callout(f"<b>{robust} of {len(sens)} primary decisions are unchanged</b> when the {n_zero} students with G3 = 0 are "
            "removed (Track B). The others change, so they depend on how the zero grades are treated.",
            "ok" if robust == len(sens) else "warn", "compare_arrows")
    long = pd.concat([
        pd.DataFrame({"Test": sens["Test"] + " · " + sens["Contrast"], "Measure": sens["Effect size | A (primary)"],
                      "Effect": sens["Effect value | A (primary)"], "Track": TRACK_SHORT[TRACK_A],
                      "Holm p": sens["p (Holm, within track) | A (primary)"].map(fmt_p),
                      "Robust": sens["Same decision (robust)"]}),
        pd.DataFrame({"Test": sens["Test"] + " · " + sens["Contrast"], "Measure": sens["Effect size | B (sensitivity)"],
                      "Effect": sens["Effect value | B (sensitivity)"], "Track": TRACK_SHORT[TRACK_B],
                      "Holm p": sens["p (Holm, within track) | B (sensitivity)"].map(fmt_p),
                      "Robust": sens["Same decision (robust)"]}),
    ])
    long["Row"] = long["Test"] + "  (" + long["Measure"] + ")"
    with card("ht-dumbbell"):
        card_title("Effect size in each track", "Each row uses its own measure (ε², Hedges g, Kendall's W or ρ): "
                   "compare the two dots within a row, not across rows.")
        base = alt.Chart(long).encode(y=alt.Y("Row:N", sort=list(dict.fromkeys(long["Row"])), title=None,
                                              axis=alt.Axis(labelLimit=420)))
        link = base.mark_line(color="#475569", strokeWidth=2).encode(x="Effect:Q", detail="Row:N")
        pts = base.mark_circle(size=140, opacity=1, stroke=design.CARD, strokeWidth=2).encode(
            x=alt.X("Effect:Q", title="Effect size (measure given in each row label)"),
            color=alt.Color("Track:N", scale=TRACK_COLORS, legend=alt.Legend(orient="top", title=None)),
            tooltip=["Test", "Track", "Measure", alt.Tooltip("Effect:Q", format=".3f"), "Holm p", "Robust"])
        zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color="#475569").encode(x=alt.datum(0))
        chart((zero + link + pts).properties(height=320))
    design.section("Decision in each track", "Holm-adjusted p-values in Track A and Track B; robust = same decision.")
    st.html('<div class="sp-findings">' + "".join(
        verdict_card(r["Test"], r["Contrast"], bool(r["Same decision (robust)"]),
                     [("Holm p · A", fmt_p(r["p (Holm, within track) | A (primary)"])),
                      ("Holm p · B", fmt_p(r["p (Holm, within track) | B (sensitivity)"])),
                      ("Effect · B", f'{r["Effect value | B (sensitivity)"]:.3f}')],
                     design.badge("Robust", "robust", "shield") if r["Same decision (robust)"]
                     else design.badge("Changes", "fragile", "swap_horiz"),
                     note=f'Effect size: {r["Effect size | B (sensitivity)"]} · '
                          f'A = {r["Effect value | A (primary)"]:.3f}')
        for _, r in sens.iterrows()) + "</div>")
    st.html('<div style="height:14px"></div>')
    with card("ht-sens-table"):
        card_title("Sensitivity table", "Every primary test in both tracks (notebook table 36).")
        s = sens.copy()
        s["Same decision (robust)"] = s["Same decision (robust)"].map({True: "✔ robust", False: "✘ changes"})
        show_table(s, "36_sensitivity_trackB")
    interpretation("sens_int", expanded=True)
    with st.expander("Notebook figures 20–21", icon=":material/image:"):
        show_figure(20)
        show_figure(21)
