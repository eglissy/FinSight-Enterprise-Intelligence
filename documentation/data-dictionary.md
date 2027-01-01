# Physical Data Dictionary — FinSight Enterprise Intelligence (`finsight_dw`)

**Status**: Phase 4 Verified Physical PostgreSQL Schema (`dw` Schema on PostgreSQL 19.0)  
**Last Updated**: 2027-01-01  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated, `seed=42`)**  
**DDL Source**: [sql/03_dw_dimensions.sql](../sql/03_dw_dimensions.sql) · [sql/04_dw_facts.sql](../sql/04_dw_facts.sql)

---

## 1. Conformed Fact Tables (`dw.fact_*`)

### 1.1 `dw.fact_sales` (`149,880` verified rows)
- **Grain**: 1 row per completed sales order line item per transaction date (`UNIQUE (order_id, order_line_num)`).
- **Indexes**: PK `sales_key` + 7 B-tree FK indexes (`date_key`, `customer_key`, `product_key`, `business_unit_key`, `supplier_key`, `geography_key`, `account_key`).

| Column | PostgreSQL Type | Constraints | Business Definition |
| :--- | :--- | :--- | :--- |
| `sales_key` | `BIGINT` | `PRIMARY KEY` | Surrogate primary key for sales line item. |
| `order_id` | `VARCHAR(25)` | `NOT NULL` | Natural ERP order identifier (`ORD-YYYY-XXXXXX`). |
| `order_line_num` | `INTEGER` | `NOT NULL`, `> 0` | Line sequence inside order (unique with `order_id`). |
| `date_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_date` | Transaction posting date (`YYYYMMDD`). |
| `customer_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_customer` | Purchasing B2B customer account. |
| `product_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_product` | Purchased SKU. |
| `business_unit_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_business_unit` | Direct Star Schema FK to Business Unit (avoids snowflaking in Power BI). |
| `supplier_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_supplier` | Direct Star Schema FK to product's primary Supplier. |
| `geography_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_geography` | Country/Region of revenue recognition. |
| `account_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_account` | Revenue P&L account (`1`, `2`, or `3`). |
| `order_channel` | `VARCHAR(40)` | `NOT NULL` | Commercial channel (`Direct Enterprise`, `Partner / Reseller`, `Digital Portal`, or `Unspecified`). |
| `quantity` | `INTEGER` | `NOT NULL`, `> 0` | Units/licenses sold. |
| `unit_price` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | Realized list unit price (USD). |
| `gross_sales` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | `ROUND(quantity * unit_price, 2)` (USD). |
| `discount_rate` | `NUMERIC(6,4)` | `NOT NULL`, `0..1` | Applied commercial discount percentage (`0.0000`–`0.2200`). |
| `discount_amount` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | `ROUND(gross_sales * discount_rate, 2)` (USD). |
| `net_revenue` | `NUMERIC(18,2)` | `NOT NULL`, `= gross_sales - discount_amount` | Recognized net sales revenue (USD). |
| `unit_cost` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | Direct unit COGS (includes mid-FY2024 supplier inflation shock on `SUP-001`/`SUP-004`). |
| `cogs_amount` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | `ROUND(quantity * unit_cost, 2)` (USD, positive magnitude). |

### 1.2 `dw.fact_expenses` (`4,600` verified rows)
- **Grain**: 1 row per Month-Start date × Country × Department × Expense/Tax Account (`UNIQUE (date_key, geography_key, department_key, account_key)`).

| Column | PostgreSQL Type | Constraints | Business Definition |
| :--- | :--- | :--- | :--- |
| `expense_key` | `BIGINT` | `PRIMARY KEY` | Surrogate primary key. |
| `date_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_date` | Month-Start accounting period (`YYYYMM01`). |
| `geography_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_geography` | Country incurring the expense. |
| `department_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_department` | Owning functional department (`1`–`6`). |
| `account_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_account` | P&L expense (`7`–`16`) or Non-Op/Tax (`17`–`18`) account. |
| `expense_amount` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | Monthly expense amount (USD, positive magnitude). |

