# Research log

One entry per work session: what you did, what failed, what you decided and why.
This feeds the methodology chapter of the dissertation.

## 2026-10-13

- Project folder created with the starter baseline notebook.
- Created `.venv` with Python 3.13.2 (system default `python` is 3.10, below the 3.11 minimum) and installed `requirements.txt`. Key versions: scikit-learn 1.9.1, pandas 3.0.6, numpy 2.5.4, fairlearn 0.15.0, shap 0.53.0, lime 0.2.0.1, evidently 0.7.23.
- Ran `notebooks/01_baseline_model.ipynb` end to end with no errors. German Credit from OpenML: 1,000 rows, 20 attributes, 700 good / 300 bad. Split 800 train / 200 test, stratified, `random_state=42`.
- Logistic regression baseline on the test set (n=200):

  | Class | Precision | Recall | F1 | Support |
  |---|---|---|---|---|
  | bad | 0.51 | 0.45 | 0.48 | 60 |
  | good | 0.78 | 0.81 | 0.79 | 140 |

  Accuracy 0.70, macro F1 0.64.
- Observation: accuracy 0.70 is the same as always predicting "good" (140/200), so accuracy is not a useful headline metric here. The model catches only 45% of bad-credit applicants. Report per-class recall and macro F1 instead.

### Phase 1 complete: baseline models

- Added a random forest (300 trees, `random_state=42`) and a majority-class baseline (`DummyClassifier`, always predicts "good") next to the logistic regression. All three share the same preprocessing pipeline (one-hot encoding for categorical columns, standard scaling for numeric columns).
- Compared them with 5-fold stratified cross-validation on the 800 training rows (shuffled, `random_state=42`). Mean ± standard deviation over the folds:

  | Model | Accuracy | Macro F1 | Recall (bad) |
  |---|---|---|---|
  | Majority baseline | 0.700 ± 0.000 | 0.412 ± 0.000 | 0.000 ± 0.000 |
  | Logistic regression | 0.760 ± 0.059 | 0.696 ± 0.075 | 0.504 ± 0.101 |
  | Random forest | 0.765 ± 0.043 | 0.670 ± 0.062 | 0.383 ± 0.088 |

- Held-out test set (200 rows, 60 bad), after fitting on all 800 training rows:

  | Model | Accuracy | Macro F1 | Recall (bad) |
  |---|---|---|---|
  | Majority baseline | 0.700 | 0.412 | 0.000 |
  | Logistic regression | 0.705 | 0.636 | 0.450 |
  | Random forest | 0.755 | 0.675 | 0.433 |

- Why accuracy alone is misleading here: 70% of applicants are "good", so a model that always says "good" scores 0.70 accuracy while catching none of the bad-credit applicants. On accuracy the two real models look only 6 to 7 points better than that baseline in cross-validation, and the logistic regression is level with it on the test set (0.705 vs 0.700). Macro F1 (0.41 for the baseline vs 0.67 to 0.70) and recall on "bad" (0 vs 0.38 to 0.50) show the real difference.
- The two models trade off differently. In cross-validation the random forest has the same accuracy as logistic regression but lower recall on "bad" (0.38 vs 0.50): it approves more applicants who turn out to be bad risks. For a lender, a missed bad risk is usually the costlier error (the dataset's own documentation gives a 5:1 cost matrix; check this before citing it).
- The differences between the two real models are within one fold standard deviation, so neither is clearly better. The test set ranks them the other way round on macro F1 (forest 0.675, logistic 0.636), which is consistent with noise on 200 rows.
- Both models still miss about half of the bad-credit applicants. No class weighting or threshold tuning was applied; this is a deliberate plain baseline for the audit to examine.
- Saved both fitted pipelines to `results/models/logistic_regression.joblib` (8 KB) and `results/models/random_forest.joblib` (8.9 MB). They are git-ignored; re-run notebook 01 to recreate them. A reload check confirmed the saved forest gives identical test predictions.
- Decision: keep the test set untouched for model comparison and use it only for the final check and for the Phase 2 audit checks.
