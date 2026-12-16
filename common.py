"""Shared setup for the seven part notebooks (01_ ... 07_).

Everything here is copied unchanged from the full notebook StudentPerformance_UCI_Analysis_v2.ipynb:
Section 1 (imports, pre-specified settings, helpers) plus the few definitions that later parts reuse
(data dictionary, rank_biserial / cramers_v, engineer_features, epsilon_squared_kw, PCA variable sets).
No analysis setting is changed.

The only difference from the full notebook: each part writes its own outputs to
outcomes_parts/<part name>/ so that running a part never overwrites the official results in outcomes_v2/.

Usage (first code cell of every part notebook, run from the project/repository folder):
    import common; common.init_part("03_probability")
    from common import *
"""
import sys, platform, warnings, hashlib, itertools
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
import statsmodels
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.optimize import linear_sum_assignment
from statsmodels.stats.proportion import proportion_confint
from statsmodels.stats.multitest import multipletests
from statsmodels.nonparametric.smoothers_lowess import lowess
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, f_regression, mutual_info_regression
from IPython.display import display

warnings.filterwarnings("default")      # warnings stay visible, except two named library-internal notices below
warnings.filterwarnings("ignore", message="vert: bool was deprecated")
warnings.filterwarnings("ignore", message="The set_bad function will be deprecated")
pd.set_option("display.max_columns", 80)
pd.set_option("display.max_rows", 120)
pd.set_option("display.width", 220)
pd.set_option("display.float_format", lambda v: f"{v:,.4f}")

# ---- Pre-specified analysis settings (identical to Section 1 of the full notebook) -----------
SEED = 42
ALPHA = 0.05
PASS_MARK = 10                                   # pass = G3 >= 10 on the 0-20 scale
ABS_BINS, ABS_LABELS = [-1, 0, 5, np.inf], ["None (0)", "Low (1–5)", "High (≥6)"]
FAIL_BINS, FAIL_LABELS = [-1, 0, 1, np.inf], ["0", "1", "2+"]
STUDY_LABELS = {1: "<2 h", 2: "2–5 h", 3: "5–10 h", 4: ">10 h"}
MIN_CELL = 10                                    # groups/cells with fewer students are flagged or suppressed
N_PERM_PA = 1000                                 # permutations for PCA parallel analysis
N_BOOT = 1000                                    # bootstrap resamples (PCA stability)
N_PERM_TEST = 5000                               # permutations for permutation p-values
N_MI_SEEDS = 10                                  # mutual information is averaged over this many random seeds
K_SELECT = 10                                    # k for SelectKBest rankings (Section 6)
RUN_PORTUGUESE_DIAGNOSTIC = True                 # diagnostic only; never merged for analysis
TRACK_A, TRACK_B = "Track A (primary, as recorded)", "Track B (sensitivity, G3 > 0)"

rng = np.random.default_rng(SEED)
np.random.seed(SEED)

# ---- Paths ------------------------------------------------------------------------------------
PROJECT_DIR = Path.cwd().resolve()
DATA_DIR = PROJECT_DIR / "student"
LEGACY_OUT = PROJECT_DIR / "project_outputs"     # earlier outputs: must never be written to
MAT_PATH, POR_PATH = DATA_DIR / "student-mat.csv", DATA_DIR / "student-por.csv"
EXPECTED_SHA256 = "e47f9ee225e1ee6e69b7564e6dac7123e80b8486677fe111f351964cef5dec80"   # official UCI student-mat.csv
if not MAT_PATH.exists():
    raise FileNotFoundError(f"student/student-mat.csv not found under {PROJECT_DIR}. "
                            "Open the notebook from the repository folder (the one that contains common.py and student/).")

OUT = FIG_DIR = TAB_DIR = PROC_DIR = None        # set by init_part()
PART = None


