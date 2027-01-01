---
name: Data Quality / Reconciliation Discrepancy
about: Report a schema anomaly, DAX calculation edge case, or reconciliation variance
title: "[Data QA] "
labels: bug, data-quality
assignees: ''
---

## Discrepancy Summary
*Describe the metric, visual, or SQL table exhibiting unexpected behavior.*

## Affected Layer(s)
- [ ] Raw / Staging ETL (`scripts/`)
- [ ] PostgreSQL Warehouse (`sql/` — `staging`, `dw`, or `mart`)
- [ ] Power BI Semantic Model / DAX (`powerbi/`)
- [ ] Forecasting / Scenarios (`dw.fact_forecast`)

## Expected vs. Actual Control Total
- **Expected Value**:
- **Observed Value**:
- **Variance (`$` / `%` / `bps`)**:
- **Active Slicers / Filter Context**:

## Verification Steps
1. Steps to reproduce in SQL or Power BI Desktop.
2. Required reconciliation check before closing.
