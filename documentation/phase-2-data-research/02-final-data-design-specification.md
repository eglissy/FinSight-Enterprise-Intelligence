# Final Data Design Specification — NEXORA GLOBAL (Phase 2)

**Document ID**: `FS-P2-02`  
**Status**: Phase 2 Proposal — Awaiting Project Owner Approval Before Raw Data Generation  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated)**  
**Reproducibility Standard**: Deterministic Python Generator (`RANDOM_SEED = 42`)

> **Synthetic Data Disclosure**: Every raw file, PostgreSQL table, Excel workbook, and Power BI report built from this specification represents **Simulated / Synthetic Portfolio Data** calibrated to publicly reported industrial-technology financial benchmarks (Schneider Electric, Rockwell Automation, Honeywell). It does not represent real corporate records.

---

## 1. Dataset Scale & Horizon Summary

| Table (Target Warehouse Name) | Grain | Planned Row Count | Time Horizon |
| :--- | :--- | :---: | :--- |
| **`fact_sales`** | 1 row per sales order line item per transaction date | **~150,000 rows** *(~75,000 orders × ~2.0 lines avg)* | `2022-01-01` – `2025-12-31` (48 months) |
| **`fact_expenses`** | 1 row per month × country × department × expense account | **~5,760 – 6,912 rows** | `2022-01-01` – `2025-12-31` (48 months) |
| **`fact_budget`** | 1 row per month × country × BU/department × P&L account | **~4,608 – 5,760 rows** | `2022-01-01` – `2025-12-31` (48 months) |
| **`dim_date`** | 1 row per calendar day (5 full years incl. FY2026 forecast year) | **1,826 rows** | `2022-01-01` – `2026-12-31` |
| **`dim_geography`** | 1 row per country | **8 rows** (3 Regions) | Static |
| **`dim_business_unit`** | 1 row per business unit | **3 rows** | Static |
| **`dim_department`** | 1 row per corporate department | **6 rows** | Static |
| **`dim_supplier`** | 1 row per strategic/regional supplier | **24 rows** | Static |
| **`dim_product`** | 1 row per SKU | **48 rows** (16 SKUs per BU across 9 categories) | Static |
| **`dim_customer`** | 1 row per B2B customer account | **2,400 rows** (Enterprise, Mid-Market, SMB/Distributor) | Acquired `2019`–`2025` |
| **`dim_account`** | 1 row per Management P&L account line | **18 rows** (strictly ordered via `display_order`) | Static |
| **`dim_scenario`** | 1 row per forecast/scenario type | **4 rows** (`Actual`, `Base Case`, `Best Case`, `Worst Case`) | Used in Phase 8 |

---

## 2. Exact Column & Type Blueprint (PostgreSQL Target Types)

### 2.1 Dimensions

1. **`dim_date`**: `date_key INT PK (YYYYMMDD)`, `full_date DATE UNIQUE`, `fiscal_year INT`, `fiscal_quarter INT`, `quarter_label VARCHAR(10)`, `month_num INT`, `month_name VARCHAR(15)`, `month_short VARCHAR(3)`, `year_month VARCHAR(7)`, `is_month_start BOOLEAN`, `is_quarter_end BOOLEAN`, `is_weekend BOOLEAN`.
2. **`dim_geography`**: `geography_key INT PK`, `country_code CHAR(2) UNIQUE`, `country_name VARCHAR(50)`, `region_name VARCHAR(30)`, `market_tier VARCHAR(20)`, `reporting_currency CHAR(3)` (`USD`).
   - *Countries (8)*: `USA`, `Canada` (North America); `Germany`, `United Kingdom`, `France`, `Netherlands` (EMEA); `Japan`, `Australia` (APAC).
3. **`dim_business_unit`**: `business_unit_key INT PK`, `bu_code VARCHAR(10) UNIQUE`, `bu_name VARCHAR(80)`, `target_gross_margin_pct NUMERIC(5,2)`.
   - `BU-HW`: Industrial Hardware & Smart Devices (Target GM ~36%)
   - `BU-SW`: Enterprise Software & Cloud Solutions (Target GM ~74%)
   - `BU-SV`: Aftermarket Parts & Technical Services (Target GM ~46%)
4. **`dim_department`**: `department_key INT PK`, `dept_code VARCHAR(10) UNIQUE`, `dept_name VARCHAR(60)`, `cost_center_type VARCHAR(30)`.
   - `SALES` (Sales & Commercial), `MKTG` (Marketing), `RND` (Research & Development), `OPS` (Operations & Supply Chain), `FIN` (Finance & Legal), `HRGA` (HR & General Admin).
