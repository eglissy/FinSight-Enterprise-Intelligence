# Data Quality Audit Report — FinSight Enterprise Intelligence

**Status**: Phase 2 Pre-Cleaning Raw Baseline Recorded — Full Six-Dimension Audit & Cleaning Pending Phase 3  
**Last Updated**: 2027-01-01  
**Baseline Report**: [Phase 2 Data Quality Baseline Report (FS-P2-04)](./phase-2-data-research/04-data-quality-baseline-report.md)  
**Ground-Truth Log**: [data/00_ground_truth/anomaly_ground_truth_log.csv](../data/00_ground_truth/anomaly_ground_truth_log.csv)  
**Standards Reference**: [.agents/rules/data-quality.md](../.agents/rules/data-quality.md) · `data-quality-audit` skill

> **Immutability & Synthetic Data Notice**: The raw datasets in `data/01_raw/` (`150,220` sales rows, `4,620` expense rows, `6,912` budget rows, 9 dimensions) are **Simulated / Synthetic Portfolio Data** (`seed=42`) kept strictly immutable. Controlled ERP export anomalies (`1,177` total, `<1.0%` per fact table) remain uncleaned in `data/01_raw/` awaiting Phase 3 detection, quarantine/remediation, and post-cleaning reconciliation into `data/02_staging/`.

---

## 1. Six-Dimension Audit Baseline & Phase 3 Gate

| Dimension | Pre-Cleaning Raw Baseline (Verified in Phase 2) | Pass Gate (Phase 3 Target) | Status |
| :--- | :--- | :--- | :--- |
| **1. Completeness** | `92` missing non-key fields (`60` `fact_sales.order_channel`, `24` `dim_customer.industry`, `8` `fact_budget.budget_version`); `0` nulls in PKs/amounts. | `0%` unexpected nulls; documented imputation applied cleanly. | Baseline Logged · Cleaning Pending Phase 3 |
| **2. Uniqueness** | `232` exact duplicate rows (`220` in `fact_sales_raw`, `12` in `fact_expenses_raw`). | `0` duplicate primary/grain keys; exact duplicate dollar impact logged. | Baseline Logged · Cleaning Pending Phase 3 |
| **3. Validity** | `320` non-ISO `MM/DD/YYYY` raw dates + `75` `Cancelled` orders with `quantity <= 0`; `$0.00` row-math error on all `150,000` clean sales lines. | `100%` ISO `YYYY-MM-DD`, `NUMERIC(18,2)` valid bounds; invalid rows quarantined. | Baseline Logged · Cleaning Pending Phase 3 |
| **4. Accuracy & Reconciliation** | Clean baseline 4-year Revenue `$848.15M`, Gross Margin `48.24%`, EBIT `20.74%`, Net Margin `15.71%`; `13/13` dual-run SHA-256 checksums matched. | `0.00%` unexplained discrepancy from `01_raw` − `quarantine` → `02_staging` → PostgreSQL. | Baseline Logged · Cleaning Pending Phase 3 |
| **5. Consistency** | `405` casing/whitespace/alias `country_raw` anomalies (`380` sales, `15` expenses, `10` budget). | `100%` canonical country mapping matching `dim_geography`. | Baseline Logged · Cleaning Pending Phase 3 |
| **6. Referential & Temporal Integrity** | `53` injected orphan FKs (`25` `customer_key`, `20` `product_key`, `8` `department_key`), `0` unexpected orphans; `48/48` months complete. | `0` orphan FKs in `02_staging` (orphans quarantined & reconciled); `0` date gaps. | Baseline Logged · Cleaning Pending Phase 3 |

## 2. Audit Evidence Log

- **Phase 2 Raw Baseline**: Full counts, SHA-256 checksums, and financial profile recorded in [04-data-quality-baseline-report.md](./phase-2-data-research/04-data-quality-baseline-report.md).
- **Phase 3 Cleaning & Reconciliation Evidence**: *Will be populated here upon Phase 3 execution and verified 100% against `anomaly_ground_truth_log.csv`.*
