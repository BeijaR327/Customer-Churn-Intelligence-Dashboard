# Customer Retention & Revenue Intelligence
**Beija Richardson | Independent portfolio extension of ABC Corporation customer attrition study**

## Executive summary

The source dataset contains 10,127 credit-card accounts, 1,627 observed attritions (16.1%). The v2 analysis compares three classifiers using a stratified 60/20/20 train/validation/test split. Gradient boosting is chosen by validation average precision; the operating threshold (0.365) maximizes validation F1. All final metrics below are calculated on the untouched 2,026-record test set.

| Metric | Held-out result |
|---|---:|
| ROC-AUC | 0.990 |
| Average precision | 0.955 |
| Precision | 89.3% |
| Recall | 87.4% |
| F1 | 0.884 |
| Brier score | 0.029 |
| Top 10% capture | 61.3% (200 of 326 observed churners) |
| Top 10% lift | 6.12x |

Transaction count, transaction amount and revolving balance are the strongest predictors by held-out permutation importance. This supports testing activity-based retention outreach. These are associations, not causal findings. The original report's scores and methodology are retained in `original/`; v2 scores are a separate experiment, not a directly comparable improvement claim.

## Explore
Open `dashboard.html` in a desktop browser after extracting the ZIP. No server, network access or credentials are required. Filter the retrospective queue by card category and outreach capacity, compare validation models and inspect held-out reliability. The season-ticket campaign scenario uses editable hypothetical inputs, not real NBA data or measured campaign effects.

## Reproduce (Python 3.11+)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/train.py
python src/build_dashboard.py
python src/check_outputs.py
```
The held-out scores, segments and evaluation tables can be imported into Tableau or Power BI. No native Tableau workbook is included. SQL views can be explored with any SQLite client.

## Contents
- `original/`: original supplied repository, including academic report and historical application. The original modeling notebook is only a markdown stub. The original training script and dashboard are kept for archival purposes, not relied on for v2 results.
- `src/train.py`: split, preprocessing, comparison, threshold selection, evaluation, SQL export.
- `src/build_dashboard.py` and template: generate the offline dashboard from scored test data.
- `sql/views.sql`: cohort summaries and pseudonymous outreach queue.
- `outputs/metrics.json`: quality checks, split counts, metrics, calibration diagnostics and importance.
- `outputs/heldout_scores.csv`, `segment_summary.csv`, `validation_models.csv`, `feature_importance.csv`: BI-ready extracts.
- `outputs/retention.sqlite`: local SQL database.

## Method and limitations
- The source contains 21 columns, no null cells and no duplicate customer IDs. Categorical Unknown labels are valid source values, not missing cells.
- Identifier and demographic features are excluded from modeling. A fixed set of 13 account/activity features is used; no oversampling is performed.
- Three disjoint stratified subsets are constructed before fitting. Preprocessing is fit only inside training pipelines. Selection is based on validation average precision; validation F1 fixes the threshold before scoring test data.
- The source lacks feature observation and outcome timestamps. A random holdout measures retrospective discrimination, not future-period performance. Feature timing and possible outcome-related leakage must be checked before deployment. These unusually high scores must not be treated as prospective production results.
- Calibration table and Brier score are diagnostics; the model is not recalibrated. No observed lifetime value, revenue, contact cost, campaign response or causal uplift data is provided.
- No real sports organization supplied data. The sports scenario is illustrative business decision support only.
- Original customer data is included as supplied; verify its upstream license and permission before publishing. Dashboard and exports omit original customer identifiers.
- V2 implementation and documentation were developed with AI assistance; review and reproduce the analysis before describing it as your own work.

## References
- scikit-learn: https://scikit-learn.org/stable/common_pitfalls.html
- Calibration: https://scikit-learn.org/stable/modules/calibration.html
- Original repository: https://github.com/BeijaR327/Customer-Churn-Intelligence-Dashboard
