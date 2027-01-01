# Technical & Consulting Interview Defense Guide — FinSight Enterprise Intelligence

**Document ID**: `FS-P11-02`  
**Purpose**: Prepare confident, concrete, senior-level answers for BI Analyst, Data Analyst, and Financial Data Analyst interviews using real engineering and analytical decisions from FinSight.

---

## 1. Data Modeling & SQL Architecture Questions

### Q1. Why did you build a pure Star Schema (`21` active single-direction relationships) instead of connecting dimensions to each other (Snowflake)?
- **Answer**: In FinSight, `dim_product` has attributes pointing to `business_unit_key` and `supplier_key`, and `dim_customer` has `primary_geography_key`. Connecting those dimensions in Power BI creates **ambiguous diamond paths** (e.g., `dim_geography` filtering `fact_sales` both directly AND indirectly through `dim_customer`), forcing inactive relationships or bidirectional cross-filtering that breaks DAX evaluation speed and predictability. Keeping strictly `Dimension → Fact` (`1:*`, single-direction) ensures every one of our `21` links stays Active, deterministic, and fast.

### Q2. How did you prove your SQL joins didn't cause fan-out (double counting) in PostgreSQL?
- **Answer**: In `sql/06_reconciliation_checks.sql`, Gate 4 explicitly runs a **7-way Star Schema join** across `dw.fact_sales` and all 7 linked dimensions (`dim_date`, `dim_customer`, `dim_product`, `dim_business_unit`, `dim_supplier`, `dim_geography`, `dim_account`), verifying `COUNT(*) = 149,880` and `SUM(net_revenue) = $847,945,543.61` with **`$0.00` variance** against the raw staging sum and Phase 3 Excel control totals.

### Q3. Tell me about a real technical bug you hit connecting Power BI to PostgreSQL and how you solved it.
- **Answer**: During cold PBIP refreshes against PostgreSQL 19.0, Power Query threw `dim_customer: A cyclic reference was encountered during evaluation`. Tracing the connector behavior revealed that `PostgreSQL.Database()` defaults to `CreateNavigationProperties = true`, which introspects PostgreSQL foreign keys and auto-generates relational navigation columns creating a cyclic metadata loop across `dim_customer ↔ dim_geography ↔ fact_sales`. Passing **`[CreateNavigationProperties=false]`** in all 13 M partitions permanently eliminated the error and cut refresh latency significantly—because our Star Schema relationships are managed cleanly in TMDL, not Power Query navigation columns.

---

## 2. DAX & Financial Analytics Questions

### Q4. Why did you use `DIVIDE([Gross Profit], [Total Revenue])` instead of averaging a row-level `Gross Margin %` column?
- **Answer**: Averaging row-level percentages produces **unweighted arithmetic distortion** (a `$500` order with `75%` margin gets equal weight to a `$50,000` order with `32%` margin). Financial margins must ALWAYS be computed as a **ratio of sums** (`SUM(Gross Profit) / SUM(Revenue)`), using `DIVIDE()` for safe division-by-zero protection.

### Q5. How did you isolate the Post-Jul 2024 Supplier COGS Shock (`-698 bps`) in DAX even when a user filters the dashboard to `FY2025`?
- **Answer**: In `Pre-Jul2024 Gross Margin %` and `Post-Jul2024 Gross Margin %`, I used `CALCULATE([Gross Margin %], REMOVEFILTERS(dim_date), dim_date[full_date] < DATE(2024, 7, 1))` vs. `>= DATE(2024, 7, 1)`. `REMOVEFILTERS(dim_date)` selectively clears the page year slicer so the Pre- vs. Post-shock comparison always has both baseline windows, while preserving user filters on `Segment`, `Business Unit`, and `Supplier`.

### Q6. Why did you disable the automatic Total row on your 18-Account P&L Statement table in Power BI?
- **Answer**: Because a P&L table mixes accounts with opposite accounting signs (`4000–4200` Revenue positive, `5000–7200` COGS/OpEx/Tax outflows). An automatic `SUM` total row would sum Revenue + COGS + OpEx together into a meaningless `$1.5B` figure. Instead, we disable the raw table total row and surface reconciled corporate subtotals (`Gross Profit`, `OpEx`, `EBIT`, `Net Profit`) via dedicated KPI cards and the Budget-to-Actual Net Profit Waterfall Bridge.

### Q7. How do you handle expense polarity in financial dashboards?
- **Answer**: Never hardcode "Up = Green, Down = Red." For Revenue and Profit, `+` above Budget is Favorable (`▲ Green #15803D`); for COGS and OpEx, `-` below Budget (cost savings) is Favorable (`▼ Green`), while `+` over Budget is Unfavorable (`▲ Red #B91C1C`). We pair color with dual encoding (`▲/▼` triangles + explicit `Fav`/`Over` text tags) for WCAG AA colorblind accessibility.

---

## 3. Forecasting, Scenarios & Business Consulting Questions

### Q8. How did you validate your financial forecasts—and why did you choose WAPE over MAPE?
- **Answer**: We ran a strict out-of-sample **holdout backtest** training strictly on `FY2022–FY2024` (36 months) and testing on unseen `FY2025` (12 months) across 3 models, benchmarking against a mandatory **Seasonal Naive (Drift)** baseline. Our Champion Blended ETS beat the benchmark across all lines (**`2.53%` Rev WAPE** vs. `2.76%`, **`1.59%` OpEx WAPE**, **`6.81%` Net Profit WAPE**). We chose **WAPE (`SUM(|F-A|) / SUM(A)`)** over unweighted MAPE because December volume (`1.313×`) is `+56%` higher than January (`0.841×`), so errors in peak months must be weighted by dollar materiality. We also explicitly documented the statistical limitations of having only 48 monthly observations (`4` annual cycles).

### Q9. What was the single highest-impact business recommendation from FinSight?
- **Answer**: **Fixing commercial discounting leakage in France (`10.5%` avg discount → `45.1%` GM) and UK (`9.3%` → `45.7%` GM)**, which lag US and Germany (`~5.6%` discount → `~50.3%` GM) by `~500 bps`. Our Tornado sensitivity model proved that **`+1%` realized pricing delivers `+$2.11M` after-tax FY2026 Net Profit—`2.0×` more powerful than `+1%` volume (`+$1.05M`) and `3.8×` more powerful than `-1%` OpEx cuts (`+$0.56M`)**, and that `+2.5%` price recovery can completely offset a `+5%` hardware COGS shock (`-$5.30M`).

### Q10. Why did you generate synthetic data instead of using Kaggle's Global Superstore?
- **Answer**: I formally evaluated 5 public datasets (Contoso, AdventureWorksDW, DataCo, Olist, Global Superstore) in `01-public-dataset-evaluation.md`. None contained a complete, reconciled enterprise P&L (Sales + Departmental OpEx + Monthly Budget + Supplier COGS + 48 clean consecutive months). Using public FY2024 audited ratios from Schneider Electric, Rockwell Automation, and Honeywell, I engineered a deterministic (`seed=42`), reproducible synthetic ERP dataset with controlled `<1%` raw anomalies (`1,177` ground-truth logged defects) to demonstrate real-world data quality engineering—while labeling the dataset unmistakably as **Simulated / Synthetic Portfolio Data** on every file, dashboard footer, and executive report.