def init_part(part_name):
    """Send this part's figures/tables to outcomes_parts/<part_name>/ (never to the official outcomes_v2/)."""
    global OUT, FIG_DIR, TAB_DIR, PROC_DIR, PART
    PART = part_name
    OUT = PROJECT_DIR / "outcomes_parts" / part_name
    assert OUT != LEGACY_OUT and LEGACY_OUT not in OUT.parents
    FIG_DIR, TAB_DIR, PROC_DIR = OUT / "figures", OUT / "tables", OUT / "processed"
    for d in (FIG_DIR, TAB_DIR, PROC_DIR):
        d.mkdir(parents=True, exist_ok=True)
    print("Python", platform.python_version(), "|", " | ".join(f"{m.__name__} {m.__version__}" for m in (pd, np, scipy, sklearn, statsmodels, matplotlib, sns)))
    print("Data folder:", rel(DATA_DIR), "| this part's output folder:", rel(OUT))


sns.set_theme(style="whitegrid", context="notebook", palette="colorblind")
plt.rcParams.update({"figure.dpi": 100, "savefig.dpi": 300, "axes.titleweight": "bold", "axes.titlesize": 12})


# ---- Helpers (Section 1) --------------------------------------------------------------------------
def rel(path):
    """Project-relative path with forward slashes (same output on Windows, macOS and Linux)."""
    return Path(path).resolve().relative_to(PROJECT_DIR).as_posix()


FIG_REGISTRY, TABLE_REGISTRY = [], []


def save_fig(fig, title, analysis):
    """Save a figure with an auto-number, register it for the figure index, display it, then close it."""
    n = len(FIG_REGISTRY) + 1
    slug = "".join(ch if ch.isalnum() else "_" for ch in title.lower())[:55].strip("_")
    path = FIG_DIR / f"fig_{n:02d}_{slug}.png"
    fig.savefig(path, bbox_inches="tight")
    FIG_REGISTRY.append({"Figure": n, "Title": title, "Analysis": analysis, "File": rel(path)})
    plt.show()
    plt.close(fig)


def save_table(df_, name, index=True):
    """Save a table as CSV in this part's tables folder and register it."""
    path = TAB_DIR / f"{name}.csv"
    df_.to_csv(path, index=index)
    TABLE_REGISTRY.append(rel(path))


def get_tracks(d):
    """Track A (primary) = all rows as recorded; Track B (sensitivity) = rows with G3 > 0."""
    return {TRACK_A: d, TRACK_B: d[d["G3"] > 0]}


def track_long(d):
    """Both tracks stacked, for side-by-side plots (Track B rows appear in both)."""
    a = d.assign(Track=f"A: primary (n={len(d)})")
    bsub = d[d["G3"] > 0]
    b = bsub.assign(Track=f"B: sensitivity, G3>0 (n={len(bsub)})")
    return pd.concat([a, b], ignore_index=True)


def mean_ci(x, B=2000, seed=SEED):
    """Mean with bootstrap percentile 95% CI."""
    x = np.asarray(x, float)
    r = np.random.default_rng(seed)
    bm = r.choice(x, size=(B, len(x)), replace=True).mean(axis=1)
    lo, hi = np.percentile(bm, [2.5, 97.5])
    return x.mean(), lo, hi


def yn(series):
    """Map yes/no strings to 1/0."""
    return series.astype(str).map({"yes": 1, "no": 0}).astype(int)


