# Phase 2 Data Quality Baseline & Validation Report — NEXORA GLOBAL

**Document ID**: `FS-P2-04`  
**Status**: Phase 2 Validated (`OVERALL_PASSED = True`, `6 / 6` Checks Passed)  
**Validation Date**: 2027-01-01  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated, `RANDOM_SEED = 42`)**  
**Validation Script**: [scripts/validate_phase2_generation.py](../../scripts/validate_phase2_generation.py)  
**Machine-Readable Evidence**: [data/00_ground_truth/phase2_validation_results.json](../../data/00_ground_truth/phase2_validation_results.json)

> **Immutability & Synthetic Data Notice**: All files in `data/01_raw/` are **immutable simulated portfolio datasets** generated deterministically from [scripts/generator_config.json](../../scripts/generator_config.json). No cleaning has been performed yet—cleaning and remediation take place strictly in **Phase 3** (`data/02_staging/`), measured against the separate ground-truth log in [data/00_ground_truth/anomaly_ground_truth_log.csv](../../data/00_ground_truth/anomaly_ground_truth_log.csv).

---

## 1. Executive Validation Scorecard

| # | Validation Gate | Status | Verified Result |
| :-: | :--- | :---: | :--- |
| 1 | **Record Counts & 48-Month Coverage** | **PASS** | `150,220` raw sales rows (`150,000` clean + `220` injected duplicates), `4,620` raw expense rows, `6,912` raw budget rows; `48 / 48` consecutive monthly periods (`FY2022–FY2025`); `1,826` dates (`FY2022–FY2026`). |
| 2 | **Controlled Anomaly Ceiling (<1.0%)** | **PASS** | `fact_sales_raw`: **`0.7323%`**, `fact_expenses_raw`: **`0.7576%`**, `fact_budget_raw`: **`0.2604%`**, `dim_customer`: **`1.0000%`**. Total: `1,177` logged anomalies. |
| 3 | **Referential Integrity (vs. Ground Truth)** | **PASS** | Exact match on injected orphans (`25` `customer_key`, `20` `product_key`, `8` `department_key`) and **`0` unexpected orphans** across all dimensions. |
| 4 | **Row-Level Financial Identities** | **PASS** | `max_gross_err = $0.00`, `max_disc_err = $0.00`, `max_net_err = $0.00`, `max_cogs_err = $0.00` across all `150,000` completed baseline sales lines. |
| 5 | **Benchmark Calibration & Business Realism** | **PASS** | 4-year Gross Margin **`48.24%`**, OpEx Ratio **`27.51%`**, R&D **`5.61%`**, EBIT Margin **`20.74%`**, Net Margin **`15.71%`**, Top-10 Concentration **`16.98%`**, Top-20% Pareto **`82.17%`**, Seasonality Jan `0.841` / Dec `1.310`, Supplier Shock **`-697 bps`**. |
| 6 | **Deterministic Reproducibility (`seed=42`)** | **PASS** | Dual independent runs produced **`13 / 13` identical SHA-256 checksums** across every raw CSV and the ground-truth log. |

---

## 2. Raw Dataset Inventory & SHA-256 Reproducibility Checksums

| File (`data/`) | Raw Row Count | SHA-256 Checksum (First 16 Hex + Verified Dual-Run Match) | Dual-Run Match |
| :--- | :---: | :--- | :---: |
| `01_raw/dim_date.csv` | 1,826 | `fbf9d589396dcd2a...` | **PASS** |
| `01_raw/dim_geography.csv` | 8 | `e344391bd1cba16d...` | **PASS** |
| `01_raw/dim_business_unit.csv` | 3 | `31b8890c33506860...` | **PASS** |
| `01_raw/dim_department.csv` | 6 | `6aa37740e1b70c1d...` | **PASS** |
| `01_raw/dim_account.csv` | 18 | `0441b8a5743f555e...` | **PASS** |
| `01_raw/dim_scenario.csv` | 4 | `0951fef4a0530a62...` | **PASS** |
| `01_raw/dim_supplier.csv` | 24 | `8679489bb64cd429...` | **PASS** |
| `01_raw/dim_product.csv` | 48 | `6b554ebe45e7c82f...` | **PASS** |
| `01_raw/dim_customer.csv` | 2,400 | `304cbbea4b512550...` | **PASS** |
| `01_raw/fact_sales_raw.csv` | 150,220 | `77c4d0389370f267...` | **PASS** |
| `01_raw/fact_expenses_raw.csv` | 4,620 | `807b4547af82ff80...` | **PASS** |
| `01_raw/fact_budget_raw.csv` | 6,912 | `15ef1148680f1acc...` | **PASS** |
| `00_ground_truth/anomaly_ground_truth_log.csv` | 1,177 | `c9f42162150b1756...` | **PASS** |

