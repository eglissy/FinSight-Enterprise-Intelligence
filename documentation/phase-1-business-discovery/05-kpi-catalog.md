# KPI Catalog — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-05`  
**Status**: Phase 1 Draft — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise — Simulated Data Scope)*  
**Standards Reference**: [.agents/rules/financial-analysis.md](../../.agents/rules/financial-analysis.md) · [documentation/design-system.md](../design-system.md)

---

## 1. Calculation & Accounting Conventions

To ensure 100% mathematical consistency across PostgreSQL, Excel, and Power BI DAX:

1. **Ratio of Sums Only**: Every margin, growth rate, and ratio is computed from aggregated totals (`SUM(Numerator) / SUM(Denominator)`), never by averaging row-level percentages.
2. **Zero-Safe Division**: All SQL ratios use `NULLIF(denominator, 0)` and all DAX ratios use `DIVIDE(numerator, denominator, BLANK())`. Undefined results display as `—` or `N/M`, never `Infinity` or `NaN`.
3. **Positive-Magnitude Storage Convention**: In the FinSight Data Warehouse, `revenue_amount`, `cogs_amount`, and `expense_amount` are stored as **positive USD amounts** (except true sales returns/credits, which are tracked explicitly as negative revenue or a dedicated returns column). P&L subtraction (`Gross Profit = Revenue - COGS`, `Net Profit = Gross Profit - OpEx - Non-Operating/Tax`) is performed transparently in SQL/DAX—eliminating double-negative sign errors.
4. **Basis Points (`bps`) for Margin Changes**: Changes in percentages (e.g., Gross Margin moving from `42.0%` to `43.5%`) are reported in **basis points** (`+150 bps`) or **percentage points** (`+1.5 pp`), where `100 bps = 1.00 pp`.
5. **Polarity-Aware Variance**:
   - **Revenue / Profit metrics** (`Higher = Favorable`): `Variance = Actual - Comparison`. Positive (`+`) = Favorable (Green `▲`).
   - **Cost / Expense / Concentration / Error metrics** (`Lower = Favorable`): `Favorable Variance = Comparison - Actual` (or `Actual - Comparison` where negative `$` is explicitly tagged **Favorable / Green `▼`**). FinSight displays `Actual - Budget` consistently in P&L tables with polarity-aware green/red styling AND explicit `Fav`/`Unfav` tagging.
6. **Negative Base Protection**: When Prior Year Net Profit is negative or near zero, standard `% YoY` growth produces misleading signs; FinSight displays `N/M` (*Not Meaningful*) alongside the exact dollar variance (`+$1.2M`).

---

## 2. Module 1 — Executive Business Intelligence KPIs