### 1.3 `dw.fact_budget` (`6,912` verified rows)
- **Grain**: 1 row per Month-Start date × Country × BU (Revenue/COGS) or Department (OpEx/Tax) × P&L Account.

| Column | PostgreSQL Type | Constraints | Business Definition |
| :--- | :--- | :--- | :--- |
| `budget_key` | `BIGINT` | `PRIMARY KEY` | Surrogate primary key. |
| `date_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_date` | Month-Start budget period (`YYYYMM01`). |
| `geography_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_geography` | Country target. |
| `business_unit_key` | `INTEGER` | `NULL`, `FK -> dw.dim_business_unit` | Populated on Revenue/COGS budget rows (`account_key` 1–6). |
| `department_key` | `INTEGER` | `NULL`, `FK -> dw.dim_department` | Populated on OpEx/Non-Op budget rows (`account_key` 7–18). |
| `account_key` | `INTEGER` | `NOT NULL`, `FK -> dw.dim_account` | P&L line budgeted (`1`–`18`). |
| `budget_version` | `VARCHAR(40)` | `NOT NULL` | Budget plan version (`Approved Annual Plan` or `Unspecified`). |
| `budget_amount` | `NUMERIC(18,2)` | `NOT NULL`, `>= 0` | Monthly approved plan amount (USD, positive magnitude). |

### 1.4 `dw.fact_forecast` (`0` rows — Schema-Ready Shell for Phase 8)
- Stores Phase 8 backtest holdout predictions (`is_holdout_test = TRUE`) and 12-month forward `FY2026` forecasts (`forecast_amount`, `lower_bound`, `upper_bound`) linked to `dim_date`, `dim_geography`, `dim_business_unit`, `dim_account`, and `dim_scenario`.

---

## 2. Conformed Dimension Tables (`dw.dim_*`)

| Table | Verified Rows | Primary Key | Key Attributes & Constraints |
| :--- | :---: | :--- | :--- |
| **`dw.dim_date`** | `1,826` | `date_key` (`INT`) | `full_date` (`DATE UNIQUE`, `2022-01-01`..`2026-12-31`), `fiscal_year`, `fiscal_quarter`, `quarter_label`, `month_num`, `month_name`, `month_short`, `year_month`, `is_month_start`, `is_quarter_end`, `is_weekend`. |
| **`dw.dim_geography`** | `8` | `geography_key` (`INT`) | `country_code` (`CHAR(2) UNIQUE`), `country_name` (`UNIQUE`), `region_name` (North America, EMEA, APAC), `market_tier`, `reporting_currency` (`USD`). |
| **`dw.dim_business_unit`** | `3` | `business_unit_key` (`INT`) | `bu_code` (`BU-HW`, `BU-SW`, `BU-SV`), `bu_name`, `target_gross_margin_pct`. |
| **`dw.dim_department`** | `6` | `department_key` (`INT`) | `dept_code` (`SALES`, `MKTG`, `RND`, `OPS`, `FIN`, `HRGA`), `dept_name`, `cost_center_type`. |
| **`dw.dim_account`** | `18` | `account_key` (`INT`) | `account_code` (`4000`–`7200`), `account_name`, `statement_section`, `expense_category`, `cost_behavior`, `default_department_key` (`FK`), `display_order` (`UNIQUE`, `10`–`180`). |
| **`dw.dim_scenario`** | `4` | `scenario_key` (`INT`) | `scenario_name` (`Actual`, `Base Case`, `Best Case`, `Worst Case`), `model_version`. |
| **`dw.dim_supplier`** | `24` | `supplier_key` (`INT`) | `supplier_id` (`SUP-001`–`SUP-024`), `supplier_name`, `supplier_region`, `supplier_tier`, `lead_time_days`. |
| **`dw.dim_product`** | `48` | `product_key` (`INT`) | `sku_code`, `product_name`, `category`, `business_unit_key` (`FK`), `supplier_key` (`FK`), `list_price` (`> 0`), `standard_unit_cost` (`>= 0`). |
| **`dw.dim_customer`** | `2,400` | `customer_key` (`INT`) | `customer_id`, `customer_name`, `segment` (Enterprise/Mid-Market/SMB), `industry`, `primary_geography_key` (`FK`), `acquisition_date`. |
