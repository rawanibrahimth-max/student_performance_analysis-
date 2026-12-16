"""Conclusions page: a report-style layout of the notebook's Section 10.

All wording comes from the notebook's own `concl` markdown cell; this page only re-arranges it
(table rows become finding cards, bullet points become limitation cards). If the cell's structure
changes, the page falls back to rendering the markdown as is.
"""
import re
from html import escape

import streamlit as st

import design
from design import AMBER, BLUE, ROSE, TEAL, TEXT_2, VIOLET, callout, card, card_title, kpi_cards
from core import fmt_p, notebook_markdown, page_header, show_table, table

page_header("Conclusions & limitations", "A structured view of the notebook's Section 10. All text is taken verbatim "
            "from the notebook, so this page always matches the analysis.", "Report · Section 10")

text = notebook_markdown().get("concl", "")
body = text.split("\n", 1)[1] if text.startswith("## ") else text


def inline(md: str) -> str:
    """Minimal inline Markdown → HTML (bold and code only), escaping everything else."""
    out = escape(md.strip())
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", out)


def sections(md: str) -> dict[str, str]:
    parts = re.split(r"^### +", md, flags=re.M)
    return {p.split("\n", 1)[0].strip(): (p.split("\n", 1)[1] if "\n" in p else "") for p in parts[1:]}


def strength_kind(s: str) -> tuple[str, str, str]:
    """Card accent from the notebook's own 'Strength' wording."""
    low = s.lower()
    if "strong" in low or "robust" in low:
        return "strong", "robust", "verified"
    if "depends" in low or "not interpretable" in low:
        return "cond", "fragile", "warning"
    return "modest", "ns", "info"


secs = sections(body)
find_key = next((k for k in secs if k.lower().startswith("findings")), None)
zero_key = next((k for k in secs if "g3 = 0" in k.lower()), None)
lim_key = next((k for k in secs if k.lower().startswith("limitations")), None)
rows = []
if find_key:
    rows = [ln for ln in secs[find_key].splitlines() if ln.startswith("| RQ") and not ln.startswith("| RQ |")]

if not (find_key and zero_key and lim_key and rows):
    st.markdown(body.replace("$", r"\$"))          # structure changed: show the notebook text unchanged
    st.stop()

# ---- Headline numbers (from the saved tables, not re-computed) ----------------------------------
tests = table("35_all_hypothesis_tests")
sens = table("36_sensitivity_trackB")
prim_a = tests[tests["Track"].str.startswith("Track A") & tests["Pre-specified family"]]
n_sig = int((prim_a["p (Holm, within track)"] < 0.05).sum())
cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
n_strong = sum(strength_kind(c[3])[0] == "strong" for c in cells)
n_cond = sum(strength_kind(c[3])[0] == "cond" for c in cells)
kpi_cards([
    {"label": "Research questions", "value": f"{len(cells)}", "icon": "quiz", "color": BLUE,
     "note": "Answered with Track A as the primary view"},
    {"label": "Significant primary tests", "value": f"{n_sig}", "unit": f"of {len(prim_a)}", "icon": "check_circle",
     "color": TEAL, "accent": True, "note": "Holm-adjusted, α = 0.05"},
    {"label": "Robust decisions", "value": f"{int(sens['Same decision (robust)'].sum())}", "unit": f"of {len(sens)}",
     "icon": "shield", "color": AMBER, "note": "Unchanged without the G3 = 0 records"},
    {"label": "Strong or robust findings", "value": f"{n_strong}", "icon": "verified", "color": VIOLET,
     "note": f"{n_cond} depend on interpretation or the G3 = 0 treatment"},
])
st.html('<div style="height:16px"></div>')

# ---- 1. Main findings ---------------------------------------------------------------------------
intro = [p.strip() for p in secs[find_key].split("\n\n") if p.strip() and not p.strip().startswith("|")]
design.section("1 · Main findings by research question", inline(find_key.split("(", 1)[1].rstrip(")"))
               if "(" in find_key else "",
               right_html=design.badge("Strong / robust", "robust", "verified")
               + design.badge("Conditional", "fragile", "warning") + design.badge("Weak / modest", "ns", "info"))
lead = [p for p in intro if not p.startswith("**Feature selection")]
if lead:
    callout(inline(lead[0]), "info", "info")
KIND_LABEL = {"strong": "Strong / robust", "cond": "Conditional", "modest": "Weak / modest"}
cards = []
for rq, finding, sens_txt, strength in cells:
    kind, bkind, bicon = strength_kind(strength)
    num, _, name = rq.partition(" ")
    cards.append(
        f'<div class="sp-rq {kind}"><div class="sp-rq-head"><div class="sp-rq-title">'
        f'<span class="sp-test-id" style="margin-right:8px">{escape(num)}</span>{escape(name)}</div>'
        f'{design.badge(KIND_LABEL[kind], bkind, bicon)}</div>'
        f'<div class="sp-rq-k">Primary finding · Track A</div><div class="sp-rq-v">{inline(finding)}</div>'
        f'<div class="sp-rq-k">Sensitivity · Track B</div><div class="sp-rq-v">{inline(sens_txt)}</div>'
        f'<div class="sp-rq-k">Strength</div><div class="sp-rq-v">{inline(strength)}</div></div>')