| Code | KPI Name | Business Definition | Exact Formula (Conceptual & DAX Pattern) | Source & Grain | Agg. Type | Polarity | Format | Edge Cases & Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `KPI-01` | **Total Revenue (Net Sales)** | Total net sales revenue recognized from completed customer transactions after discounts/returns. | `SUM(FactSales[net_revenue])` | `FactSales` (transaction line) | Additive Flow | Higher = Fav | `$#,##0.0M` / `$#,##0` | Exclude cancelled orders; align recognition date to `DimDate[date_key]`. |
| `KPI-02` | **Cost of Goods Sold (COGS)** | Direct product and fulfillment costs tied directly to sold units/services. | `SUM(FactSales[cogs_amount])` | `FactSales` (transaction line) | Additive Flow | Lower = Fav | `$#,##0.0M` / `$#,##0` | Must match same revenue scope; verify unit cost × qty reconciliation. |
| `KPI-03` | **Gross Profit** | Direct profit earned after deducting COGS from Net Revenue; measures core commercial value before overhead. | `[Total Revenue] - [COGS]` | `FactSales` | Additive Flow | Higher = Fav | `$#,##0.0M` / `$#,##0` | Directly comparable across Business Units and SKUs. |
| `KPI-04` | **Gross Profit Margin %** | Percentage of revenue retained after direct product costs. | `DIVIDE([Gross Profit], [Total Revenue])` | Derived (`FactSales`) | Non-Additive Ratio | Higher = Fav | `0.0%` | Never average SKU margins; changes measured in `bps`. |
| `KPI-05` | **Operating Expenses (OpEx)** | Total indirect expenses required to run the business (Sales, Marketing, R&D, Ops, Finance, HR/G&A). | `SUM(FactExpenses[expense_amount])` | `FactExpenses` (monthly / journal dept-account) | Additive Flow | Lower = Fav | `$#,##0.0M` / `$#,##0` | Reconcile departmental subtotals to total company OpEx. |
| `KPI-06` | **Operating Profit (EBIT)** | Core operating earnings before interest and taxes; measures operational profitability. | `[Gross Profit] - [Operating Expenses]` | Derived (`FactSales`, `FactExpenses`) | Additive Flow | Higher = Fav | `$#,##0.0M` / `$#,##0` | Cross-fact measure—valid only across conformed dimensions (`Date`, `Geography`, `BU`). |
| `KPI-07` | **Operating Margin %** | Share of revenue converted into core operating profit. | `DIVIDE([Operating Profit], [Total Revenue])` | Derived | Non-Additive Ratio | Higher = Fav | `0.0%` | Key indicator of operating leverage; changes reported in `bps`. |
| `KPI-08` | **Net Profit (Net Income)** | Bottom-line profit after COGS, Operating Expenses, and applicable non-operating/tax items (explicitly modeled or clearly scoped as Management Net Profit). | `[Operating Profit] - [Other Expense & Tax]` *(or `[Gross Profit] - [Total Expenses]` if tax/interest scoped in `FactExpenses`)* | Derived (`FactSales`, `FactExpenses`) | Additive Flow | Higher = Fav | `$#,##0.0M` / `$#,##0` | Clearly document whether interest/tax lines are included in `DimAccount` in Phase 2. |
| `KPI-09` | **Net Profit Margin %** | Percentage of each revenue dollar that flows to bottom-line Net Profit. | `DIVIDE([Net Profit], [Total Revenue])` | Derived | Non-Additive Ratio | Higher = Fav | `0.0%` | Report changes in `bps`; display `—` if Revenue = 0. |
| `KPI-10` | **Revenue Growth YoY %** | Year-over-year percentage change in Net Revenue vs. the exact same period in the prior fiscal year. | `DIVIDE([Total Revenue] - [Revenue PY], ABS([Revenue PY]))` where `Revenue PY = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DimDate[date]))` | Derived (`FactSales`, `DimDate`) | Non-Additive Ratio | Higher = Fav | `+0.0%;-0.0%` | Guard partial periods (compare YTD-to-date against same PY YTD cutoff). |
| `KPI-11` | **Revenue Growth MoM %** | Month-over-month percentage change in Net Revenue vs. the immediately preceding month. | `DIVIDE([Total Revenue] - [Revenue PM], ABS([Revenue PM]))` | Derived (`FactSales`, `DimDate`) | Non-Additive Ratio | Higher = Fav | `+0.0%;-0.0%` | Sensitive to seasonality and trading days; interpret alongside YoY. |
| `KPI-12` | **OpEx Ratio %** | Operating expenses expressed as a share of Net Revenue; measures overhead efficiency. | `DIVIDE([Operating Expenses], [Total Revenue])` | Derived | Non-Additive Ratio | Lower = Fav | `0.0%` | Lower ratio as revenue grows confirms positive operating leverage. |

---

## 3. Module 2 — Financial Performance Analytics KPIs

