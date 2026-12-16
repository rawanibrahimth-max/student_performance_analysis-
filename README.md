# Student Performance Analysis

**Discovering the factors associated with academic success.**
An analytical (descriptive and inferential, not predictive) study of the UCI *Student Performance* dataset
(Mathematics course, 395 students × 33 variables, two Portuguese secondary schools), delivered as a
reproducible Jupyter Notebook and an interactive Streamlit dashboard.

> The data are observational: every result is an **association**, never a causal effect.

---

## Quick start (Windows)

| I want to… | Do this |
|---|---|
| Open the interactive dashboard | Double-click **`RUN_PROJECT.bat`**, which opens http://localhost:8501 |
| Open the analysis notebook | Double-click **`RUN_NOTEBOOK.bat`**, which opens Jupyter Lab in the project folder |
| Set up on a new computer | Install Python 3.12, then double-click **`scripts\setup_env.bat`** |

Full instructions: [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md).

---

## Key results (Track A, all 395 students)

| Topic | Result |
|---|---|
| Pass rate (`G3 ≥ 10`) | 67.1% |
| Records with `G3 = 0` | 38 (9.6%), kept in the primary analysis and removed only in the Track B sensitivity analysis |
| Primary hypothesis tests | 2 of 8 significant after Holm correction: previous failures (Hedges g = −0.93) and parental education (ρ = 0.22) |
| Robustness | 5 of 8 primary decisions unchanged without the `G3 = 0` records |
| Feature selection | 11 variables selected by the consensus rule (top 10 in ≥ 2 of 3 criteria); stable core of 8: `failures`, `Mjob`, `age`, `Medu`, `Fedu`, `goout`, `schoolsup`, `Dalc` |
| PCA | 2 components retained (32.7% of variance), KMO = 0.62 |

The full conclusions and limitations are in notebook Section 10 and on the dashboard's **Conclusions** page.

---

## Project structure

```
Student Performance/
├── README.md                                  ← this file
├── RUN_PROJECT.bat                            ← start the Streamlit dashboard (double-click)
├── RUN_NOTEBOOK.bat                           ← open Jupyter Lab from the project folder (double-click)
├── requirements.txt                           ← full environment (includes the two files below)
├── requirements_v2.txt                        ← exact versions for the v2 notebook (pip freeze)
├── requirements_app.txt                       ← Streamlit dashboard packages
├── .gitignore
│
├── StudentPerformance_UCI_Analysis_v2.ipynb   ← MAIN analysis notebook (final version)
├── StudentPerformance_UCI_Analysis.ipynb      ← original first version (kept for reference)
│
├── student/                                   ← raw UCI data (never modified)
│   ├── student-mat.csv                        ← Mathematics course: the analysed dataset
│   ├── student-por.csv                        ← Portuguese course: diagnostic only
│   ├── student.txt                            ← UCI variable documentation
│   └── student-merge.R                        ← UCI merge script (reference)
│
├── outcomes_v2/                               ← every output of the v2 notebook
│   ├── tables/      (46 CSV)                  ← results tables; 99_figure_index.csv lists all figures
│   ├── figures/     (28 PNG)
│   └── processed/   (2 CSV)                   ← cleaned data and engineered features
│
├── project_outputs/                           ← outputs of the original notebook (kept for reference)
│
├── streamlit_app/                             ← the dashboard (reads outcomes_v2/, never writes)
│   ├── app.py                                 ← entry point, navigation and sidebar
│   ├── core.py                                ← read-only data access and shared helpers
│   ├── design.py                              ← dark design system (colours, cards, chart theme)
│   └── views/                                 ← one file per page (9 pages)
├── .streamlit/config.toml                     ← dashboard theme; serves on localhost only
│
├── docs/
│   └── USER_GUIDE.md                          ← how to run the notebook and use the dashboard
└── scripts/
    ├── setup_env.bat                          ← create .venv and install requirements
    └── make_portable_package.ps1              ← build a zip of the project without .venv
```

**Why the analysis files sit at the top level:** the notebook reads `student/` and writes `outcomes_v2/`
relative to the folder it is run from, and `outcomes_v2/tables/99_figure_index.csv` stores figure paths
such as `outcomes_v2/figures/…`. Keep these names and locations unchanged, or the notebook and the
dashboard will not find their files.

---

## Dashboard features

A dark analytics dashboard with nine pages. A sidebar switch selects the data view: **Track A** (primary,
n = 395) or **Track B** (sensitivity, `G3 > 0`, n = 357). The selection is kept while you move between pages.

| Page | Contents |
|---|---|
| Home | Objective, key figures, research findings, G3 distribution |
| Data & quality | Data dictionary (searchable), validation checks, the `G3 = 0` investigation, wrangling and feature log |
| Explore the data | Filters, grade by factor, two-factor heatmaps, grades over time, correlations, notebook figures |
| Feature selection | Three criteria, voting map, type-specific screening, final decisions |
| Probability | P1–P7 with confidence intervals, joint-probability heatmaps, Bayes check against direct counts |
| Hypothesis tests | Holm-adjusted p-values, test-by-test results, filterable table of all tests, Track A vs B sensitivity |
| PCA | Scree plot and retention, loadings, bootstrap stability, coding variants, relation to grades (always Track A) |
| Conclusions | Report-style findings by research question, statistical evidence, limitations |
| Tables & figures | Search, preview and download every saved table (CSV) and figure (PNG) |

Every number shown comes from the files in `outcomes_v2/` or from the notebook's own text; the dashboard
never re-runs the analysis.

---

## Requirements

* Windows 10/11 (the `.bat` launchers are Windows-only; the Python code itself is cross-platform)
* Python **3.12** (64-bit), tested with 3.12.6
* About 900 MB of disk space for the virtual environment
* A short project path (under about 85 characters, e.g. on the Desktop or `C:\StudentPerformance`), because
  some package files sit deep inside `.venv` and Windows limits paths to 260 characters by default
* Packages: `requirements.txt` (pandas, numpy, scipy, matplotlib, seaborn, scikit-learn, statsmodels,
  Jupyter, Streamlit, Altair, pyarrow, with exact versions)

The `.venv` folder is **not** part of the project package. Recreate it on any computer with
`scripts\setup_env.bat`, or manually:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## Analysis design (summary)

* **Primary analysis, Track A:** all 395 students, grades as recorded. **Sensitivity, Track B:** excludes
  the 38 students with `G3 = 0`; it is used to judge robustness and never drives a conclusion.
* **Pass:** `G3 ≥ 10` (0–20 scale). **Significance:** α = 0.05 with Holm correction over 8 pre-specified
  primary tests; all other tests are exploratory. Effect sizes are reported with every test.
* **Notebook sections:**
  0. Introduction
  1. Setup
  2. Loading and validation
  3. Wrangling
  4. Feature engineering
  5. EDA
  6. Feature selection
  7. Probability
  8. Hypothesis testing
  9. PCA
  10. Conclusions
  11. Integrity checks

Dataset source: P. Cortez and A. Silva, *Using Data Mining to Predict Secondary School Student Performance*
(2008), UCI Machine Learning Repository.
