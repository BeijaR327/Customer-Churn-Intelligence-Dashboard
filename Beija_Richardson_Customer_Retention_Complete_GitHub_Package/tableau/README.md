# Tableau workbook

Open the TWBX in Tableau Desktop or Tableau Public Desktop. If the workbook does not open, use the TWB with its Data/ directory or connect to the six aggregate CSVs manually. The XML structure and analytical totals were checked; the workbook was not opened in Tableau because the native runtime was unavailable. Confirm the visual layout, then save from Tableau before publishing.

The workbook includes nine worksheets and two dashboards: Retention overview and Targeting and model evidence. Aggregate CSVs contain no customer IDs. To regenerate the workbook, first run the v2 pipeline (see root README); then execute build_workbook.py from the repository root.