| Code | KPI Name | Business Definition | Exact Formula (Conceptual & DAX Pattern) | Source & Grain | Agg. Type | Polarity | Format | Edge Cases & Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `KPI-13` | **Budget Revenue / Budget OpEx / Budget Net Profit** | Approved financial plan amounts by period, entity, BU, and department. | `SUM(FactBudget[budget_amount])` filtered by `account_type` | `FactBudget` (month × entity × dept/BU × account) | Additive Flow | Context / Baseline | `$#,##0.0M` / `$#,##0` | Monthly grain—never display daily budget without explicit allocation rule. |
| `KPI-14` | **Revenue Variance vs. Budget (`$` & `%`)** | Dollar and percentage difference between Actual Revenue and Budget Revenue. | `Var $ = [Total Revenue] - [Budget Revenue]`<br>`Var % = DIVIDE([Var $], ABS([Budget Revenue]))` | `FactSales`, `FactBudget` | Additive (`$`) / Ratio (`%`) | Higher = Fav | `+$#,##0K` / `+0.0%` | Verify filter context only uses dimensions shared by both facts. |
| `KPI-15` | **OpEx Variance vs. Budget (`$` & `%`)** | Dollar and percentage difference between Actual OpEx and Budget OpEx. | `Var $ = [Operating Expenses] - [Budget OpEx]`<br>`Var % = DIVIDE([Var $], ABS([Budget OpEx]))` | `FactExpenses`, `FactBudget` | Additive (`$`) / Ratio (`%`) | **Lower = Fav** *(Negative `$` = Under Budget = Green)* | `($#,##0K)` / `-0.0%` | Always pair with `Fav`/`Unfav` tag so negative dollar variance is unambiguously recognized as cost savings. |
| `KPI-16` | **Net Profit Variance vs. Budget (`$` & `%`)** | Bottom-line over- or under-performance relative to annual/monthly financial plan. | `Var $ = [Net Profit] - [Budget Net Profit]`<br>`Var % = IF([Budget Net Profit] <= 0, BLANK(), DIVIDE([Var $], [Budget Net Profit]))` | Derived | Additive (`$`) / Ratio (`%`) | Higher = Fav | `+$#,##0K` / `+0.0%` | Display `N/M` for `%` when Budget Net Profit ≤ 0; always show `$` variance. |
| `KPI-17` | **Margin Variance (`bps`)** | Difference in Gross, Operating, or Net Margin vs. Budget or Prior Year expressed in basis points. | `([Actual Margin %] - [Baseline Margin %]) * 10000` | Derived | Non-Additive Delta | Higher = Fav | `+#,##0 bps` | Standard CFO language (`+120 bps` = `+1.20 percentage points`). |
| `KPI-18` | **Departmental Budget Utilization %** | Share of allocated departmental expense budget spent to date. | `DIVIDE([Departmental OpEx], [Departmental Budget])` | `FactExpenses`, `FactBudget`, `DimDepartment` | Non-Additive Ratio | Lower = Fav *(<=100%)* | `0.0%` | Evaluate relative to elapsed time in fiscal year (e.g., 50% at June close). |
| `KPI-19` | **Departmental Share of Total OpEx %** | Proportion of total corporate OpEx consumed by a specific department. | `DIVIDE([Operating Expenses], CALCULATE([Operating Expenses], ALL(DimDepartment)))` | `FactExpenses`, `DimDepartment` | Non-Additive Ratio | Neutral / Context | `0.0%` | Watch for filter behavior when other slicers (Region/Year) are active—use `ALLSELECTED` when appropriate. |

---

## 4. Module 3 — Customer & Product Intelligence KPIs

| Code | KPI Name | Business Definition | Exact Formula (Conceptual & DAX Pattern) | Source & Grain | Agg. Type | Polarity | Format | Edge Cases & Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `KPI-20` | **Active Customers** | Count of unique customers generating at least one positive net revenue transaction in the selected period. | `DISTINCTCOUNT(FactSales[customer_key])` *(filtered to `net_revenue > 0`)* | `FactSales`, `DimCustomer` | Non-Additive Distinct Count | Higher = Fav | `#,##0` | Non-additive across periods (monthly active customers do not sum to annual active customers). |
| `KPI-21` | **Average Revenue per Customer (ARPC)** | Mean revenue generated per active customer in the selected period. | `DIVIDE([Total Revenue], [Active Customers])` | Derived (`FactSales`) | Non-Additive Ratio | Higher = Fav | `$#,##0` | Pair with Median or Segment breakdown because large Enterprise accounts skew averages. |
| `KPI-22` | **Top-10 Customer Concentration %** | Share of total company revenue generated by the top 10 highest-revenue customers in the selected period. | `DIVIDE(CALCULATE([Total Revenue], TOPN(10, VALUES(DimCustomer[customer_key]), [Total Revenue], DESC)), [Total Revenue])` | `FactSales`, `DimCustomer` | Non-Additive Ratio | **Lower = Fav** *(lower dependency risk)* | `0.0%` | Flag concentration >25%–30% as a strategic executive risk watch item. |
| `KPI-23` | **Customer Repeat / Retention Rate %** | Percentage of prior-period active customers who also purchased in the current period. | `DIVIDE([Retained Customers Count], [Prior Period Active Customers])` | `FactSales`, `DimCustomer`, `DimDate` | Non-Additive Ratio | Higher = Fav | `0.0%` | Requires at least 2 full comparable periods (Year `t` vs Year `t-1`). |
| `KPI-24` | **Product Gross Margin %** | Gross margin earned by each SKU, product category, or business unit. | `DIVIDE([Gross Profit], [Total Revenue])` sliced by `DimProduct` | `FactSales`, `DimProduct` | Non-Additive Ratio | Higher = Fav | `0.0%` | Combine with Revenue Share % to avoid over-focusing on tiny-volume SKUs. |
| `KPI-25` | **Product / BU Revenue Mix %** | Share of total revenue generated by a Business Unit, Category, or SKU. | `DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALLSELECTED(DimProduct)))` | `FactSales`, `DimProduct` | Non-Additive Ratio | Neutral / Context | `0.0%` | Essential for explaining Mix Shift impact on corporate Gross Margin. |
| `KPI-26` | **Average Discount Rate %** | Total price discounts granted as a percentage of gross list sales. | `DIVIDE(SUM(FactSales[discount_amount]), SUM(FactSales[gross_sales_amount]))` | `FactSales` | Non-Additive Ratio | Lower = Fav | `0.0%` | High discounting often signals commercial margin leakage. |
| `KPI-27` | **Supplier COGS Share %** | Share of total Cost of Goods Sold sourced from each supplier. | `DIVIDE([COGS], CALCULATE([COGS], ALLSELECTED(DimSupplier)))` | `FactSales`, `DimProduct`, `DimSupplier` | Non-Additive Ratio | Lower = Fav *(dependency risk)* | `0.0%` | Identifies single-supplier vulnerability during cost inflation scenarios. |
| `KPI-28` | **Regional Revenue & Profit Share %** | Percentage contribution of each Region/Country to total Revenue and Gross Profit. | `DIVIDE([Metric], CALCULATE([Metric], ALLSELECTED(DimGeography)))` | `FactSales`, `DimGeography` | Non-Additive Ratio | Neutral / Context | `0.0%` | Compare Revenue Share vs. Profit Share to expose low-margin geographies. |

