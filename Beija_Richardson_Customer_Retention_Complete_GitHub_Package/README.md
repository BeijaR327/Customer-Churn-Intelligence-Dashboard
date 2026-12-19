# Customer Retention & Revenue Intelligence

**Beija Richardson | Business Intelligence • Predictive Analytics • Customer Strategy**

This project investigates customer attrition in a credit-card account dataset and demonstrates how predictive analytics can help prioritize retention outreach. It combines Python, SQL, model comparison, and Tableau reporting to translate customer behavior into business decisions.

## Executive findings

| Metric | Result |
| --- | ---: |
| Source accounts | 10,127 |
| Observed attrition | 16.1% |
| Held-out test accounts | 2,026 |
| Test ROC-AUC | 0.990 |
| Test average precision | 0.955 |
| Precision / recall | 89.3% / 87.4% |
| Top 10% targeting capture | 61.3% |
| Lift versus random targeting | 6.12× |

Of 326 observed churners in the test set, 200 were identified among the 203 accounts with the highest predicted risk. Transaction frequency, transaction amount and revolving balance ranked highest in permutation importance. These associations suggest opportunities to test engagement-based retention campaigns; they are not evidence of causal campaign impact.

![Dashboard overview](docs/dashboard_preview.png)

## Explore the project

- **[Interactive overview](docs/index.html)** — aggregate results, targeting capacity and a hypothetical sports campaign scenario. For live interaction, open locally after downloading or enable GitHub Pages from main /docs.
- **[Tableau workbook](tableau/Beija_Richardson_Retention_Intelligence.twbx)** — two dashboards and nine editable worksheets; open and validate in Tableau Desktop before publishing. Generated workbook compatibility has not yet been verified in Tableau itself.
- **[SQL views](v2/sql/views.sql)** — segment-level metrics and prioritization.
- **[Model pipeline](v2/src/train.py)** — disjoint stratified training, validation and test sets.
- **[Original academic report](Milestone3_ABC_Final_Report.pdf)** — initial analysis, preserved separately.
- **[Model evaluation results](v2/outputs/metrics.json)** — reproducible v2 findings.

## Methodology

Three classifiers were compared using a stratified 60/20/20 split. Gradient boosting was selected by validation average precision, and its decision threshold was selected by validation F1 before evaluating the untouched test set. Demographic variables and original customer identifiers were excluded from training. No oversampling was applied. The largest risk signals were identified through held-out permutation importance.

## Sports business application

The same prioritization workflow can support a hypothetical season-ticket renewal program: identify high-risk accounts, segment by engagement and evaluate alternative campaign budgets. The dashboard includes a scenario calculator with editable assumptions. No actual sports team customer data was used, and no simulated return is a measured campaign result.

## Reproduce

Run from the repository root with Python 3.11+:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r v2/requirements.txt
python v2/src/train.py
python v2/src/build_dashboard.py
python v2/src/check_outputs.py
python tableau/build_workbook.py
```

The input file is the existing root-level `customer_data.csv`. The scripts generate individual test scores and a local SQLite database; keep these outputs private unless data usage and sharing permissions are verified. The public dashboard and Tableau package contain aggregated results only.

## Limitations

The source dataset is a single snapshot without an observation/outcome timeline. The random holdout is retrospective, and feature timing must be validated before prospective deployment. High test scores should not be interpreted as production performance. Probability calibration is diagnostic only. Account value, campaign costs and incremental uplift are hypothetical in the simulator, not measured. Verify the original dataset license before redistributing it.

The original academic report and input dataset are preserved at the repository root, and the original notebooks, dashboard source and README are preserved in [legacy/](legacy/). The archived code is historical; use the v2 instructions above for the current project. V2 implementation and portfolio presentation were developed with AI assistance and should be reviewed and reproduced before publication.

## Tools

Python · pandas · scikit-learn · SQL / SQLite · Tableau · HTML / JavaScript