st.html(f'<div class="sp-rq-grid">{"".join(cards)}</div>')

# ---- 2. Key discoveries: feature selection ------------------------------------------------------
fs = next((p for p in intro if p.startswith("**Feature selection")), None)
if fs:
    st.html('<div style="height:8px"></div>')
    design.section("2 · Which variables matter", "Consensus feature selection (notebook Section 6).")
    with card("concl-fs"):
        st.html(f'<div class="sp-report">{inline(fs)}</div>')

# ---- 3. Statistical evidence --------------------------------------------------------------------
st.html('<div style="height:8px"></div>')
design.section("3 · Statistical evidence", "The eight pre-specified primary tests in both tracks (notebook table 36). "
               "Real Holm-adjusted p-values; teal = significant in Track A.")
ev = []
for _, r in sens.iterrows():
    pa, pb = r["p (Holm, within track) | A (primary)"], r["p (Holm, within track) | B (sensitivity)"]
    sig = pa < 0.05
    ev.append(
        f'<div class="sp-finding{" sig" if sig else ""}"><div class="sp-finding-head">'
        f'<span class="sp-test-id">{escape(r["Test"])}</span>'
        f'{design.badge("Robust", "robust", "shield") if r["Same decision (robust)"] else design.badge("Changes", "fragile", "swap_horiz")}'
        f'</div><div class="sp-finding-q" style="margin:10px 0">{escape(r["Contrast"])}</div>'
        f'<div class="sp-take-d" style="margin:-4px 0 10px 0">{escape(str(r["Test used"]))} · effect size '
        f'{escape(str(r["Effect size | A (primary)"]))}</div>'
        f'<div class="sp-stats"><div><div class="sp-stat-k">Effect · A</div>'
        f'<div class="sp-stat-v">{r["Effect value | A (primary)"]:.3f}</div></div>'
        f'<div><div class="sp-stat-k">Holm p · A</div><div class="sp-stat-v" style="color:{TEAL if sig else TEXT_2}">'
        f'{escape(fmt_p(pa))}</div></div>'
        f'<div><div class="sp-stat-k">Holm p · B</div><div class="sp-stat-v muted">{escape(fmt_p(pb))}</div></div>'
        f'</div></div>')
st.html(f'<div class="sp-findings">{"".join(ev)}</div>')
with st.expander("Sensitivity table (notebook table 36)", icon=":material/table_view:"):
    s = sens.copy()
    s["Same decision (robust)"] = s["Same decision (robust)"].map({True: "✔ robust", False: "✘ changes"})
    show_table(s, "36_sensitivity_trackB")

# ---- 4. The G3 = 0 records ----------------------------------------------------------------------
st.html('<div style="height:8px"></div>')
design.section("4 · " + zero_key, "Why some conclusions are reported as conditional.")
callout(inline(" ".join(secs[zero_key].split())), "warn", "exposure_zero")

# ---- 5. Limitations -----------------------------------------------------------------------------
design.section("5 · " + lim_key, "What the data and methods can and cannot support.")
bullets = [b.strip()[2:] for b in secs[lim_key].splitlines() if b.strip().startswith("* ")]
LIM_ICONS = ["account_tree", "groups", "help", "content_cut", "scatter_plot", "casino", "rule"]
items = [f'<div class="sp-take">{design.icon(LIM_ICONS[i % len(LIM_ICONS)], AMBER if i < 3 else BLUE)}'
         f'<div class="sp-take-d" style="margin:0;color:#CBD5E1">{inline(b)}</div></div>' for i, b in enumerate(bullets)]
half = (len(items) + 1) // 2
c1, c2 = st.columns(2, gap="medium")
c1.html(f'<div class="sp-takeaways">{"".join(items[:half])}</div>')
c2.html(f'<div class="sp-takeaways">{"".join(items[half:])}</div>')

# ---- 6. Practical interpretation ----------------------------------------------------------------
st.html('<div style="height:8px"></div>')
design.section("6 · How to read these results", "A guide to the strength labels used above.")
with card("concl-read"):
    st.html(
        '<div class="sp-takeaways">'
        f'<div class="sp-take">{design.icon("verified", TEAL)}<div><div class="sp-take-t">Strong / robust</div>'
        '<div class="sp-take-d">The association holds in Track A and keeps the same decision when the G3 = 0 records '
        'are removed (Track B).</div></div></div>'
        f'<div class="sp-take">{design.icon("warning", AMBER)}<div><div class="sp-take-t">Conditional</div>'
        '<div class="sp-take-d">The conclusion depends on how the G3 = 0 records are treated, or cannot be read as an '
        'effect of the variable.</div></div></div>'
        f'<div class="sp-take">{design.icon("info", BLUE)}<div><div class="sp-take-t">Weak / modest</div>'
        '<div class="sp-take-d">Small or borderline associations; exploratory results are unadjusted.</div></div></div>'
        f'<div class="sp-take">{design.icon("block", ROSE)}<div><div class="sp-take-t">Associations only</div>'
        '<div class="sp-take-d">The data are observational: none of these results is a causal effect.</div></div></div>'
        '</div>')

with st.expander("Original notebook text (Section 10, unformatted)", icon=":material/menu_book:"):
    st.markdown(body.replace("$", r"\$"))