---

## 5. Module 4 — Financial Forecasting KPIs

| Code | KPI Name | Business Definition | Exact Formula (Conceptual & DAX Pattern) | Source & Grain | Agg. Type | Polarity | Format | Edge Cases & Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `KPI-29` | **Forecasted Revenue / Forecasted OpEx** | Statistical 12-month projected revenue or operating expenses based on historical trend and seasonality. | `SUM(FactForecast[forecast_amount])` filtered by `metric_type` | `FactForecast` (month × BU/Region × model_version) | Additive Flow | Context | `$#,##0.0M` | Always visually distinguished (dashed line / badge) from historical Actuals. |
| `KPI-30` | **Forecast vs. Actual Variance (`$` & `%`)** | Difference between actual realized performance and what the model forecasted on holdout/historical periods. | `Error $ = [Actual] - [Forecast]`<br>`Error % = DIVIDE([Actual] - [Forecast], ABS([Actual]))` | `FactSales`/`FactExpenses`, `FactForecast` | Additive (`$`) / Ratio (`%`) | Closer to `0` = Better | `+$#,##0K` / `+0.0%` | Evaluated strictly on out-of-sample holdout periods to prevent overfitting illusion. |
| `KPI-31` | **MAPE (Mean Absolute Percentage Error)** | Average absolute percentage deviation between forecast and actuals across evaluated periods. | `AVERAGE(ABS(Actual_t - Forecast_t) / NULLIF(ABS(Actual_t), 0))` | Holdout Forecast Evaluation | Non-Additive Ratio | **Lower = Fav** | `0.0%` | Can explode if any single period has near-zero actuals; always pair with WAPE. |
| `KPI-32` | **WAPE (Weighted Absolute Percentage Error)** | Total absolute error divided by total actual volume; weights larger months/BUs properly. | `DIVIDE(SUMX(Months, ABS([Actual] - [Forecast])), SUMX(Months, ABS([Actual])))` | Holdout Forecast Evaluation | Non-Additive Ratio | **Lower = Fav** | `0.0%` | Preferred enterprise finance accuracy metric because it prevents small-month distortion. |
| `KPI-33` | **Forecast Bias %** | Measures whether the model systematically over-forecasts (`<0%`) or under-forecasts (`>0%`). | `DIVIDE(SUMX(Months, [Actual] - [Forecast]), SUMX(Months, ABS([Actual])))` | Holdout Forecast Evaluation | Non-Additive Ratio | Closer to `0.0%` = Better | `+0.0%;-0.0%` | Persistent positive/negative bias indicates structural drift needing recalibration. |
| `KPI-34` | **Monthly Seasonal Index** | Ratio of a specific calendar month's average volume to the overall 12-month average (`1.00` = neutral average month; `1.18` = +18% seasonal peak). | `Avg_Month_m / Overall_Monthly_Avg` | `FactSales`, `DimDate` | Index | Neutral / Context | `0.00` | De-trended before computing index so growth does not bias December upward. |

