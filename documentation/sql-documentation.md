# SQL & Data Warehouse Documentation — FinSight Enterprise Intelligence

**Status**: Phase 4 Completed & Validated on PostgreSQL 19.0 (`8 / 8` Reconciliation Gates Passed, `$0.00` Variance)  
**Completion Date**: 2027-01-01  
**Database**: `finsight_dw` (PostgreSQL `19.0`, `localhost:5432`)  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated, `seed=42`)**  
**Verified QA Evidence**: [phase4_postgres_reconciliation.csv](./phase-4-sql-warehouse/phase4_postgres_reconciliation.csv)

---

## 1. Warehouse Layered Architecture (`finsight_dw`)

| Schema | Purpose | Objects Built | Key Integrity Controls |
| :--- | :--- | :--- | :--- |
| **`staging`** | Typed bulk-load zone populated via PostgreSQL `\copy` from cleaned `data/02_staging/*.csv` | 12 tables (`9` dims + `3` facts) | Explicit `NUMERIC(18,2)` monetary precision; tolerates raw CSV float serialization (`default_department_key NUMERIC(10,1)`) before strict casting into `dw`. |
| **`dw`** | Production Kimball Multi-Fact Star Schema | 9 Conformed Dimensions + 3 Active Facts (`fact_sales`, `fact_expenses`, `fact_budget`) + Phase 8 `fact_forecast` shell | Enforced `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, and `CHECK` constraints (`quantity > 0`, `net_revenue = gross_sales - discount_amount`, `expense_amount >= 0`); **16 B-tree indexes**; `ANALYZE` optimizer stats. |
| **`mart`** | Reconciled analytical & reporting views | 6 SQL views (`vw_*`) | Modular CTEs (`WITH`), zero `SELECT *`, `NULLIF` zero-safe division, ratio-of-sums math, Window Functions (`SUM() OVER`, `LAG()`, `RANK()`), and polarity-aware variance tagging. |

---

## 2. Production SQL Script Inventory (`sql/`)

| Execution Order | Script | Purpose |
| :-: | :--- | :--- |
| 1 | [sql/01_create_schemas.sql](../sql/01_create_schemas.sql) | Creates `staging`, `dw`, and `mart` schemas with simulated-data governance comments. |
| 2 | [sql/02_staging_tables.sql](../sql/02_staging_tables.sql) | Drops/creates 12 typed staging tables matching cleaned Phase 3 CSV schemas. |
| 3 | [sql/03_dw_dimensions.sql](../sql/03_dw_dimensions.sql) | Creates and loads all 9 Conformed Dimensions with PK/FK/CHECK constraints and explicit column lists (`default_department_key::INTEGER` cast). |
| 4 | [sql/04_dw_facts.sql](../sql/04_dw_facts.sql) | Creates and loads `dw.fact_sales` (`149,880` rows), `dw.fact_expenses` (`4,600` rows), `dw.fact_budget` (`6,912` rows), creates `dw.fact_forecast` shell, and builds 16 B-tree FK indexes. |
| 5 | [sql/05_analytical_marts.sql](../sql/05_analytical_marts.sql) | Creates 6 executive & analytical views in `mart`. |
| 6 | [sql/06_reconciliation_checks.sql](../sql/06_reconciliation_checks.sql) | Executes 8 automated SQL QA gates comparing `staging`, `dw`, `mart`, and Phase 3 audited Excel control totals. |
| Runner | [scripts/load_and_validate_postgres.ps1](../scripts/load_and_validate_postgres.ps1) | Secure PowerShell automation script (uses `PGPASSWORD` env var—zero hardcoded credentials) executing scripts `01`–`06` and bulk `\copy`. |

---

## 3. Analytical Mart Views Reference (`mart.vw_*`)

| View Name | Declared Grain | Key SQL Techniques | Business Questions Answered |
| :--- | :--- | :--- | :--- |
| **`mart.vw_executive_pnl_monthly`** | 1 row per `fiscal_year × month_num` (48 rows) | Multi-fact pre-aggregated CTEs (`monthly_sales` + `monthly_expenses`), `LAG(..., 12) OVER` YoY growth, `SUM() OVER` YTD running totals | `BQ-01`, `BQ-02`, `BQ-04` |
| **`mart.vw_budget_vs_actual_pnl`** | 1 row per `month × country × P&L account` | `UNION ALL` mapping Revenue (`1–3`) & COGS (`4–6`) + Expenses (`7–18`), `FULL OUTER JOIN` to Budget, polarity-aware `CASE` (`Favorable`/`Unfavorable`) | `BQ-05`, `BQ-07` |
| **`mart.vw_departmental_opex_performance`** | 1 row per `fiscal_year × department` (24 rows) | Filtered OpEx CTEs, Budget Utilization `%`, `SUM() OVER (PARTITION BY fiscal_year)` share of OpEx, cost polarity | `BQ-06`, `BQ-08` |
| **`mart.vw_customer_pareto_concentration`** | 1 row per active customer (`2,400` rows) | `RANK() OVER`, cumulative `SUM() OVER (ORDER BY rev DESC)`, Pareto 80/20 & Top-10 tier classification | `BQ-09`, `BQ-10` |
| **`mart.vw_product_supplier_profitability`** | 1 row per SKU (`48` rows) | Conditional aggregation comparing `pre_jul2024_gm_pct` vs. `post_jul2024_gm_pct` to isolate supplier inflation impact | `BQ-11`, `BQ-12` |
| **`mart.vw_regional_performance_summary`** | 1 row per `fiscal_year × country` (32 rows) | Distinct active customer counts, discount rate %, Gross Margin %, and regional Operating Profit | `BQ-03`, `BQ-13` |

---

## 4. Verified 8-Gate PostgreSQL Reconciliation Results (`QA-04`)

Executed live on PostgreSQL `19.0` (`finsight_dw`) via `sql/06_reconciliation_checks.sql`:

| Check Name | Status | Variance | Verified Control Scope |
| :--- | :---: | :---: | :--- |
| `01_staging_to_dw_row_counts` | **PASS** | `0.00` | `Sales=149,880 \| Expenses=4,600 \| Budget=6,912` |
| `02_fact_pk_uniqueness` | **PASS** | `0.00` | Zero duplicate PKs across all 3 fact tables |
| `03_seven_way_star_join_no_fanout` | **PASS** | `0.00` | 7-way Star Schema join preserves exact Net Revenue (`$847,945,543.61`) |
| `04_phase3_excel_revenue_tieout` | **PASS** | `0.00` | Matches Phase 3 Excel Control Total (`$847,945,543.61`) |
| `05_phase3_excel_cogs_tieout` | **PASS** | `0.00` | Matches Phase 3 Excel Control Total (`$438,886,914.07`) |
| `06_phase3_excel_expense_and_budget_tieout` | **PASS** | `0.00` | `Expenses=$275,292,551.76 \| Budget=$1,552,846,288.99` |
| `07_mart_executive_pnl_net_profit_tieout` | **PASS** | `0.00` | 4-Yr Net Profit matches Phase 3 Excel Baseline (`$133,766,077.78`) |
| `08_mart_bva_budget_and_pareto_tieout` | **PASS** | `0.00` | BvA Mart Budget & Customer Pareto Mart Revenue reconcile to `$0.00` |