# ---- Section 2: official variable documentation (UCI student.txt) --------------------------------
DICTIONARY = [
 ("school","Student's school (GP = Gabriel Pereira, MS = Mousinho da Silveira)","binary","Demographic/context"),
 ("sex","Student's sex (F/M)","binary","Demographic/context"),
 ("age","Student's age (documented 15–22)","numeric","Demographic/context"),
 ("address","Home address type (U urban / R rural)","binary","Demographic/context"),
 ("famsize","Family size (LE3 ≤ 3 / GT3 > 3)","binary","Family background"),
 ("Pstatus","Parents' cohabitation status (T together / A apart)","binary","Family background"),
 ("Medu","Mother's education (0 none, 1 primary 4th grade, 2 5th–9th grade, 3 secondary, 4 higher)","ordinal","Family background"),
 ("Fedu","Father's education (same 0–4 scale)","ordinal","Family background"),
 ("Mjob","Mother's job (teacher, health, services, at_home, other)","nominal","Family background"),
 ("Fjob","Father's job (teacher, health, services, at_home, other)","nominal","Family background"),
 ("reason","Reason to choose this school (home, reputation, course, other)","nominal","Demographic/context"),
 ("guardian","Student's guardian (mother, father, other)","nominal","Family background"),
 ("traveltime","Home-to-school travel time (1 <15 min, 2 15–30, 3 30–60, 4 >60 min)","ordinal","Demographic/context"),
 ("studytime","Weekly study time (1 <2 h, 2 2–5 h, 3 5–10 h, 4 >10 h)","ordinal","Academic behaviour"),
 ("failures","Number of past class failures (documented 'n if 1≤n<3 else 4'; observed 0–3)","count/ordinal","Academic behaviour"),
 ("schoolsup","Extra educational support from school","binary","Support/resources"),
 ("famsup","Family educational support","binary","Support/resources"),
 ("paid","Extra paid classes within the course subject","binary","Support/resources"),
 ("activities","Extra-curricular activities","binary","Lifestyle/wellbeing"),
 ("nursery","Attended nursery school","binary","Family background"),
 ("higher","Wants to take higher education","binary","Academic behaviour"),
 ("internet","Internet access at home","binary","Support/resources"),
 ("romantic","In a romantic relationship","binary","Lifestyle/wellbeing"),
 ("famrel","Quality of family relationships (1 very bad – 5 excellent)","ordinal","Lifestyle/wellbeing"),
 ("freetime","Free time after school (1 very low – 5 very high)","ordinal","Lifestyle/wellbeing"),
 ("goout","Going out with friends (1 very low – 5 very high)","ordinal","Lifestyle/wellbeing"),
 ("Dalc","Workday alcohol consumption (1 very low – 5 very high)","ordinal","Lifestyle/wellbeing"),
 ("Walc","Weekend alcohol consumption (1 very low – 5 very high)","ordinal","Lifestyle/wellbeing"),
 ("health","Current health status (1 very bad – 5 very good)","ordinal","Lifestyle/wellbeing"),
 ("absences","Number of school absences (documented 0–93)","count","Academic behaviour"),
 ("G1","First-period grade (0–20)","grade","Prior grade"),
 ("G2","Second-period grade (0–20)","grade","Prior grade"),
 ("G3","Final grade (0–20); the outcome","grade","Outcome"),
]
data_dict = pd.DataFrame(DICTIONARY, columns=["Column", "Meaning (UCI documentation)", "Type", "Role"]).set_index("Column")
EXPECTED_COLS = [c for c, *_ in DICTIONARY]

# ---- Section 3: column types ----------------------------------------------------------------------
BINARY_YN = ["schoolsup", "famsup", "paid", "activities", "nursery", "higher", "internet", "romantic"]
NOMINAL = ["school", "sex", "address", "famsize", "Pstatus", "Mjob", "Fjob", "reason", "guardian"]


# ---- Section 3.1: effect sizes reused by Sections 6 and 8 --------------------------------------------
def rank_biserial(a, b):
    """r_rb = 2U/(n1 n2) - 1 ; positive means values in `a` tend to be larger than in `b`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    U = stats.mannwhitneyu(a, b, alternative="two-sided").statistic
    return 2 * U / (len(a) * len(b)) - 1


def cramers_v(table):
    """Cramér's V (no bias correction) from a contingency table."""
    chi2 = stats.chi2_contingency(table, correction=False)[0]
    n = np.asarray(table).sum()
    return np.sqrt(chi2 / (n * (min(np.asarray(table).shape) - 1)))


# ---- Section 4: feature engineering (identical to the full notebook) --------------------------------
OUTCOME_DERIVED = {"G3", "pass_fail", "g3_zero_flag", "delta_G3_G2", "delta_G3_G1", "trend_group", "grade_mean_all"}