---

## 6. Module 5 — Strategic Scenario Analysis KPIs

| Code | KPI Name | Business Definition | Exact Formula (Conceptual & DAX Pattern) | Source & Grain | Agg. Type | Polarity | Format | Edge Cases & Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `KPI-35` | **Scenario Revenue** | Projected revenue adjusted by interactive Volume Growth `%` and Pricing `%` What-If levers. | `[Base Forecast Revenue] * (1 + [Volume Growth %]) * (1 + [Price Change %])` | `FactForecast` + What-If Parameters | Simulated Flow | Higher = Fav | `$#,##0.0M` | Explicitly labeled **Simulated Scenario**; price elasticity assumption documented in Phase 8. |
| `KPI-36` | **Scenario COGS** | Projected direct costs adjusted for volume scaling and supplier Cost Inflation `%`. | `[Base Forecast COGS] * (1 + [Volume Growth %]) * (1 + [COGS Inflation %])` | `FactForecast` + What-If Parameters | Simulated Flow | Lower = Fav | `$#,##0.0M` | Note: pure Pricing increases raise Revenue without raising COGS; Volume increases raise both. |
| `KPI-37` | **Scenario OpEx** | Projected operating expenses adjusted for Cost Optimization (`-`) or Expansion (`+`) lever. | `[Base Forecast OpEx] * (1 + [OpEx Change %])` | `FactForecast` + What-If Parameters | Simulated Flow | Lower = Fav | `$#,##0.0M` | Distinguishes fixed overhead optimization from variable volume cost. |
| `KPI-38` | **Scenario Net Profit & Delta vs. Base** | Projected bottom-line profit under Best, Base, Worst, or Custom What-If settings and its dollar/bps delta vs. Base Case. | `Scenario Net Profit = [Scenario Revenue] - [Scenario COGS] - [Scenario OpEx]`<br>`Delta vs. Base = [Scenario Net Profit] - [Base Forecast Net Profit]` | Derived | Simulated Flow | Higher = Fav | `$#,##0.0M` / `+$#,##0K` | Core executive decision output for board risk & pricing discussions. |
| `KPI-39` | **Break-Even Revenue (Simplified)** | Minimum revenue required to cover Operating Expenses at the modeled Gross Margin %. | `DIVIDE([Scenario OpEx], [Scenario Gross Margin %])` | Derived | Threshold Metric | Lower = Fav *(safer cushion)* | `$#,##0.0M` | Assumes COGS is variable and OpEx is primarily fixed within the modeled range; state assumption clearly. |

---

## 7. Module 6 — Executive Reporting KPIs

| Code | KPI Name | Business Definition | Exact Formula | Source & Grain | Agg. Type | Polarity | Format | Edge Cases & Caveats |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `KPI-40` | **Annual Budget Attainment %** | Year-to-date actual Revenue or Net Profit as a percentage of the full-year budget target. | `DIVIDE([YTD Actual], [Full Year Budget])` | `FactSales`/`FactExpenses`, `FactBudget` | Non-Additive Ratio | Higher = Fav *(for Revenue/Profit)* | `0.0%` | Always benchmark against linear/seasonal expected attainment pace for the current month. |
| `KPI-41` | **Full-Year Run-Rate / Latest Estimate (LE)** | YTD Actuals combined with remaining-months Forecast to project expected full-year landing vs. Annual Budget. | `[YTD Actual] + [Remaining Months Forecast]` | Actuals + `FactForecast` | Flow Projection | Higher = Fav *(Revenue/Profit)* | `$#,##0.0M` | Standard CFO "Actuals + Forecast = Full-Year Outlook (LE)" metric. |

---

## 8. KPI Governance Note

This catalog is the **Phase 1 Baseline Specification**. During Phase 4 (SQL & Data Warehouse) and Phase 5 (Power BI Semantic Modeling), each KPI will receive its finalized tested SQL validation query, exact DAX measure definition, and verified reconciliation sign-off.