5. **`dim_supplier`**: `supplier_key INT PK`, `supplier_id VARCHAR(15) UNIQUE`, `supplier_name VARCHAR(80)`, `supplier_region VARCHAR(30)`, `supplier_tier VARCHAR(20)` (`Strategic` / `Preferred` / `Regional`), `lead_time_days INT`.
6. **`dim_product`**: `product_key INT PK`, `sku_code VARCHAR(20) UNIQUE`, `product_name VARCHAR(100)`, `category VARCHAR(50)`, `business_unit_key INT FK`, `supplier_key INT FK`, `list_price NUMERIC(18,2)`, `standard_unit_cost NUMERIC(18,2)`.
7. **`dim_customer`**: `customer_key INT PK`, `customer_id VARCHAR(20) UNIQUE`, `customer_name VARCHAR(100)`, `segment VARCHAR(30)` (`Enterprise`, `Mid-Market`, `SMB / Distributor`), `industry VARCHAR(50)`, `primary_geography_key INT FK`, `acquisition_date DATE`.
8. **`dim_account`**: `account_key INT PK`, `account_code VARCHAR(15) UNIQUE`, `account_name VARCHAR(80)`, `statement_section VARCHAR(30)` (`Revenue`, `COGS`, `Operating Expenses`, `Non-Operating & Tax`), `expense_category VARCHAR(40)`, `cost_behavior VARCHAR(20)` (`Variable`, `Semi-Variable`, `Fixed`), `display_order INT UNIQUE`.

### 2.2 Fact Tables

1. **`fact_sales`**:
   - `sales_key BIGINT PK`, `order_id VARCHAR(25)`, `order_line_num INT`, `date_key INT FK`, `customer_key INT FK`, `product_key INT FK`, `business_unit_key INT FK`, `supplier_key INT FK`, `geography_key INT FK`, `account_key INT FK` *(mapped to Revenue account)*
   - Measures: `quantity INT`, `unit_price NUMERIC(18,2)`, `gross_sales NUMERIC(18,2)`, `discount_rate NUMERIC(6,4)`, `discount_amount NUMERIC(18,2)`, `net_revenue NUMERIC(18,2)`, `unit_cost NUMERIC(18,2)`, `cogs_amount NUMERIC(18,2)`
   - **Exact Mathematical Identity Enforced**:
     - `gross_sales = ROUND(quantity * unit_price, 2)`
     - `discount_amount = ROUND(gross_sales * discount_rate, 2)`
     - `net_revenue = gross_sales - discount_amount`
     - `cogs_amount = ROUND(quantity * unit_cost, 2)`
2. **`fact_expenses`**:
   - `expense_key BIGINT PK`, `date_key INT FK` *(strictly Month-Start `YYYYMM01`)*, `geography_key INT FK`, `department_key INT FK`, `account_key INT FK`
   - Measures: `expense_amount NUMERIC(18,2)` *(positive USD magnitude)*
   - Includes Operating Expense lines (Payroll/Benefits, Sales Commissions, Marketing Campaigns, R&D Engineering, Cloud/IT Infrastructure, Supply Chain & Logistics, Facilities/Legal/G&A) plus clearly tagged `Non-Operating & Tax` lines (Interest & Corporate Tax at ~21% effective rate on positive EBT) so **Gross Profit → EBIT → Net Profit** reconciles cleanly!
3. **`fact_budget`**:
   - `budget_key BIGINT PK`, `date_key INT FK` *(strictly Month-Start `YYYYMM01`)*, `geography_key INT FK`, `business_unit_key INT FK` *(nullable for corporate OpEx rows, or mapped cleanly)*, `department_key INT FK` *(populated for OpEx rows)*, `account_key INT FK`, `budget_version VARCHAR(20)` (`Approved Annual Plan`)
   - Measures: `budget_amount NUMERIC(18,2)` *(positive USD magnitude)*

---

## 3. Calibrated Financial & Business Realism Design

To ensure NEXORA GLOBAL behaves like a real multinational enterprise (producing meaningful insights in Modules 1–6 rather than flat random noise):

### 3.1 Multi-Year Growth & Scale Trajectory (Target Ranges)
- **Annual Revenue Scale**: Growing realistically from **~$180M (FY2022)** → **~$202M (FY2023)** → **~$220M (FY2024)** → **~$242M (FY2025)** *(~8%–12% compound annual growth, varying by BU and region)*.
- **Business Unit Mix Evolution**:
  - *Industrial Hardware & Smart Devices*: ~50% of revenue (steady ~6% growth, GM ~35–37%)
  - *Enterprise Software & Cloud Solutions*: Growing share from ~22% to ~28% of revenue (high ~16–20% growth, GM ~73–75% — creating genuine **positive mix-shift margin expansion**!)
  - *Aftermarket Parts & Technical Services*: ~24% of revenue (steady ~7–9% growth, GM ~45–47%)
