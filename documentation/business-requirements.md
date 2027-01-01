# Business Requirements — FinSight Enterprise Intelligence

**Status**: Phase 1 Baseline — Pending Approval  
**Last Updated**: 2027-01-01  
**Full Specification**: [Phase 1 BRD (FS-P1-02)](./phase-1-business-discovery/02-business-requirements-document.md) · [Business Questions (FS-P1-03)](./phase-1-business-discovery/03-business-questions.md) · [Stakeholders (FS-P1-04)](./phase-1-business-discovery/04-stakeholder-analysis.md)

---

## 1. Summary of Functional Requirements

| Module | Req Group | Core Capabilities Required | Verification Standard |
| :--- | :--- | :--- | :--- |
| **1. Executive BI** | `FR-EXEC-01` to `05` | Consolidated headline KPIs (Revenue, GP, OpEx, Net Profit, Margins, Growth), Budget/PY baselines, global slicers, P&L variance bridge, **3-option Executive Dashboard Design Review Gate**. | Direct Power BI layout, DAX, and SQL reconciliation audit. |
| **2. Financial Performance** | `FR-FIN-01` to `04` | Sorted P&L Statement Matrix, Budget vs. Actual variance analysis (`$` / `%` / `bps`), departmental OpEx governance, polarity-aware signaling, 100% SQL ↔ Excel ↔ Power BI reconciliation. | Zero unexplained variance across subtotals and control totals. |
| **3. Customer & Product** | `FR-CP-01` to `04` | Customer tier segmentation, ARPC, Top-10 concentration / Pareto 80/20, SKU & BU profitability, supplier COGS exposure, regional/country performance. | Distinct counts, Top-N accuracy, and mix totals verified. |
| **4. Financial Forecasting** | `FR-FCST-01` to `04` | 12-month Revenue & OpEx forecasts, seasonal index extraction, holdout Forecast vs. Actual backtesting with MAPE, WAPE, and Bias %. | Out-of-sample evaluation documented transparently. |
| **5. Strategic Scenarios** | `FR-SCEN-01` to `03` | Interactive Power BI What-If levers (Volume Growth, Pricing, COGS Inflation, OpEx Optimization), Best/Base/Worst Case matrix, explicit visual separation from Actuals. | Cross-checked against independent Excel sensitivity formulas. |
| **6. Executive Reporting** | `FR-RPT-01` to `03` | Monthly Financial Report (1–2 pages) and Quarterly Business Review (QBR) written in crisp English using the Pyramid Principle with verified numbers. | 100% number traceability to validated Power BI & SQL outputs. |

## 2. Non-Functional Quality Gates

- **Analytical Accuracy (`NFR-01`)**: 0.00% unexplained discrepancy between PostgreSQL, Excel, and Power BI.
- **Six-Dimension Data Quality (`NFR-02`)**: Mandatory profiling and reconciliation prior to warehouse loading.
- **Design System Fidelity (`NFR-03`)**: Strict compliance with [design-system.md](./design-system.md) (WCAG AA contrast, tabular numerals, zero clutter).
- **Star Schema Performance (`NFR-04`)**: Pure `1:*` single-direction relationships, integer surrogate keys, dedicated `DimDate`, sub-2s visual responsiveness at 100k+ rows.
- **Honest Verification (`NFR-07`)**: HTML wireframes verified in browser; Power BI reports verified directly in Power BI artifacts.

For complete requirement IDs, stakeholder mappings, and all 20 business questions, refer to the [Phase 1 Discovery Pack](./phase-1-business-discovery/README.md).
