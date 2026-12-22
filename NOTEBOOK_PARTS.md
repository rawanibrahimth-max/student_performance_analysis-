# Notebook parts (team split)

The full analysis is `StudentPerformance_UCI_Analysis_v2.ipynb`. For the team, it is split into seven
notebooks that each run on their own. Each one starts with the shared setup in `common.py` (Section 1 of
the full notebook, unchanged) and writes its outputs to `outcomes_parts/<part>/`, never to `outcomes_v2/`.

| # | Notebook | Member | Full-notebook sections |
|---|---|---|---|
| 01 | `01_Data_Validation_Quality.ipynb` | Nour | 0, 1, 2, 3 (validation and all data wrangling) |
| 02 | `02_Features_EDA.ipynb` | Youssef Farag | 4 (feature engineering), 5 (all EDA) |
| 03 | `03_Probability.ipynb` | Rawan | 7 |
| 04 | `04_PCA_Part1.ipynb` | Yehia | 9 (design, adequacy, retention, validation, scree plot) |
| 05 | `05_PCA_Part2.ipynb` | Youssef Amr | 9 (loadings, bootstrap stability, variants, supplementary variables, plots) |
| 06 | `06_Hypothesis_Testing.ipynb` | Ali | 8 |
| 07 | `07_Feature_Selection_Conclusion.ipynb` | Zeina | 6, 10, 11 |

**Run a part on Google Colab:** open the notebook in Colab, run the first code cell and choose `colab_files.zip`
(it holds `common.py` and `student/`), then **Runtime → Run all**. If the repository is public, you can instead put its
link in `REPO_URL` in that cell. The notebooks also run locally from this folder.

All random steps use `SEED = 42`, so every part reproduces the numbers of the full notebook.
