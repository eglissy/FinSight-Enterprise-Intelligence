# Data Quality Audit & Reconciliation Report — FinSight Enterprise Intelligence

**Status**: Phase 3 Completed & Validated (`PHASE3_OVERALL_PASSED = True`, `5 / 5` QA Gates Passed)  
**Audit Date**: 2027-01-01  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated, `RANDOM_SEED = 42`)**  
**Audit & Cleaning Scripts**: [audit_raw_data_quality.py](../scripts/audit_raw_data_quality.py) · [clean_and_stage_data.py](../scripts/clean_and_stage_data.py) · [validate_phase3_cleaning.py](../scripts/validate_phase3_cleaning.py)  
**Excel Audit Workbook**: [FinSight_Phase3_Control_Total_Reconciliation.xlsx](../excel/FinSight_Phase3_Control_Total_Reconciliation.xlsx)  
**Machine-Readable Evidence**: [audit_raw_findings.json](../data/02_staging/audit_raw_findings.json) · [reconciliation_summary.json](../data/02_staging/reconciliation_summary.json) · [phase3_validation_results.json](../data/02_staging/phase3_validation_results.json)

> **Immutability & Ethics Disclosure**: All 12 raw source tables in `data/01_raw/` represent **Simulated / Synthetic Portfolio Data** and were verified **100% immutable** (`12 / 12` SHA-256 checksum matches vs. Phase 2 baseline). Zero rows were silently dropped—every duplicate or invalid record was quarantined into `data/02_staging/quarantine/` and reconciled down to `$0.00`.

---

## 1. Executive Data Quality Scorecard (Before vs. After Cleaning)

| Quality Dimension | Raw `01_raw/` Findings (Independent Audit) | Severity | Phase 3 Remediation Applied (`02_staging/`) | Post-Cleaning `02_staging/` Result |
| :--- | :--- | :---: | :--- | :---: |
| **1. Completeness** | `92` missing non-key cells (`60` `fact_sales.order_channel`, `24` `dim_customer.industry`, `8` `fact_budget.budget_version`); `0` nulls in PKs/amounts. | Warning | Imputed blank non-critical attributes with **`"Unspecified"`** (zero fabricated business labels). | **`0` Unexpected Nulls (PASS)** |
| **2. Uniqueness** | `232` exact duplicate rows (`220` in `fact_sales_raw` = `$1,324,257.48` inflated Net Revenue; `12` in `fact_expenses_raw` = `$505,610.72` inflated Expenses). | **Blocker** | Deduplicated by PK (`keep='first'`) and wrote all `232` duplicates to `02_staging/quarantine/`. | **`0` Duplicates (PASS)** |
| **3. Validity** | `320` non-ISO `MM/DD/YYYY` raw sales dates; `75` `Cancelled` orders with `quantity <= 0` (`$347K+` invalid sales lines). | **Blocker** / Warning | Parsed `320` dates to ISO `YYYY-MM-DD`; quarantined all `75` cancelled/non-positive-qty orders; verified `$0.00` row-math error. | **`0` Invalid Dates/Qty · `$0.00` Math Err (PASS)** |
| **4. Accuracy & Reconciliation** | Raw totals inflated by duplicates and unpurged cancelled/orphan records. | **Blocker** | Proved `Raw - Duplicates - Quarantined = Clean Staging` across all 3 fact tables. | **`0` Row Diff · `$0.00` USD Diff (PASS)** |
| **5. Consistency** | `405` non-canonical `country_raw` casing/whitespace/ISO strings (`380` sales, `15` expenses, `10` budget, e.g., `"germany "`, `"UK"`, `"usa"`). | Warning | Standardized deterministically via canonical country lookup verified against `dim_geography[country_name]`. | **`0` Non-Canonical Strings (PASS)** |
| **6. Referential & Temporal Integrity** | `53` orphan FKs (`25` `customer_key=99999`, `20` `product_key=9999`, `8` `department_key=99`); `48/48` months complete; `0` calendar gaps in `dim_date`. | **Blocker** | Quarantined all `53` orphan rows (never fabricated fake parent IDs); verified 100% FK integrity on all 12 staging tables. | **`0` Orphan FKs · `0` Date Gaps (PASS)** |

---

## 2. Independent Detection Benchmark (vs. Ground-Truth Experiment)

To prove our independent Phase 3 audit and cleaning rules caught every injected ERP defect without peeking at `data/00_ground_truth/anomaly_ground_truth_log.csv`, `validate_phase3_cleaning.py` cross-checked our remediation log against ground truth:

| Metric | Verified Result | Status |
| :--- | :---: | :---: |
| **Ground-Truth Anomalies Injected (Phase 2)** | `1,177` | — |
| **Anomalies Detected & Remediated Independently (Phase 3)** | `1,177` | — |
| **Exact Matches (`table_name`, `record_identifier`, `column_name`)** | **`1,177 / 1,177`** | **PASS** |
| **Missed Anomalies (False Negatives)** | **`0`** | **PASS** |
| **False Positives** | **`0`** | **PASS** |
| **Detection Recall / Precision** | **`100.00%` / `100.00%`** | **PASS** |

