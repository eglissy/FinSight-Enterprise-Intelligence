# KPI Definitions — FinSight Enterprise Intelligence

**Status**: Phase 1 Baseline (41 KPIs Specified; DAX & SQL Finalized in Phases 4–5)  
**Last Updated**: 2027-01-01  
**Master Catalog**: [Phase 1 KPI Catalog (FS-P1-05)](./phase-1-business-discovery/05-kpi-catalog.md)

---

## 1. KPI Governance Standards

Every KPI in FinSight adheres to four non-negotiable standards:
1. **Ratio of Sums Only**: Margins, yields, and growth rates always divide aggregated sums (`SUM(Numerator) / SUM(Denominator)`), never averaged row percentages.
2. **Zero-Safe Division**: `NULLIF(denom, 0)` in SQL and `DIVIDE(num, denom, BLANK())` in DAX.
3. **Polarity-Aware Signaling**: `Higher = Favorable` for revenue/profit/margins; `Lower = Favorable` for COGS, OpEx, OpEx Ratio, Customer Concentration, and Forecast Error (MAPE/WAPE).
4. **Basis Points (`bps`) for Rate Changes**: Margin shifts are reported in `bps` (`100 bps = 1.00 pp`).

## 2. KPI Coverage Across All Six Modules

| Module | KPI Range | Count | Core Metrics Included |
| :--- | :--- | :---: | :--- |
| **1. Executive BI** | `KPI-01` – `KPI-12` | 12 | Total Revenue, COGS, Gross Profit, Gross Margin %, OpEx, EBIT/Operating Profit, Operating Margin %, Net Profit, Net Margin %, YoY Growth %, MoM Growth %, OpEx Ratio % |
| **2. Financial Performance** | `KPI-13` – `KPI-19` | 7 | Budget Baselines, Revenue/OpEx/Net Profit Variances (`$` & `%`), Margin Variance (`bps`), Departmental Budget Utilization %, Departmental Share of OpEx % |
| **3. Customer & Product** | `KPI-20` – `KPI-28` | 9 | Active Customers, ARPC, Top-10 Concentration %, Repeat/Retention Rate %, Product Gross Margin %, Product/BU Mix %, Average Discount Rate %, Supplier COGS Share %, Regional Revenue/Profit Share % |
| **4. Financial Forecasting** | `KPI-29` – `KPI-34` | 6 | Forecasted Revenue & OpEx, Forecast vs. Actual Variance, MAPE, WAPE, Forecast Bias %, Monthly Seasonal Index |
| **5. Strategic Scenarios** | `KPI-35` – `KPI-39` | 5 | Scenario Revenue, Scenario COGS, Scenario OpEx, Scenario Net Profit & Delta vs. Base, Simplified Break-Even Revenue |
| **6. Executive Reporting** | `KPI-40` – `KPI-41` | 2 | Annual Budget Attainment %, Full-Year Run-Rate / Latest Estimate (LE) |

For the complete formula table, grain definitions, formatting strings, and edge-case rules for all 41 KPIs, see [05-kpi-catalog.md](./phase-1-business-discovery/05-kpi-catalog.md).
