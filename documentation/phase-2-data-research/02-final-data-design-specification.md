# Final Data Design Specification — NEXORA GLOBAL (Phase 2)

**Document ID**: `FS-P2-02`  
**Status**: Approved & Finalized Pre-Generation Specification  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated)**  
**Reproducibility Standard**: Deterministic Python Generator (`RANDOM_SEED = 42`, config in `scripts/generator_config.json`)  
**Benchmark Reference**: [03-benchmark-sources-and-methodology.md](./03-benchmark-sources-and-methodology.md)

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

## 4. Controlled Data Quality Experiment (<1% Anomalies & Ground-Truth Log)

Real BI analysts never receive spotless ERP extracts. To make **Phase 3 (Data Cleaning & Quality Audit)** authentic, measurable, and educational, `scripts/generate_nexora_erp_data.py` injects a **strictly controlled <1.0% anomaly set** into `data/01_raw/` while recording every single injected mutation in a separate **Anomaly Ground-Truth Log** (`data/00_ground_truth/anomaly_ground_truth_log.csv`):

- **Required Ground-Truth Log Columns**: `anomaly_id`, `table_name`, `anomaly_category`, `record_identifier`, `column_name`, `original_value`, `injected_value`, `reason_for_injection`.

| Anomaly Category | Target Table(s) | Planned Injection Count | Share of Table | Example Injected Value | Purpose for Phase 3 Audit |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **1. Missing Values** | `dim_customer`, `fact_sales_raw` | ~24 customer `industry` nulls + ~60 sales `order_channel` nulls | ~1.0% dim / ~0.04% fact | `""` / `NULL` | Tests **Completeness** profiling and explicit documented imputation rules (`"Unspecified"`). |
| **2. Exact Duplicates** | `fact_sales_raw`, `fact_expenses_raw` | ~220 duplicate sales lines + ~15 duplicate expense rows | ~0.15% / ~0.26% | Cloned `(order_id, order_line_num)` & expense keys | Tests **Uniqueness** detection and proves exact duplicate dollar impact removed. |
| **3. Inconsistent Formats** | `fact_sales_raw`, `fact_expenses_raw` | ~380 mixed-casing/whitespace country codes (`"germany "`, `" usa"`, `"uk"`) + ~320 `MM/DD/YYYY` raw dates | ~0.47% fact | `"germany "`, `"03/15/2024"` | Tests **Consistency** and **Validity** parsing/standardization into canonical lookups & ISO dates. |
| **4. Invalid Business Relationships** | `fact_sales_raw`, `fact_expenses_raw` | ~45 orphan FKs (`customer_key=99999`, `product_key=9999`) + ~12 orphan `department_key=99` + ~75 cancelled/invalid-qty (`quantity <= 0`) rows | ~0.08% sales / ~0.21% expenses | Orphan FK IDs, `quantity = 0` or `-2` on `'Cancelled'` | Tests **Referential Integrity** & **Business Validity** quarantine (`Raw - Quarantine = Cleaned Warehouse`). |

- **Total Fact Anomaly Ceiling**: Combined raw anomalies across `fact_sales_raw.csv` are strictly bounded below **0.80%** (well under the 1.0% cap).
- **Immutability Guarantee**: `data/01_raw/` is never edited in place. Phase 3 reads `data/01_raw/`, writes cleaned outputs to `data/02_staging/` and quarantined rows to `data/02_staging/quarantine/`, and proves 100% reconciliation against `data/00_ground_truth/anomaly_ground_truth_log.csv`.

---

## 5. Forecasting Readiness & Explicit Limitations of 48 Monthly Observations

The `FY2022–FY2025` horizon yields **48 consecutive monthly observations** (`2022-01` through `2025-12`) across Revenue, COGS, and Operating Expenses with zero calendar gaps—providing a clean monthly time series for Module 4. However, sound financial analytics requires transparently documenting the **statistical limitations of a 48-month sample**:

1. **Limited Seasonal Degrees of Freedom (4 Cycles Total)**: Each calendar month (e.g., December) is observed only **4 times** across the full dataset—and only **3 times** in a standard 36-month training split (`FY2022–FY2024`) when holding out `FY2025` (12 months) for out-of-sample backtesting.
2. **Restricted Model Complexity**: With 36 training months, high-parameter deep learning or heavily parameterized SARIMA models risk overfitting. Transparent, lower-variance models (**Seasonal Naive baseline**, **Holt-Winters Exponential Smoothing / ETS**, and parsimonious **SARIMA**) are therefore methodologically superior and easier for finance leaders to audit.
3. **Macroeconomic Cycle Blindness**: Four years do not span a full 7–10 year industrial CapEx recession/expansion cycle; extrapolated growth trends assume structural continuity unless stress-tested.
4. **Widening Forecast Uncertainty Beyond Month 6**: Prediction intervals widen meaningfully in months 7–12 of the `FY2026` horizon, and any mid-period structural shock (such as the FY2024–FY2025 hardware supplier inflation wave) can shift error bias.
5. **Mitigation via Module 5 (Strategic Scenario Analysis)**: Because 48-month statistical forecasts cannot anticipate sudden executive pricing moves or macro shocks, FinSight pairs Module 4 forecasts directly with Module 5 **Best / Base / Worst Case** and interactive What-If sensitivity levers.

---

## 6. Post-Generation Validation Checklist (Mandatory Gate Before Phase 3)

Phase 2 is complete **only after** `scripts/validate_phase2_generation.py` passes all five checks and generates `04-data-quality-baseline-report.md`:
- [ ] **Record Counts**: ~150,000 sales rows, full 48-month coverage for expenses & budgets, exact dimension counts.
- [ ] **Relationships**: Excluding documented ground-truth orphan anomalies, 100.00% of foreign keys match parent dimensions.
- [ ] **Financial Consistency**: Exact row math (`gross_sales`, `discount_amount`, `net_revenue`, `cogs_amount`), consolidated margins inside the verified Schneider/Rockwell/Honeywell benchmark corridor, Pareto Top-10 concentration verified, Q4 seasonality verified, and Budget vs. Actual variance mix verified.
- [ ] **Reproducibility**: Dual independent runs with `seed=42` produce **100% identical SHA-256 checksums** across every generated file.
- [ ] **Baseline Report**: `04-data-quality-baseline-report.md` generated and living docs/GitHub updated.
