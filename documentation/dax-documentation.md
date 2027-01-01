# DAX & Power BI Semantic Model Documentation — FinSight Enterprise Intelligence

**Status**: Pending Phase 5 (Power BI Data Modeling)  
**Last Updated**: 2027-01-01  
**Standards Reference**: [05-kpi-catalog.md](./phase-1-business-discovery/05-kpi-catalog.md) · [.agents/rules/financial-analysis.md](../.agents/rules/financial-analysis.md)

> **Status Note**: Explicit DAX measures, Power BI display folders, calculation groups (if adopted), and What-If parameters will be authored, reconciled against PostgreSQL, and documented here during **Phases 5 and 8**.

---

## 1. Planned Semantic Model Standards

- **Star Schema Relationships**: Strictly `1:*` single-direction filtering from Dimensions to Facts; zero bi-directional cross-filtering unless mathematically required and logged in [technical-decisions.md](./technical-decisions.md).
- **Dedicated Date Table**: `DimDate` marked as official Date Table on `full_date` for safe DAX Time Intelligence (`SAMEPERIODLASTYEAR`, `TOTALYTD`, `DATEADD`).
- **Explicit Measures Only**: All raw fact numeric columns hidden from Report View; all visuals bind exclusively to named, formatted DAX measures stored in a dedicated `_Measures` table organized by Display Folders:
  - `01_Core_PnL` (Revenue, COGS, Gross Profit, OpEx, EBIT, Net Profit)
  - `02_Margins_and_Growth` (Gross/Operating/Net Margin %, YoY %, MoM %, OpEx Ratio %)
  - `03_Budget_and_Variance` (Budget baselines, `$` / `%` / `bps` variances, Polarity status)
  - `04_Customer_and_Product` (Active Customers, ARPC, Top-10 Concentration %, Retention %, Mix %)
  - `05_Forecasting_and_Accuracy` (Forecasted Revenue/OpEx, MAPE, WAPE, Bias %, Seasonal Index)
  - `06_Strategic_Scenarios` (What-If Parameters, Scenario P&L, Delta vs. Base, Break-Even)
  - `07_Formatting_and_UX` (Dynamic titles, polarity color tokens, conditional formatting helpers)

*Exact verified DAX expressions, format strings, and evaluation-context explanations will be logged here in Phase 5.*