- **Consolidated Margin Corridor**: Gross Margin **~45%–47%**, Operating Margin (EBIT) **~17%–19%**, Net Profit Margin **~13%–15%**.

### 3.2 Realistic Monthly Seasonality Profile (All 4 Years)
- **Q1 Softness**: Jan (`0.84`), Feb (`0.86`), Mar (`0.96`)
- **Q2 Ramp**: Apr (`0.95`), May (`0.99`), Jun (`1.06` — mid-year procurement)
- **Q3 Summer Dip & Recovery**: Jul (`0.92`), Aug (`0.91`), Sep (`1.04`)
- **Q4 Enterprise Budget Flush**: Oct (`1.05`), Nov (`1.12`), Dec (`1.30` — year-end CapEx/enterprise renewals)
- *(Average index = `1.00`, creating a clear, learnable seasonal pattern for Module 4 Forecasting!)*

### 3.3 Realistic Analytical Stories Embedded (Discoverable via BI — Never Fabricated)
1. **Pareto Customer Concentration**: Power-law customer weights so the **Top 10 Enterprise accounts generate ~18%–22% of total revenue** and the **Top 20% of customers generate ~68%–74% of revenue** (realistic B2B risk profile).
2. **Supplier COGS Inflation Event (FY2024–FY2025)**: Two major hardware component suppliers experience a **+8% to +12% unit cost increase** starting mid-FY2024, compressing margins on specific Hardware SKUs—creating a real insight for Module 3 (Product/Supplier Intelligence) and motivating Module 5 (Pricing vs. Inflation Scenarios).
3. **Regional Performance Divergence**: North America & Germany lead enterprise software adoption (high margins), while one EMEA market (e.g., France or UK) shows elevated discounting in FY2024–FY2025, creating genuine regional variance stories.
4. **Independent Annual Budget Construction**: Each year's `fact_budget` is generated using realistic top-down planning assumptions (prior year actuals × planned growth target + seasonal phasing + modest cost discipline), so **Budget vs. Actual** yields realistic mixes of **Favorable** and **Unfavorable** variances across regions, BUs, and departments.

---

## 4. Controlled Raw Data Quality Anomalies (For Authentic Phase 3 Cleaning)

Real BI analysts never receive spotless files. To make **Phase 3 (Data Cleaning & Quality Audit)** authentic and educational, the raw CSV export (`data/01_raw/`) will include a **strictly documented, small set of realistic ERP export defects** (totaling <1% of rows), which Phase 3 will detect, log, quarantine/clean, and reconcile back to 100%:

| Defect Category | Dimension Tested | Planned Raw Injection Scope | Phase 3 Cleaning / Remediation Action |
| :--- | :--- | :--- | :--- |
| **Exact Duplicate Order Lines** | Uniqueness | ~250 duplicate lines (~0.17% of `fact_sales`) | Detect via `(order_id, order_line_num)`, log exact duplicate count & dollar impact, deduplicate deterministically. |
| **Casing & Whitespace Drift** | Consistency | ~1.5% of raw country/segment strings (`"germany "`, `"usa"`, `"EMEA "`) | Standardize with `TRIM()` / canonical lookup mapping; verify 100% match to `dim_geography`. |
| **Mixed Raw Date Formatting** | Validity | ~0.5% of raw sales dates exported in `MM/DD/YYYY` instead of ISO `YYYY-MM-DD` | Parse explicitly to ISO `DATE` and verify zero null/out-of-range dates. |
| **Missing Non-Critical Attributes** | Completeness | ~1.0% null `industry` on `dim_customer` | Replace cleanly with `"Unspecified"` (documented rule); verify 0% nulls on all PKs, FKs, dates, and monetary columns. |
| **Quarantined Cancelled/Invalid Rows** | Accuracy & Integrity | ~80 cancelled/zero-qty test records flagged `order_status = 'Cancelled'` | Quarantine into `staging_quarantine_sales`, document exact row & dollar exclusion, prove `Raw - Quarantine = Warehouse`. |

---

## 5. Phase 2 Approval Gate

Before generating any raw CSV files or running Phase 3 profiling, please confirm:
1. Do you approve **Option C (Benchmark-Calibrated Synthetic Enterprise ERP Generator)** grounded in Schneider Electric / Rockwell Automation / Honeywell ratios (or would you prefer Option B Hybrid)?
2. Do you approve the **150,000-row target scale**, **4-year FY2022–FY2025 horizon**, **exact table blueprint**, and **controlled Phase 3 raw data anomalies**?
3. Are you comfortable with installing **PostgreSQL** locally before we reach Phase 4 (while we execute Phase 2/3 using your already-installed `Python 3.14.4` and Excel)?
