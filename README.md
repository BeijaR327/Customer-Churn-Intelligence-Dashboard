# Customer Retention Intelligence | Tableau
Beija Richardson — portfolio extension of the ABC credit-card attrition project.

## Open the workbook
1. Download the packaged workbook (TWBX). In Tableau Desktop / Tableau Public Desktop, choose File > Open.
2. If Tableau cannot reconnect to the CSVs, extract the companion source ZIP, open its TWB file and use Edit Connection to select the corresponding file under Data/.
3. Verify both dashboards and save from Tableau as a packaged workbook before sharing or publishing.

The TWB is generated XML, not saved by Tableau itself. The file structure, data fields, sheet references and totals were checked programmatically, but the workbook was not opened in Tableau because the runtime is unavailable. Native application compatibility and visual layout still need confirmation. The backup CSV files can be imported using Connect > Text File.

The source generator expects the v2 project outputs at ../../Retention_Intelligence_v2/outputs relative to this folder. The packaged workbook does not require the Python generator or original dataset.

## Dashboards
- Retention overview: all-customer historical context, held-out risk-band breakdown, card-segment volume and attrition.
- Targeting and model evidence: capture curve, validation average precision, held-out permutation importance, and calibration scatterplot.
- Nine editable worksheets, including a separate validation ROC-AUC chart.

## Data and metrics
All charts use aggregated data derived from the previous v2 analysis, with no original account identifiers. No actual sports customer data was used. Test set: 2,026 records, 326 observed churners. Top 10% (203 accounts) identifies 200 observed churners (61.35%), 6.12x lift relative to random targeting; this is retrospective, not campaign impact. The source dataset has no observation/outcome timestamps, so future performance is unverified.
Model comparison is based on validation data; final headline scores are fixed test metrics. Risk bands use score ≤0.20, >0.20–0.50, and >0.50. Segments are aggregated without demographics. Permutation importance is not causal. Calibration is diagnostic only. AI assistance was used to generate the workbook and documentation; reproduce and check the views before publication.

## Source guidance
https://help.tableau.com/current/pro/desktop/en-us/save_savework_packagedworkbooks.htm
https://help.tableau.com/current/pro/desktop/en-us/examples_text.htm