*Full 64-character SHA-256 hashes are preserved in `data/00_ground_truth/phase2_validation_results.json`.*

---

## 3. Baseline Financial Profile (Clean Pre-Anomaly Control Totals — Simulated Data)

### 3.1 Annual P&L & Budget Variance Summary (FY2022–FY2025)

| Fiscal Year | Net Revenue (`$M`) | Budget Rev (`$M`) | Rev Var vs. Budget | Gross Margin % | OpEx Ratio % | OpEx Var vs. Budget | R&D % of Rev | EBIT Margin % | Net Margin % |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **FY2022** | `$181.93M` | `$184.83M` | `-1.57%` *(Unfav)* | `47.66%` | `27.80%` | `+0.62%` *(Unfav)* | `5.69%` | `19.85%` | `15.01%` |
| **FY2023** | `$201.44M` | `$198.13M` | `+1.67%` *(Fav)* | `48.54%` | `27.60%` | `+0.17%` *(Unfav)* | `5.64%` | `20.94%` | `15.86%` |
| **FY2024** | `$220.90M` | `$222.57M` | `-0.75%` *(Unfav)* | `48.27%` | `27.50%` | `+0.95%` *(Unfav)* | `5.60%` | `20.77%` | `15.74%` |
| **FY2025** | `$243.88M` | `$239.18M` | `+1.96%` *(Fav)* | `48.40%` | `27.21%` | `-0.29%` *(Fav)* | `5.54%` | `21.19%` | `16.07%` |
| **4-Year Total** | **`$848.15M`** | **`$844.71M`** | **`+0.41%` *(Fav)*** | **`48.24%`** | **`27.51%`** | **`+0.36%` *(Unfav)*** | **`5.61%`** | **`20.74%`** | **`15.71%`** |

### 3.2 Business Unit Mix & Profitability Baseline

| Business Unit | 4-Year Revenue (`$M`) | Revenue Share % | 4-Year COGS (`$M`) | Gross Margin % |
| :--- | :---: | :---: | :---: | :---: |
| **BU-HW**: Industrial Hardware & Smart Devices | `$430.08M` | `50.71%` | `$275.10M` | `36.04%` |
| **BU-SW**: Enterprise Software & Cloud Solutions | `$216.32M` | `25.50%` | `$55.71M` | `74.25%` |
| **BU-SV**: Aftermarket Parts & Technical Services | `$201.75M` | `23.79%` | `$108.18M` | `46.38%` |

### 3.3 Embedded Business Signals Confirmed
- **Pareto Customer Concentration**: Top 10 Enterprise accounts = **`16.98%`** of revenue; Top 20% of customers = **`82.17%`** of revenue.
- **Monthly Seasonality**: January index **`0.841`** (Q1 trough) vs. December index **`1.310`** (Q4 enterprise CapEx flush).
- **Hardware Supplier COGS Inflation Shock (`SUP-001` & `SUP-004`, Jul 2024+)**: Gross Margin on affected Hardware SKUs compressed from **`37.04%`** (pre-Jul 2024) to **`30.07%`** (post-Jul 2024) — a **`-697 bps`** impact ready for Module 3 & Module 5 analysis.

---

## 4. Pre-Cleaning Raw Anomaly Baseline (Logged for Phase 3 Detection)

All **1,177 controlled anomalies** are recorded in [anomaly_ground_truth_log.csv](../../data/00_ground_truth/anomaly_ground_truth_log.csv) and remain untouched in `data/01_raw/`:

| Anomaly Category | Count | Target Tables | Phase 3 Audit Dimension |
| :--- | :---: | :--- | :--- |
| **Inconsistent Format** | 725 | `fact_sales_raw` (380 country + 320 `MM/DD/YYYY` date), `fact_expenses_raw` (15), `fact_budget_raw` (10) | Consistency & Validity |
| **Duplicate Record** | 232 | `fact_sales_raw` (220), `fact_expenses_raw` (12) | Uniqueness |
| **Invalid Business Relationship** | 128 | `fact_sales_raw` (25 orphan `customer_key`, 20 orphan `product_key`, 75 `Cancelled` qty≤0), `fact_expenses_raw` (8 orphan `department_key`) | Referential & Business Integrity |
| **Missing Value** | 92 | `fact_sales_raw` (60 `order_channel`), `dim_customer` (24 `industry`), `fact_budget_raw` (8 `budget_version`) | Completeness |
| **Total Logged Anomalies** | **1,177** | **Fact table rates: `0.26%` – `0.76%` (strictly `< 1.0%`)** | **All 6 Quality Dimensions** |

---

## 5. Readiness Verdict

**Phase 2 is 100% validated and ready for Project Owner Approval to begin Phase 3: Data Cleaning & Quality Audit.**