def engineer_features(d):
    """Add the pre-specified engineered columns to a copy of the cleaned dataset (the only place they are created)."""
    out = d.copy()
    assert (out["g3_zero_flag"] == (out["G3"] == 0).astype(int)).all(), "g3_zero_flag inconsistent with G3"
    out["pass_fail"] = (out["G3"] >= PASS_MARK).astype(int)
    out["study_category"] = pd.Categorical(out["studytime"].map(STUDY_LABELS), categories=list(STUDY_LABELS.values()), ordered=True)
    out["absence_category"] = pd.cut(out["absences"], bins=ABS_BINS, labels=ABS_LABELS)
    out["high_absence_median"] = (out["absences"] > out["absences"].median()).astype(int)
    out["failure_group"] = pd.cut(out["failures"], bins=FAIL_BINS, labels=FAIL_LABELS)
    out["parent_edu_mean"] = (out["Medu"] + out["Fedu"]) / 2
    out["parent_edu_max"] = np.maximum(out["Medu"], out["Fedu"])
    out["delta_G2_G1"] = out["G2"] - out["G1"]
    out["delta_G3_G2"] = out["G3"] - out["G2"]
    out["delta_G3_G1"] = out["G3"] - out["G1"]
    out["trend_group"] = np.select([out["delta_G3_G1"] < 0, out["delta_G3_G1"] == 0, out["delta_G3_G1"] > 0],
                                   ["declined", "unchanged", "improved"], default="unknown")
    out["grade_mean_all"] = out[["G1", "G2", "G3"]].mean(axis=1)
    out["absences_log1p"] = np.log1p(out["absences"])
    for c in BINARY_YN:
        out[f"{c}_bin"] = yn(out[c])
    return out


# ---- Constants defined in Sections 5, 6 and reused later --------------------------------------------
GRADES = ["G1", "G2", "G3"]
SUPPORT = ["schoolsup", "famsup", "paid", "internet"]
FORBIDDEN = {"G1", "G2"} | OUTCOME_DERIVED
PCA_V1 = ["studytime", "absences", "failures", "goout", "freetime", "Dalc", "Walc", "schoolsup", "famsup", "internet", "activities"]
PCA_V2 = PCA_V1 + ["traveltime", "famrel", "health", "paid", "higher"]


def epsilon_squared_kw(H, n):
    """Kruskal–Wallis epsilon squared: H (n + 1) / (n^2 - 1)."""
    return H * (n + 1) / (n ** 2 - 1)


# ---- Data loaders: reproduce Sections 2–4 of the full notebook without re-printing them ---------------
def load_raw():
    """Section 2: read student-mat.csv after checking it is the official UCI file. Returns raw, por_raw, RAW_FINGERPRINT."""
    assert hashlib.sha256(MAT_PATH.read_bytes()).hexdigest() == EXPECTED_SHA256, "student-mat.csv differs from the official UCI file"
    raw = pd.read_csv(MAT_PATH, sep=";")
    assert list(raw.columns) == EXPECTED_COLS, "Column names/order differ from the documented schema"
    por_raw = pd.read_csv(POR_PATH, sep=";") if POR_PATH.exists() else None
    return raw, por_raw, int(pd.util.hash_pandas_object(raw, index=True).sum())


def load_clean(raw):
    """Section 3: categorical types + the two quality flags (absences_iqr_flag, g3_zero_flag). No value is changed."""
    df = raw.copy()
    for c in BINARY_YN + NOMINAL:
        df[c] = df[c].astype("category")
    q1, q3 = df["absences"].quantile([0.25, 0.75])
    df["absences_iqr_flag"] = (df["absences"] > q3 + 1.5 * (q3 - q1)).astype(int)
    df["g3_zero_flag"] = (df["G3"] == 0).astype(int)
    return df


def load_features():
    """Sections 2–4 in one call: the table `fe` that every analysis section uses."""
    raw, _, _ = load_raw()
    fe = engineer_features(load_clean(raw))
    assert len(fe) == 395 and int(fe.g3_zero_flag.sum()) == 38 and int(fe.pass_fail.sum()) == 265
    return fe
