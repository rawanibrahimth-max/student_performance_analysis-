# User Guide

This guide explains how to set up the project, open the analysis notebook, and use the Streamlit dashboard.
For an overview of the project and its results, see the [README](../README.md).

All commands below are run **from the project folder** (the folder that contains `RUN_PROJECT.bat`).

---

## 1. First-time setup (new computer)

You only need this once per computer. The `.venv` folder is never copied between computers; it is recreated.

1. Install **Python 3.12 (64-bit)** from https://www.python.org/downloads/ and keep the
   *"py launcher"* option ticked during installation.
2. Copy or unzip the project folder to a **short path**, for example `C:\Users\<you>\Desktop\Student Performance`
   or `C:\StudentPerformance`. Spaces are fine, but keep the folder path under about 85 characters: some
   JupyterLab files sit deep inside `.venv`, and Windows refuses paths longer than 260 characters unless
   long-path support is enabled. The setup script checks this and stops with instructions if needed.
3. Double-click **`scripts\setup_env.bat`**. It:
   * finds Python 3.12,
   * creates `.venv` inside the project folder,
   * installs every package from `requirements.txt` (this takes a few minutes and needs internet),
   * checks that the notebook and dashboard packages import correctly.

Manual alternative (PowerShell, in the project folder):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## 2. Running the dashboard (Streamlit GUI)

### Start

Double-click **`RUN_PROJECT.bat`**. A console window opens, the launcher checks the environment, and your
browser opens **http://localhost:8501** after a few seconds.

| What the launcher checks | Message if it fails |
|---|---|
| `.venv` exists | asks you to run `scripts\setup_env.bat` |
| Streamlit, Altair and pandas are installed in `.venv` | asks you to run `scripts\setup_env.bat` |
| `streamlit_app\app.py` and `outcomes_v2\tables\` exist | tells you which project files are missing |
| Port 8501 is free | if the dashboard is already running, it just opens the browser |

Manual alternative:

```powershell
.venv\Scripts\python.exe -m streamlit run streamlit_app\app.py --server.port 8501
```

### Stop

Close the console window, or press **Ctrl + C** in it. Closing the browser tab alone does not stop the server.

### Using the dashboard

* **Navigation:** the left sidebar lists the nine pages in three groups:
  * **Overview:** Home, Data & quality
  * **Analysis:** Explore the data, Feature selection, Probability, Hypothesis tests, PCA
  * **Report:** Conclusions, Tables & figures
* **Data view:** the switch at the bottom of the sidebar selects the student sample.
  * **Track A · Primary (n = 395):** all students as recorded. All conclusions come from this view.
  * **Track B · Sensitivity (n = 357):** excludes the 38 students with `G3 = 0`. An amber banner reminds you
    that this view is for checking robustness only.

  The choice is kept while you move between pages. Reloading the browser page resets it to Track A.
  The PCA page always uses Track A, as in the notebook.
* **Charts:** hover any bar, point or cell for exact values.
* **Tabs and filters:** most pages have tabs across the top and filter controls inside cards. Filters only
  change what is displayed; they never change a saved result.
* **Notebook interpretation:** expanders with a book icon show the notebook's own interpretation text.
* **Downloads:** every table has a *Download CSV* button. The **Tables & figures** page lets you search,
  preview and download all 46 tables and 28 figures.

### Troubleshooting

| Problem | Fix |
|---|---|
| "Virtual environment not found" | Run `scripts\setup_env.bat` |
| Browser does not open | Open http://localhost:8501 manually |
| "Port 8501 is already in use" by another program | Close that program, or run the manual command with `--server.port 8502` |
| "The analysis outputs were not found" on the page | `outcomes_v2/` is missing or incomplete; restore it, or re-run the v2 notebook (section 3) |
| The page looks unstyled | Start the app from the project folder (the launcher does this) so `.streamlit/config.toml` is used |

---

## 3. Running the Jupyter Notebook

### Open

Double-click **`RUN_NOTEBOOK.bat`**. It starts Jupyter Lab **with the project folder as its root** and opens
`StudentPerformance_UCI_Analysis_v2.ipynb`. This matters: the notebook finds its data and output folders
relative to the folder it runs in:

| Notebook setting | Resolves to |
|---|---|
| `PROJECT_DIR = Path.cwd()` | the project folder |
| `DATA_DIR = PROJECT_DIR / "student"` | `student/` (raw data, read only) |
| `OUT = PROJECT_DIR / "outcomes_v2"` | `outcomes_v2/` (tables, figures, processed data) |

The kernel is the project's `.venv` (shown as **Python 3 (ipykernel)**).

Manual alternative:

```powershell
.venv\Scripts\python.exe -m jupyter lab StudentPerformance_UCI_Analysis_v2.ipynb
```

If you use VS Code instead, open the **project folder** (not a sub-folder), open the notebook, and select
the interpreter `.venv\Scripts\python.exe` as the kernel.

### Read only, or re-run?

* **To read the analysis**, just open the notebook. All outputs are already saved in it. Nothing runs
  until you execute a cell.
* **To re-run it**, use *Run → Run All Cells*. This **overwrites the files in `outcomes_v2/`**, and the
  dashboard reads those files. Copy `outcomes_v2/` somewhere safe first if you want to keep the current
  version. A full run takes a few minutes; Section 11 ends with integrity checks confirming that the raw
  data were not modified and that every output was written.
* Do not rename or move `student/`, `outcomes_v2/` or the notebook, or the relative paths will break.

### Which notebook?

| Notebook | Status |
|---|---|
| `StudentPerformance_UCI_Analysis_v2.ipynb` | **Main, final analysis.** The dashboard and the README are based on it. |
| `StudentPerformance_UCI_Analysis.ipynb` | Original first version, kept unchanged for reference. Its outputs are in `project_outputs/`. It looks for `student-mat.csv` in the current folder, `data/raw/` or `data/`, not in `student/`, so it is meant to be read, not re-run, in this layout. |

---

## 4. Sharing the project

To create a zip for another computer **without** the 800+ MB `.venv` folder:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\make_portable_package.ps1
```

The zip is written next to the project folder (for example `..\StudentPerformance_portable_20261207.zip`).
It contains the notebooks, data, outputs, dashboard, launchers and docs. On the other computer, unzip it
and follow section 1.