---

## 3. Exact Raw-to-Staging Reconciliation Tables

### 3.1 Row-Count Reconciliation

| Fact Table | Raw Rows (`01_raw`) | Duplicate Rows Quarantined | Invalid Rows Quarantined | Clean Staging Rows (`02_staging`) | Unexplained Diff |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`fact_sales`** | `150,220` | `220` | `120` *(75 cancelled + 25 orphan cust + 20 orphan prod)* | **`149,880`** | **`0`** |
| **`fact_expenses`** | `4,620` | `12` | `8` *(orphan `department_key=99`)* | **`4,600`** | **`0`** |
| **`fact_budget`** | `6,912` | `0` | `0` | **`6,912`** | **`0`** |
| **Total Fact Rows** | **`161,752`** | **`232`** | **`128`** | **`161,392`** | **`0`** |

### 3.2 Monetary Control-Total Reconciliation (USD)

| Financial Control Metric | Raw Total (`01_raw`) | Duplicates Removed | Invalid Quarantined | Clean Staging (`02_staging`) | Unexplained Diff |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Sales Net Revenue** | `$849,824,254.43` | `$1,324,257.48` | `$554,453.34` | **`$847,945,543.61`** | **`$0.00`** |
| **Sales COGS** | `$439,865,622.18` | `$686,560.64` | `$292,147.47` | **`$438,886,914.07`** | **`$0.00`** |
| **Total Expenses (OpEx + Non-Op/Tax)** | `$276,460,679.49` | `$505,610.72` | `$662,517.01` | **`$275,292,551.76`** | **`$0.00`** |
| **Total Budget (All 18 P&L Accounts)** | `$1,552,846,288.99` | `$0.00` | `$0.00` | **`$1,552,846,288.99`** | **`$0.00`** |

> **Financial Impact Lesson**: Without Phase 3 Data Quality Cleaning, NEXORA GLOBAL's 4-year reported Net Revenue would have been overstated by **`+$1,878,710.82`** (`$1.32M` from batch duplicates + `$0.55M` from unpurged cancelled/orphan orders), and Expenses would have been distorted by **`+$1,168,127.73`**.

---

## 4. Audited Cleaned Staging Baseline (Control Totals for Phase 4 PostgreSQL & Phase 5 Power BI)

Every downstream PostgreSQL `dw` table (Phase 4) and Power BI DAX measure (Phase 5) must tie out to these exact audited control totals (also stored with live Excel formulas in [FinSight_Phase3_Control_Total_Reconciliation.xlsx](../excel/FinSight_Phase3_Control_Total_Reconciliation.xlsx)):

| Fiscal Year | Clean Net Revenue (USD) | Clean COGS (USD) | Clean Gross Profit (USD) | Gross Margin % | Clean OpEx (USD) | Clean EBIT (USD) | Clean Non-Op & Tax (USD) | Clean Net Profit (USD) | Net Margin % |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **FY2022** | `$181,875,431.89` | `$95,197,497.11` | `$86,677,934.78` | `47.66%` | `$50,575,893.01` | `$36,102,041.77` | `$8,757,339.67` | `$27,344,702.10` | `15.03%` |
| **FY2023** | `$201,379,744.62` | `$103,637,334.38` | `$97,742,410.24` | `48.54%` | `$55,491,393.31` | `$42,251,016.93` | `$10,085,894.44` | `$32,165,122.49` | `15.97%` |
| **FY2024** | `$220,850,987.20` | `$114,238,844.01` | `$106,612,143.19` | `48.27%` | `$60,720,263.80` | `$45,891,879.39` | `$11,125,541.64` | `$34,766,337.75` | `15.74%` |
| **FY2025** | `$243,839,379.90` | `$125,813,238.57` | `$118,026,141.33` | `48.40%` | `$66,113,816.88` | `$51,912,324.45` | `$12,422,409.01` | `$39,489,915.44` | `16.20%` |
| **4-Yr Total** | **`$847,945,543.61`** | **`$438,886,914.07`** | **`$409,058,629.54`** | **`48.24%`** | **`$232,901,367.00`** | **`$176,157,262.54`** | **`$42,391,184.76`** | **`$133,766,077.78`** | **`15.78%`** |

---

## 5. Known Limitations & Next Gate

- Quarantined orphan rows (`53` rows across Sales and Expenses) are preserved in `data/02_staging/quarantine/` so finance ops could theoretically re-map them in a live ERP; they are excluded from `02_staging/` analytics to preserve 100% referential integrity in PostgreSQL (`dw`) and Power BI.
- **Phase 3 Gate Passed (`QA-03`)**: Dataset is audited, cleaned, reconciled, and ready for **Phase 4: SQL & Data Warehouse (PostgreSQL)** upon project owner approval (and local PostgreSQL installation).
